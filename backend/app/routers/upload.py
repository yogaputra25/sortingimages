from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from app.services.storage import generate_file_id, upload_original

router = APIRouter()


@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    session_id: str = Form("default"),
):
    try:
        file_id = generate_file_id()
        data = await file.read()
        upload_original(session_id, file_id, file.filename or "photo.jpg", data)
        return {"fileId": file_id, "filename": file.filename, "size": len(data)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@router.post("/presigned", include_in_schema=False)
async def presigned_upload(session_id: str = "default", filename: str = "photo.jpg"):
    raise HTTPException(status_code=400, detail="Direct upload is no longer supported. Use POST /api/upload/upload instead.")
