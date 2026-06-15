from app.services.faiss_service import FaissService
from app.services.index_service import IndexService

faiss_service = FaissService()
index_service = IndexService(faiss_service)
