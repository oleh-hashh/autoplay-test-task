from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.models.database import init_db, close_db
from app.api.ingest import router as ingest_router
from app.api.context import router as context_router
from app.api.simulate import router as simulate_router
from app.api.frontend import router as frontend_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield
    await close_db()


app = FastAPI(
    title="PostHog Event Pipeline",
    description="""
    A real-time event pipeline that ingests PostHog events, normalizes them
    into an LLM-friendly format, and exposes context for AI chatbots.

    ## Features

    - **Event Ingestion**: Receive PostHog webhook events in real-time
    - **Normalization**: Convert raw events into structured, semantic data
    - **Pattern Detection**: Identify user behavioral patterns
    - **Context API**: Generate LLM-ready context for personalized AI responses
    """,
    version="0.1.0",
    lifespan=lifespan
)

app.include_router(ingest_router)
app.include_router(context_router)
app.include_router(simulate_router)
app.include_router(frontend_router)


@app.get("/")
async def root():
    return {
        "status": "healthy",
        "service": "PostHog Event Pipeline",
        "version": "0.1.0"
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "database": "connected",
        "endpoints": {
            "ingest": "/ingest",
            "context": "/context/user/{user_id}",
            "simulate": "/simulate/generate"
        }
    }
