import os


class Settings:
    APP_NAME: str = "Face Search API"
    VERSION: str = "2.0.0"
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"

    MINIO_ENDPOINT: str = os.getenv("MINIO_ENDPOINT", "localhost:9000")
    MINIO_ACCESS_KEY: str = os.getenv("MINIO_ACCESS_KEY", "minioadmin")
    MINIO_SECRET_KEY: str = os.getenv("MINIO_SECRET_KEY", "minioadmin")
    MINIO_SECURE: bool = os.getenv("MINIO_SECURE", "false").lower() == "true"
    MINIO_BUCKET: str = os.getenv("MINIO_BUCKET", "photos")

    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./photos.db")

    FAISS_INDEX_PATH: str = os.getenv("FAISS_INDEX_PATH", "./faiss_index.bin")
    FAISS_INDEX_TYPE: str = os.getenv("FAISS_INDEX_TYPE", "FlatIP")
    FAISS_DIMENSION: int = 512

    FACE_CONFIDENCE_THRESHOLD: float = float(os.getenv("FACE_CONFIDENCE_THRESHOLD", "0.5"))
    SIMILARITY_THRESHOLD: float = float(os.getenv("SIMILARITY_THRESHOLD", "0.4"))
    TOP_K_DEFAULT: int = int(os.getenv("TOP_K_DEFAULT", "50"))
    TOP_K_MAX: int = int(os.getenv("TOP_K_MAX", "200"))

    THUMB_MAX_SIZE: int = 400
    THUMB_QUALITY: int = 85

    CORS_ORIGINS: list[str] = ["http://localhost:3000"]


settings = Settings()
