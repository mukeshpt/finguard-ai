from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import auth, dashboard, evidence, investigations, reports, system
from app.core.config import get_settings
from app.db.base import Base
from app.db.seed import seed_knowledge_and_demo_data
from app.db.session import SessionLocal, engine


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_knowledge_and_demo_data(db)
    finally:
        db.close()
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="FinGuard AI — Financial Misinformation Debugger API",
        description=(
            "Evidence-grounded financial misinformation detection, deterministic quantitative verification, "
            "RAG evidence attribution, and granular claim-span analysis API."
        ),
        version="1.0.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type"],
    )

    @app.middleware("http")
    async def add_security_headers(request: Request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        return response

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(_request: Request, _exc: Exception):
        return JSONResponse(
            status_code=500,
            content={"detail": "An internal server error occurred while processing the request."},
        )

    app.include_router(system.router, prefix="/api")
    app.include_router(auth.router, prefix="/api")
    app.include_router(investigations.router, prefix="/api")
    app.include_router(reports.router, prefix="/api")
    app.include_router(evidence.router, prefix="/api")
    app.include_router(dashboard.router, prefix="/api")

    @app.get("/")
    def root():
        return {
            "name": settings.app_name,
            "docs_url": "/docs",
            "health_url": "/api/system/health",
        }

    return app


app = create_app()
