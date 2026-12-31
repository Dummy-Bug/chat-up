from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import langsmith
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from langsmith import Client

from closeai_chatup.configs import Settings
from closeai_chatup.deps import shutdown_runtime
from closeai_chatup.routers import auth, chat, health, memory, threads

ALLOWED_ORIGINS: list[str] = ["http://localhost:5173"]


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    yield
    shutdown_runtime()


def configure_langsmith(settings: Settings) -> None:
    if not settings.langsmith_tracing:
        return
    client: Client = Client(
        api_url=settings.langsmith_endpoint,
        api_key=settings.langsmith_api_key.get_secret_value(),
    )
    langsmith.configure(
        enabled=True,
        project_name=settings.langsmith_project,
        client=client,
    )


def create_app() -> FastAPI:
    settings: Settings = Settings()
    configure_langsmith(settings)
    app: FastAPI = FastAPI(title="Chat-Up", lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=ALLOWED_ORIGINS,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(health.router)
    app.include_router(auth.router)
    app.include_router(memory.router)
    app.include_router(threads.router)
    app.include_router(chat.router)
    return app


def main() -> None:
    app: FastAPI = create_app()
    host: str = "127.0.0.1"
    port: int = 3000
    uvicorn.run(app, host=host, port=port, reload=False)


if __name__ == "__main__":
    main()
