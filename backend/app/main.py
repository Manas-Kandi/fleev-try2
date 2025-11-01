from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .db import ensure_schemas, engine
from .models import Base
from .routers import goals, tools, activity, approvals


def create_app() -> FastAPI:
    app = FastAPI(title="Fleev Agent Platform", version="0.1.0")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/health")
    def health():
        return {"status": "ok"}

    app.include_router(goals.router)
    app.include_router(tools.router)
    app.include_router(activity.router)
    app.include_router(approvals.router)
    return app


ensure_schemas()
Base.metadata.create_all(bind=engine)
app = create_app()

