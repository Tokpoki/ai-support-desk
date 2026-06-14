from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.core.cache import cache_status
from app.core.config import settings
from app.core.database import Base, engine

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI Support Desk API",
    description="LLM-assisted customer support ticket analysis API.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "environment": settings.app_env}


@app.get("/health/dependencies")
def dependency_check() -> dict[str, dict[str, str]]:
    return {"cache": cache_status(), "database": {"provider": "sqlalchemy", "mode": "configured"}}


app.include_router(router, prefix="/api")
