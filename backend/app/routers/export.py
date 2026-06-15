import io
import os
import zipfile
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from app.models.schemas import ExportRequest
from app.services.minio_service import get_minio

router = APIRouter()
BUCKET = os.getenv("MINIO_BUCKET", "photos")


@router.post("/zip")
async def export_zip(req: ExportRequest, session_id: str = "default"):
    client = get_minio()

    def zip_stream():
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
            for group_name, file_ids in req.groups.items():
                for file_id in file_ids:
                    prefix = f"{session_id}/original/"
                    objects = client.list_objects(BUCKET, prefix=prefix, recursive=True)
                    found_key = None
                    for obj in objects:
                        if file_id in obj.object_name:
                            found_key = obj.object_name
                            break
                    if not found_key:
                        continue

                    response = client.get_object(BUCKET, found_key)
                    data = response.read()
                    response.close()
                    response.release_conn()

                    filename = found_key.split("/")[-1].split("_", 1)[-1] if "_" in found_key.split("/")[-1] else found_key.split("/")[-1]
                    arcname = f"{group_name}/{filename}"
                    zf.writestr(arcname, data)

        buf.seek(0)
        yield buf.read()

    return StreamingResponse(
        zip_stream(),
        media_type="application/zip",
        headers={"Content-Disposition": f"attachment; filename=photos_{session_id}.zip"},
    )
