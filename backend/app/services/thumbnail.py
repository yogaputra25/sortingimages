import io
from PIL import Image, ImageFilter
from app.services.storage import get_object_path
from app.services.minio_service import get_minio
import os

BUCKET = os.getenv("MINIO_BUCKET", "photos")
THUMB_MAX_SIZE = 400
THUMB_QUALITY = 85


def generate_thumbnail(session_id: str, file_id: str, filename: str) -> bytes:
    client = get_minio()
    obj_path = get_object_path(session_id, file_id, "original", filename)
    response = client.get_object(BUCKET, obj_path)
    image_data = response.read()
    response.close()
    response.release_conn()

    img = Image.open(io.BytesIO(image_data))
    img.thumbnail((THUMB_MAX_SIZE, THUMB_MAX_SIZE), Image.LANCZOS)

    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")

    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=THUMB_QUALITY)
    return buf.getvalue()


def upload_thumbnail(session_id: str, file_id: str, data: bytes):
    client = get_minio()
    key = f"{session_id}/thumbnails/{file_id}.jpg"
    client.put_object(BUCKET, key, io.BytesIO(data), len(data), content_type="image/jpeg")
