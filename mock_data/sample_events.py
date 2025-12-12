import random
from datetime import datetime, timedelta

from app.models import PostHogEvent


# Sample page URLs
PAGES = [
    "/",
    "/pricing",
    "/features",
    "/about",
    "/contact",
    "/docs",
    "/blog",
    "/signup",
    "/login",
    "/dashboard",
    "/settings",
    "/billing",
    "/upgrade",
]

# Sample button elements
BUTTONS = [
    {"tag": "button", "text": "Sign Up", "class": "btn-primary"},
    {"tag": "button", "text": "Get Started", "class": "cta-button"},
    {"tag": "button", "text": "Upgrade", "class": "upgrade-btn"},
    {"tag": "a", "text": "Learn More", "class": "link"},
    {"tag": "button", "text": "Submit", "class": "submit-btn"},
    {"tag": "button", "text": "Contact Sales", "class": "sales-btn"},
    {"tag": "a", "text": "View Pricing", "class": "pricing-link"},
    {"tag": "input", "text": "", "class": "search-input"},
    {"tag": "button", "text": "Add to Cart", "class": "cart-btn"},
    {"tag": "button", "text": "Checkout", "class": "checkout-btn"},
]


def generate_pageview_event(user_id: str, timestamp: datetime, page: str) -> PostHogEvent:
    """Generate a pageview event."""
    return PostHogEvent(
        event="$pageview",
        distinct_id=user_id,
        timestamp=timestamp.isoformat(),
        properties={
            "$current_url": f"https://example.com{page}",
            "$pathname": page,
            "$referrer": "https://google.com",
            "$device_type": random.choice(["Desktop", "Mobile", "Tablet"]),
            "$browser": random.choice(["Chrome", "Firefox", "Safari"]),
        }
    )


def generate_click_event(user_id: str, timestamp: datetime, page: str, button: dict) -> PostHogEvent:
    """Generate an autocapture click event."""
    return PostHogEvent(
        event="$autocapture",
        distinct_id=user_id,
        timestamp=timestamp.isoformat(),
        properties={
            "$current_url": f"https://example.com{page}",
            "$pathname": page,
            "$element_tag": button["tag"],
            "$element_text": button["text"],
            "$el_attr__class": button["class"],
            "$event_type": "click",
        }
    )


def generate_user_session(user_id: str, start_time: datetime = None) -> list[PostHogEvent]:
    """
    Generate a realistic user session with multiple events.

    Simulates a user browsing flow:
    1. Land on homepage
    2. Browse a few pages
    3. Maybe click some buttons
    4. Leave
    """
    events = []
    start = start_time or datetime.utcnow()
    current_time = start

    # Number of pages to visit (2-7)
    num_pages = random.randint(2, 7)

    # Start with homepage or random page
    pages_to_visit = random.sample(PAGES, min(num_pages, len(PAGES)))
    if "/" not in pages_to_visit:
        pages_to_visit[0] = "/"

    for i, page in enumerate(pages_to_visit):
        # Add some time between pages (10-120 seconds)
        if i > 0:
            current_time += timedelta(seconds=random.randint(10, 120))

        # Pageview
        events.append(generate_pageview_event(user_id, current_time, page))

        # Random chance of clicking something on the page (40%)
        if random.random() < 0.4:
            current_time += timedelta(seconds=random.randint(3, 30))
            button = random.choice(BUTTONS)
            events.append(generate_click_event(user_id, current_time, page, button))

            # Small chance of multiple clicks (20%)
            if random.random() < 0.2:
                current_time += timedelta(seconds=random.randint(2, 10))
                button = random.choice(BUTTONS)
                events.append(generate_click_event(user_id, current_time, page, button))

    return events


def generate_test_data(num_users: int = 5, sessions_per_user: int = 3) -> list[PostHogEvent]:
    """
    Generate test data for multiple users.

    Each user gets multiple sessions spread over time.
    """
    all_events = []
    base_time = datetime.utcnow() - timedelta(hours=24)

    for i in range(num_users):
        user_id = f"user_{i + 1:03d}"

        for j in range(sessions_per_user):
            # Space sessions apart (1-4 hours)
            session_start = base_time + timedelta(hours=random.randint(1, 4) * (j + 1))
            session_events = generate_user_session(user_id, session_start)
            all_events.extend(session_events)

    # Sort by timestamp
    all_events.sort(key=lambda e: e.timestamp or "")

    return all_events


# Predefined user journeys for testing specific patterns
def generate_checkout_abandonment_journey(user_id: str) -> list[PostHogEvent]:
    """Generate a user who repeatedly visits pricing but never completes purchase."""
    events = []
    base_time = datetime.utcnow() - timedelta(hours=2)

    # Visit pricing page multiple times
    for i in range(4):
        t = base_time + timedelta(minutes=i * 30)
        events.append(generate_pageview_event(user_id, t, "/pricing"))
        t += timedelta(seconds=15)
        events.append(generate_click_event(user_id, t, "/pricing", {"tag": "button", "text": "View Plans", "class": "plans-btn"}))
        t += timedelta(seconds=10)
        events.append(generate_pageview_event(user_id, t, "/billing"))
        # Never complete checkout

    return events


def generate_power_user_journey(user_id: str) -> list[PostHogEvent]:
    """Generate an engaged power user who explores many features."""
    events = []
    base_time = datetime.utcnow() - timedelta(hours=1)
    t = base_time

    # Active user exploring features
    for page in ["/", "/features", "/docs", "/dashboard", "/settings"]:
        events.append(generate_pageview_event(user_id, t, page))
        t += timedelta(seconds=30)

        # Multiple clicks per page
        for _ in range(random.randint(2, 4)):
            events.append(generate_click_event(user_id, t, page, random.choice(BUTTONS)))
            t += timedelta(seconds=10)

        t += timedelta(minutes=5)

    return events
