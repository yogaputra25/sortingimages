import io
import numpy as np
from PIL import Image
from app.config import settings
from app.services.minio_service import get_minio
from app.services.storage import get_object_path

BUCKET = settings.MINIO_BUCKET
_reader = None


def _get_reader():
    global _reader
    if _reader is None:
        import easyocr
        _reader = easyocr.Reader(["en"], gpu=False)
    return _reader


def _crop_chest_region(img: Image.Image, face_bbox: list[float] | None) -> Image.Image:
    w, h = img.size
    if face_bbox and len(face_bbox) == 4:
        x1, y1, x2, y2 = face_bbox
        chest_y1 = int(y2)
        chest_y2 = min(h, int(y2 + (y2 - y1) * 1.5))
        chest_x1 = max(0, int(x1 - (x2 - x1) * 0.3))
        chest_x2 = min(w, int(x2 + (x2 - x1) * 0.3))
        return img.crop((chest_x1, chest_y1, chest_x2, chest_y2))
    center_y = h // 2
    crop_h = h // 3
    return img.crop((0, center_y, w, min(h, center_y + crop_h)))


def read_bib_number(session_id: str, file_id: str, filename: str, face_bbox: list[float] | None = None) -> dict:
    client = get_minio()
    obj_path = get_object_path(session_id, file_id, "original", filename)
    response = client.get_object(BUCKET, obj_path)
    image_data = response.read()
    response.close()
    response.release_conn()

    img = Image.open(io.BytesIO(image_data))
    chest = _crop_chest_region(img, face_bbox)

    chest_np = np.array(chest.convert("RGB"))
    reader = _get_reader()
    results = reader.readtext(chest_np)

    for bbox, text, conf in results:
        digits = "".join(c for c in text if c.isdigit())
        if digits:
            return {"text": digits, "confidence": round(float(conf), 3), "raw_text": text}

    return {"text": "", "confidence": 0.0, "raw_text": ""}
