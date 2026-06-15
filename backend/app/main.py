from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import upload, photos, process, search, export, ws

app = FastAPI(title="Photo Sorting API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload.router, prefix="/api/upload", tags=["upload"])
app.include_router(photos.router, prefix="/api/photos", tags=["photos"])
app.include_router(process.router, prefix="/api/process", tags=["process"])
app.include_router(search.router, prefix="/api/search", tags=["search"])
app.include_router(export.router, prefix="/api/export", tags=["export"])
app.include_router(ws.router, prefix="/ws", tags=["ws"])


@app.get("/api/health")
async def health():
    return {"status": "ok"}
