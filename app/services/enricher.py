from typing import Any, Optional
from urllib.parse import urlparse

from app.utils import extract_page_name


def generate_semantic_label(
    event_type: str,
    element_tag: Optional[str],
    element_text: Optional[str],
    page_url: Optional[str],
    properties: dict[str, Any]
) -> str:
    if event_type in ("$pageview", "pageview"):
        page_name = extract_page_name(page_url or properties.get("$current_url", ""))
        return f"Viewed {page_name} page"

    if event_type in ("$pageleave", "pageleave"):
        page_name = extract_page_name(page_url or properties.get("$current_url", ""))
        return f"Left {page_name} page"

    if event_type in ("$autocapture", "autocapture", "click"):
        return _generate_click_label(element_tag, element_text, properties)

    if event_type in ("$submit", "submit", "form_submit"):
        form_name = properties.get("$form_name") or element_text or "a form"
        return f"Submitted {form_name}"

    if event_type.startswith("$"):
        readable = event_type[1:].replace("_", " ").title()
        return readable

    readable_event = event_type.replace("_", " ").replace("-", " ").title()
    return readable_event


def _generate_click_label(
    element_tag: Optional[str],
    element_text: Optional[str],
    properties: dict[str, Any]
) -> str:
    tag = element_tag or properties.get("$element_tag", "element")
    text = element_text or properties.get("$element_text", "")

    if text:
        text = text.strip()[:50]
        if len(text) > 47:
            text = text[:47] + "..."

    tag_names = {
        "button": "button",
        "a": "link",
        "input": "input field",
        "select": "dropdown",
        "textarea": "text area",
        "img": "image",
        "div": "section",
        "span": "text",
        "li": "list item",
        "nav": "navigation",
    }

    readable_tag = tag_names.get(tag.lower() if tag else "", "element")

    if text:
        return f"Clicked '{text}' {readable_tag}"

    el_class = properties.get("$el_attr__class", "")
    if el_class:
        class_hint = el_class.split()[0] if el_class else ""
        if class_hint:
            return f"Clicked {class_hint} {readable_tag}"

    return f"Clicked {readable_tag}"


def extract_page_hierarchy(url: str, properties: dict[str, Any]) -> str:
    parts = []

    if url:
        try:
            parsed = urlparse(url)
            path = parsed.path.strip("/")
            if path:
                segments = [s.replace("-", "_") for s in path.split("/") if s]
                parts.extend(segments)
            else:
                parts.append("home")
        except Exception:
            parts.append("unknown")

    component = properties.get("$component") or properties.get("component")
    if component:
        parts.append(component)

    el_class = properties.get("$el_attr__class", "")
    if el_class:
        first_class = el_class.split()[0] if el_class else ""
        if first_class and first_class not in parts:
            parts.append(first_class)

    return " > ".join(parts) if parts else "unknown"
