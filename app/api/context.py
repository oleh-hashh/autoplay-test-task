from fastapi import APIRouter, HTTPException, Query

from app.models import UserContext
from app.services.context import build_user_context, format_context_for_llm

router = APIRouter(prefix="/context", tags=["context"])


@router.get("/user/{user_id}", response_model=UserContext)
async def get_user_context(
    user_id: str,
    limit: int = Query(default=20, ge=1, le=100, description="Number of recent events to include")
):
    try:
        context = await build_user_context(user_id, limit=limit)
        return context
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/user/{user_id}/formatted")
async def get_formatted_context(
    user_id: str,
    limit: int = Query(default=20, ge=1, le=100)
):
    try:
        context = await build_user_context(user_id, limit=limit)
        formatted = format_context_for_llm(context)
        return {"user_id": user_id, "formatted_context": formatted}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
