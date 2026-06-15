from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import init_db
from app.services import faiss_service, index_service
from app.routers import (
    upload_router, search_router, photo_router, index_router,
    process, export, ws,
)
from app.config import settings
from app.utils.logger import logger


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting %s v%s", settings.APP_NAME, settings.VERSION)
    await init_db()
    await index_service.load_or_rebuild()
    yield
    faiss_service.save()
    logger.info("Shutdown complete")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload_router.router, prefix="/api/upload", tags=["upload"])
app.include_router(search_router.router, prefix="/api/search", tags=["search"])
app.include_router(photo_router.router, prefix="/api/photos", tags=["photos"])
app.include_router(index_router.router, prefix="/api", tags=["index"])
app.include_router(process.router, prefix="/api/process", tags=["process"])
app.include_router(export.router, prefix="/api/export", tags=["export"])
app.include_router(ws.router, prefix="/ws", tags=["ws"])


@app.get("/api/health")
async def health():
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "version": settings.VERSION,
        "faiss_built": faiss_service.is_built,
        "faiss_vectors": faiss_service.size,
    }
