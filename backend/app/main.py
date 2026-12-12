from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.research import router as research_router
from app.services.cache import init_cache_db
from app.core.config import settings


@asynccontextmanager
async def lifespan(_app: FastAPI):
    await init_cache_db()
    yield


app = FastAPI(title="Company Research Agent API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ] + ([settings.frontend_url] if settings.frontend_url else []),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(research_router)


@app.get("/api/health")
async def health_check() -> dict[str, str]:
    return {"status": "ok"}