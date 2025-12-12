from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.config import POSTHOG_API_KEY, POSTHOG_HOST

router = APIRouter(prefix="/demo", tags=["frontend"])

templates = Jinja2Templates(directory="frontend/templates")


def get_context(request: Request, title: str) -> dict:
    return {
        "request": request,
        "title": title,
        "posthog_api_key": POSTHOG_API_KEY,
        "posthog_host": POSTHOG_HOST,
    }


@router.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", get_context(request, "Home"))


@router.get("/pricing", response_class=HTMLResponse)
async def pricing(request: Request):
    return templates.TemplateResponse("pricing.html", get_context(request, "Pricing"))


@router.get("/features", response_class=HTMLResponse)
async def features(request: Request):
    return templates.TemplateResponse("features.html", get_context(request, "Features"))


@router.get("/contact", response_class=HTMLResponse)
async def contact(request: Request):
    return templates.TemplateResponse("contact.html", get_context(request, "Contact"))
