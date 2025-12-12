from urllib.parse import urlparse


def extract_page_name(url: str) -> str:
    if not url:
        return "unknown"

    try:
        parsed = urlparse(url)
        path = parsed.path.strip("/")

        if not path:
            return "home"

        segments = [s for s in path.split("/") if s]
        if not segments:
            return "home"

        page = segments[-1]

        page = page.replace("-", "_").split(".")[0]

        return page or "home"
    except Exception:
        return "unknown"
