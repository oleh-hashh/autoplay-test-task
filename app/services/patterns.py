from datetime import datetime, timezone
from typing import Optional

from app.repositories import get_session_events, upsert_pattern
from app.services.aggregates import get_user_state_parsed
from app.utils import extract_page_name


async def detect_patterns(user_id: str) -> list[str]:
    state = await get_user_state_parsed(user_id)

    if state is None:
        return []

    patterns = []

    nav_flow = state.get("navigation_flow", [])
    page_counts = state.get("page_visit_counts", {})
    session_id = state.get("current_session_id")

    # 1. Back-and-forth detection (user is stuck/confused)
    back_forth = _detect_back_forth(nav_flow)
    if back_forth:
        patterns.append(back_forth)

    # 2. Repeated page visits
    for page, count in page_counts.items():
        if count >= 3:
            pattern = f"Returned to {page} {count} times (showing high interest or confusion)"
            patterns.append(pattern)
            await upsert_pattern(
                user_id=user_id,
                pattern_type="repeated_visit",
                description=pattern,
                last_seen=datetime.now(timezone.utc)
            )

    # 3. Missing help pages (user hasn't checked documentation)
    visited = set(page_counts.keys())
    missing_help = _detect_missing_help_pages(visited)
    if missing_help:
        patterns.append(missing_help)

    # 4. Browse-without-action pattern
    if session_id:
        browse_pattern = await _detect_browse_without_action(session_id)
        if browse_pattern:
            patterns.append(browse_pattern)

    # 5. Incomplete workflow detection
    incomplete = _detect_incomplete_workflow(visited, nav_flow)
    if incomplete:
        patterns.extend(incomplete)

    return patterns


def _detect_back_forth(nav_flow: list[str]) -> Optional[str]:
    if len(nav_flow) < 4:
        if len(nav_flow) >= 3:
            last3 = nav_flow[-3:]
            if last3[0] == last3[2] and last3[0] != last3[1]:
                return f"Returned to {last3[0]} after visiting {last3[1]} (may need guidance)"
        return None

    last4 = nav_flow[-4:]
    if last4[0] == last4[2] and last4[1] == last4[3] and last4[0] != last4[1]:
        return f"Navigating back and forth between {last4[0]} and {last4[1]} (may be confused)"

    return None


def _detect_missing_help_pages(visited: set[str]) -> Optional[str]:
    help_pages = {"faq", "help", "docs", "documentation", "support", "guide", "guides"}
    has_visited_help = bool(visited & help_pages)

    interest_pages = {"pricing", "features", "plans", "products", "demo"}
    has_shown_interest = bool(visited & interest_pages)

    if has_shown_interest and not has_visited_help:
        return "Has not visited FAQ or documentation"

    return None


async def _detect_browse_without_action(session_id: str) -> Optional[str]:
    events = await get_session_events(session_id)
    if len(events) < 5:
        return None

    pageviews = sum(1 for e in events if e.get("event_type") in ("$pageview", "pageview"))
    clicks = sum(1 for e in events if e.get("event_type") in ("$autocapture", "autocapture", "click"))

    if pageviews > 5 and clicks < 2:
        return "Browsing without clicking - may be looking for something specific"

    return None


def _detect_incomplete_workflow(visited: set[str], nav_flow: list[str]) -> list[str]:
    patterns = []

    checkout_start = {"pricing", "plans", "cart", "basket"}
    checkout_complete = {"checkout", "payment", "success", "thank_you", "confirmation"}

    if visited & checkout_start and not visited & checkout_complete:
        patterns.append("Viewed pricing but hasn't started checkout")

    signup_start = {"signup", "register", "sign_up", "create_account"}
    signup_complete = {"welcome", "dashboard", "verify", "confirm"}

    if visited & signup_start and not visited & signup_complete:
        patterns.append("Started signup but didn't complete")

    contact_start = {"contact", "demo", "schedule", "book"}
    contact_complete = {"thank_you", "confirmation", "scheduled"}

    if visited & contact_start and not visited & contact_complete:
        patterns.append("Visited contact/demo page but hasn't submitted")

    return patterns


async def generate_session_summary(session_id: str) -> str:
    events = await get_session_events(session_id)

    if not events:
        return "No activity in current session"

    pages = []
    clicks = []

    for e in events:
        event_type = e.get("event_type", "")
        semantic_label = e.get("semantic_label", "")

        if event_type in ("$pageview", "pageview"):
            page_url = e.get("page_url", "")
            page = extract_page_name(page_url)
            if page and page != "unknown" and (not pages or pages[-1] != page):
                pages.append(page)

        elif "clicked" in semantic_label.lower():
            if semantic_label not in clicks:
                clicks.append(semantic_label)

    parts = []

    if pages:
        flow = " -> ".join(pages[:6])
        if len(pages) > 6:
            flow += f" (and {len(pages) - 6} more)"
        parts.append(f"User visited {len(pages)} pages ({flow})")

    if clicks:
        unique_clicks = clicks[:3]
        click_text = ", ".join(unique_clicks)
        if len(clicks) > 3:
            click_text += f" and {len(clicks) - 3} more actions"
        parts.append(f"clicked: {click_text}")

    if len(events) >= 2:
        try:
            start = datetime.fromisoformat(events[0]["timestamp"])
            end = datetime.fromisoformat(events[-1]["timestamp"])
            duration_secs = (end - start).total_seconds()
            if duration_secs > 60:
                mins = int(duration_secs / 60)
                parts.append(f"session duration: {mins} minute{'s' if mins != 1 else ''}")
        except (ValueError, KeyError):
            pass

    return "; ".join(parts) if parts else "Brief visit with minimal activity"


def generate_suggested_help(patterns: list[str], nav_flow: list[str]) -> str:
    suggestions = []

    for pattern in patterns:
        pattern_lower = pattern.lower()

        if "back and forth" in pattern_lower or "navigating" in pattern_lower:
            suggestions.append("User seems confused - offer direct assistance")

        if "pricing" in pattern_lower and "checkout" not in pattern_lower:
            suggestions.append("May need help choosing a plan")

        if "faq" in pattern_lower or "documentation" in pattern_lower:
            suggestions.append("Could benefit from links to help resources")

        if "browsing without clicking" in pattern_lower:
            suggestions.append("Ask if they're looking for something specific")

        if "signup" in pattern_lower and "complete" not in pattern_lower:
            suggestions.append("May need help with registration")

    if nav_flow:
        last_page = nav_flow[-1].lower()
        page_suggestions = {
            "pricing": "Offer to explain plan differences",
            "plans": "Offer to explain plan differences",
            "features": "Ask which features they're most interested in",
            "contact": "Offer to answer questions directly",
            "checkout": "Check if they need help completing purchase",
            "cart": "Ask if they have questions about their selection",
            "demo": "Offer to schedule a personalized demo",
        }

        if last_page in page_suggestions:
            suggestions.append(page_suggestions[last_page])

    unique_suggestions = list(dict.fromkeys(suggestions))
    return " | ".join(unique_suggestions[:2]) if unique_suggestions else "User is browsing normally"
