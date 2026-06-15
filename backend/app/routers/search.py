import json
import os
import io
import numpy as np
import cv2
from fastapi import APIRouter, UploadFile, File, Query
from app.services.minio_service import get_minio
from app.services.face_detection import detect_faces, _get_analyzer

router = APIRouter()
BUCKET = os.getenv("MINIO_BUCKET", "photos")

_face_index: dict[str, list[float]] = {}
_ocr_index: dict[str, dict] = {}
_group_index: dict[str, str] = {}
_index_built_for: str | None = None


def rebuild_index(session_id: str):
    global _face_index, _ocr_index, _index_built_for
    if _index_built_for == session_id:
        return
    client = get_minio()
    prefix_results = f"{session_id}/results/"
    _face_index.clear()
    _ocr_index.clear()

    try:
        objects = client.list_objects(BUCKET, prefix=prefix_results, recursive=True)
        for obj in objects:
            name = obj.object_name
            parts = name.split("/")[-1].split("_", 1)
            if len(parts) != 2:
                continue
            file_id = parts[0]
            result_type = parts[1].replace(".json", "")
            response = client.get_object(BUCKET, obj.object_name)
            data = json.loads(response.read())
            response.close()
            response.release_conn()

            if result_type == "face" and "faces" in data and data["faces"]:
                _face_index[file_id] = data["faces"][0].get("embedding", [])
            elif result_type == "ocr":
                _ocr_index[file_id] = data
    except Exception:
        pass
    _index_built_for = session_id


@router.get("/bib")
async def search_bib(q: str = Query(""), session_id: str = "default"):
    rebuild_index(session_id)
    results = []
    q = q.lower()
    for file_id, ocr_data in _ocr_index.items():
        text = ocr_data.get("text", "")
        if text and text.lower().startswith(q):
            results.append({
                "fileId": file_id,
                "bibNumber": text,
                "confidence": ocr_data.get("confidence", 0),
                "thumbnailUrl": f"/api/photos/{file_id}/thumbnail?session_id={session_id}",
                "groupName": _group_index.get(file_id),
            })
    results.sort(key=lambda x: x["confidence"], reverse=True)
    return {"results": results[:50]}


@router.post("/face")
async def search_face(file: UploadFile = File(...), session_id: str = "default"):
    rebuild_index(session_id)
    contents = await file.read()
    img_np = np.frombuffer(contents, dtype=np.uint8)
    img = cv2.imdecode(img_np, cv2.IMREAD_COLOR)
    if img is None:
        return {"results": [], "error": "Cannot decode image"}

    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    analyzer = _get_analyzer()
    faces = analyzer.get(img_rgb)

    if not faces:
        return {"results": [], "error": "No face detected in sample"}

    query_emb = np.array(faces[0].embedding.tolist())

    scored = []
    for file_id, emb in _face_index.items():
        if not emb:
            continue
        emb_np = np.array(emb)
        sim = float(np.dot(query_emb, emb_np) / (np.linalg.norm(query_emb) * np.linalg.norm(emb_np) + 1e-8))
        if sim > 0.4:
            scored.append({
                "fileId": file_id,
                "similarity": round(sim, 3),
                "thumbnailUrl": f"/api/photos/{file_id}/thumbnail?session_id={session_id}",
                "groupName": _group_index.get(file_id),
            })

    scored.sort(key=lambda x: x["similarity"], reverse=True)
    return {"results": scored[:50]}
