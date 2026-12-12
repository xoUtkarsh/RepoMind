import logging

from contextlib import asynccontextmanager

import torch

from fastapi import FastAPI

from fastapi.middleware.cors import CORSMiddleware

from backend.app.api import repository, chat

from backend.app.core.config import settings

from backend.app.services.repository_service import (
    RepositoryService
)


logging.basicConfig(
    level=logging.INFO,
    format=(
        "%(asctime)s | "
        "%(levelname)s | "
        "%(name)s | "
        "%(message)s"
    )
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info("Starting RepoMind application")

    app.state.repository_service = RepositoryService()

    yield

    logger.info("Stopping RepoMind application")

    del app.state.repository_service


app = FastAPI(
    title=settings.app_name,
    description=(
        "AI-powered codebase intelligence "
        "using Retrieval-Augmented Generation"
    ),
    version="1.0.0",
    lifespan=lifespan
)


app.add_middleware(
    CORSMiddleware,

    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],

    allow_credentials=False,

    allow_methods=[
        "GET",
        "POST",
        "DELETE"
    ],

    allow_headers=[
        "Content-Type"
    ]
)


app.include_router(repository.router)

app.include_router(chat.router)


@app.get("/")
def root():

    return {
        "application": "RepoMind",
        "version": "1.0.0",
        "documentation": "/docs"
    }


@app.get(
    "/api/health",
    tags=["Health"]
)
def health_check():

    gpu_available = torch.cuda.is_available()

    return {
        "status": "UP",
        "application": settings.app_name,
        "gpu_available": gpu_available,
        "device": (
            torch.cuda.get_device_name(0)
            if gpu_available
            else "CPU"
        ),
        "llm_model": settings.llm_model,
        "embedding_model": settings.embedding_model
    }