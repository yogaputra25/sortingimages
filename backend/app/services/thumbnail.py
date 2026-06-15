import io
from PIL import Image
from app.services.storage import get_object_path
from app.services.minio_service import get_minio
from app.config import settings

BUCKET = settings.MINIO_BUCKET
THUMB_MAX_SIZE = settings.THUMB_MAX_SIZE
THUMB_QUALITY = settings.THUMB_QUALITY


def generate_thumbnail_from_buffer(image_data: bytes) -> bytes:
    img = Image.open(io.BytesIO(image_data))
    img.thumbnail((THUMB_MAX_SIZE, THUMB_MAX_SIZE), Image.LANCZOS)

    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")

    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=THUMB_QUALITY)
    return buf.getvalue()


def generate_thumbnail(session_id: str, file_id: str, filename: str) -> bytes:
    client = get_minio()
    obj_path = get_object_path(session_id, file_id, "original", filename)
    response = client.get_object(BUCKET, obj_path)
    image_data = response.read()
    response.close()
    response.release_conn()

    return generate_thumbnail_from_buffer(image_data)


def upload_thumbnail(session_id: str, file_id: str, data: bytes):
    client = get_minio()
    key = f"{session_id}/thumbnails/{file_id}.jpg"
    client.put_object(BUCKET, key, io.BytesIO(data), len(data), content_type="image/jpeg")
