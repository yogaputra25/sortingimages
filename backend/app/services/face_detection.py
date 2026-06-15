import io
import numpy as np
import cv2
from app.config import settings
from app.services.minio_service import get_minio
from app.services.storage import get_object_path

BUCKET = settings.MINIO_BUCKET
_face_analyzer = None


def _get_analyzer():
    global _face_analyzer
    if _face_analyzer is None:
        try:
            import insightface
            from insightface.app import FaceAnalysis
            _face_analyzer = FaceAnalysis(name="buffalo_l", providers=["CPUExecutionProvider"])
            _face_analyzer.prepare(ctx_id=0, det_size=(640, 640))
        except Exception:
            from insightface.app import FaceAnalysis
            _face_analyzer = FaceAnalysis(name="buffalo_l")
            _face_analyzer.prepare(ctx_id=-1, det_size=(640, 640))
    return _face_analyzer


def detect_faces_from_buffer(image_data: bytes, confidence_threshold: float = 0.0) -> list[dict]:
    """
    Detect faces from raw image bytes.

    Args:
        image_data: Raw image bytes (JPEG, PNG, etc.)
        confidence_threshold: Minimum detection score to include a face.

    Returns:
        List of dicts with keys: bbox, embedding, det_score
    """
    img_bytes = np.frombuffer(image_data, dtype=np.uint8)
    img = cv2.imdecode(img_bytes, cv2.IMREAD_COLOR)
    if img is None:
        img = cv2.imdecode(img_bytes, cv2.IMREAD_UNCHANGED)
    if img is None:
        return []

    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    analyzer = _get_analyzer()
    faces = analyzer.get(img)

    results = []
    for face in faces:
        score = float(face.det_score) if hasattr(face, "det_score") else 0.0
        if score < confidence_threshold:
            continue
        results.append({
            "bbox": face.bbox.tolist() if hasattr(face.bbox, "tolist") else list(face.bbox),
            "embedding": face.embedding.tolist() if hasattr(face.embedding, "tolist") else list(face.embedding),
            "det_score": score,
        })

    return results


def detect_faces(session_id: str, file_id: str, filename: str) -> list[dict]:
    """
    Detect faces from a photo stored in MinIO.
    """
    client = get_minio()
    obj_path = get_object_path(session_id, file_id, "original", filename)
    response = client.get_object(BUCKET, obj_path)
    image_data = response.read()
    response.close()
    response.release_conn()

    return detect_faces_from_buffer(image_data)
