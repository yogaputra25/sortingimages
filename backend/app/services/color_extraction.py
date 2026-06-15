import io
import numpy as np
from PIL import Image
from sklearn.cluster import KMeans
from app.config import settings
from app.services.minio_service import get_minio
from app.services.storage import get_object_path

BUCKET = settings.MINIO_BUCKET


def _crop_body_region(img: Image.Image, face_bbox: list[float] | None, face_height_factor: float = 2.0) -> Image.Image:
    w, h = img.size
    if face_bbox and len(face_bbox) == 4:
        x1, y1, x2, y2 = face_bbox
        face_h = y2 - y1
        body_y1 = int(y2)
        body_y2 = min(h, int(y2 + face_h * face_height_factor))
        body_x1 = max(0, int(x1 - face_h * 0.3))
        body_x2 = min(w, int(x2 + face_h * 0.3))
        return img.crop((body_x1, body_y1, body_x2, body_y2))
    return img


def _rgb_to_hex(rgb: tuple) -> str:
    return "#{:02x}{:02x}{:02x}".format(int(rgb[0]), int(rgb[1]), int(rgb[2]))


def extract_dominant_colors(
    session_id: str, file_id: str, filename: str,
    face_bbox: list[float] | None = None, k: int = 3
) -> list[dict]:
    client = get_minio()
    obj_path = get_object_path(session_id, file_id, "original", filename)
    response = client.get_object(BUCKET, obj_path)
    image_data = response.read()
    response.close()
    response.release_conn()

    img = Image.open(io.BytesIO(image_data))
    body = _crop_body_region(img, face_bbox)

    body = body.resize((100, 100), Image.LANCZOS)
    pixels = np.array(body).reshape(-1, 3)

    if len(pixels) < k:
        return [{"hex": "#000000", "percentage": 100.0}]

    kmeans = KMeans(n_clusters=k, random_state=42, n_init="auto")
    labels = kmeans.fit_predict(pixels)
    counts = np.bincount(labels)
    total = counts.sum()

    colors = []
    for i in range(k):
        percentage = round(float(counts[i]) / total * 100, 1)
        hex_color = _rgb_to_hex(kmeans.cluster_centers_[i])
        colors.append({"hex": hex_color, "percentage": percentage})

    colors.sort(key=lambda c: c["percentage"], reverse=True)
    return colors
