from fastapi import APIRouter
from app.services import index_service, faiss_service
from app.utils.logger import logger

router = APIRouter()


@router.post("/reindex")
async def reindex():
    """
    Rebuild the FAISS index from all face embeddings in the database.
    """
    if index_service.is_rebuilding:
        return {
            "success": True,
            "message": "Index rebuild already in progress",
            "status": "in_progress",
        }

    try:
        await index_service.rebuild_index()
        return {
            "success": True,
            "message": "Index rebuild completed",
            "status": "completed",
            "total_vectors": faiss_service.size,
        }
    except Exception as e:
        logger.error("Reindex failed: %s", str(e))
        return {
            "success": False,
            "message": f"Index rebuild failed: {str(e)}",
            "status": "error",
        }


@router.get("/index/status")
async def index_status():
    """
    Get current FAISS index status.
    """
    return {
        "success": True,
        "is_built": faiss_service.is_built,
        "total_vectors": faiss_service.size,
        "is_rebuilding": index_service.is_rebuilding,
        "dimension": faiss_service.dimension,
    }
