import numpy as np
from collections import defaultdict
from app.services.faiss_service import FaissService
from app.repositories.face_repository import FaceRepository
from app.repositories.photo_repository import PhotoRepository
from app.utils.logger import logger


class SearchService:
    """
    Orchestrates face search: FAISS nearest-neighbor → group by photo_id →
    highest similarity per photo → sort descending → deduplicate.
    """

    def __init__(
        self,
        faiss_service: FaissService,
        face_repo: FaceRepository,
        photo_repo: PhotoRepository,
    ):
        self.faiss = faiss_service
        self.face_repo = face_repo
        self.photo_repo = photo_repo

    async def search(
        self,
        query_embedding: np.ndarray,
        top_k: int = 50,
        similarity_threshold: float = 0.4,
        page: int = 1,
        size: int = 20,
    ) -> dict:
        """
        Full search flow:
          1. Normalize query embedding
          2. FAISS search for top-K similar faces
          3. Batch-fetch face metadata (photo_id) from DB
          4. Group results by photo_id
          5. Use highest similarity per photo as the photo score
          6. Sort by score descending
          7. Paginate
          8. Deduplicate by photo_id
        """
        if not self.faiss.is_built:
            logger.warning("FAISS index not built, cannot search")
            return {
                "success": True,
                "total": 0,
                "page": page,
                "size": size,
                "data": [],
            }

        norm_emb = query_embedding.astype(np.float32)
        norm = np.linalg.norm(norm_emb)
        if norm > 0:
            norm_emb /= norm

        raw_results = self.faiss.search(norm_emb, k=top_k)
        if not raw_results:
            return {
                "success": True,
                "total": 0,
                "page": page,
                "size": size,
                "data": [],
            }

        face_ids = [fid for fid, _ in raw_results]
        face_scores = {fid: score for fid, score in raw_results}

        faces = await self.face_repo.get_by_face_ids(face_ids)

        photo_groups: dict[str, list[tuple[str, float]]] = defaultdict(list)
        for face in faces:
            score = face_scores.get(face.face_id, 0.0)
            if score < similarity_threshold:
                continue
            photo_groups[face.photo_id].append((face.face_id, score))

        if not photo_groups:
            return {
                "success": True,
                "total": 0,
                "page": page,
                "size": size,
                "data": [],
            }

        photo_scores: list[tuple[str, float, int]] = []
        for photo_id, face_list in photo_groups.items():
            best_score = max(s for _, s in face_list)
            photo_scores.append((photo_id, best_score, len(face_list)))

        photo_scores.sort(key=lambda x: x[1], reverse=True)

        total = len(photo_scores)
        start = (page - 1) * size
        end = start + size
        page_items = photo_scores[start:end]

        photo_ids = [pid for pid, _, _ in page_items]
        photos_map = await self.photo_repo.get_by_photo_ids(photo_ids)

        data = []
        for pid, score, fc in page_items:
            photo = photos_map.get(pid)
            if photo is None:
                continue
            data.append({
                "photo_id": photo.id,
                "photo_key": pid,
                "similarity": round(score, 4),
                "image_url": f"/api/photos/{pid}/thumbnail",
                "faces_count": fc,
            })

        return {
            "success": True,
            "total": total,
            "page": page,
            "size": size,
            "data": data,
        }
