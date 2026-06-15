from minio import Minio
from app.config import settings

client: Minio | None = None


def get_minio() -> Minio:
    global client
    if client is None:
        client = Minio(
            endpoint=settings.MINIO_ENDPOINT,
            access_key=settings.MINIO_ACCESS_KEY,
            secret_key=settings.MINIO_SECRET_KEY,
            secure=settings.MINIO_SECURE,
        )

        if not client.bucket_exists(settings.MINIO_BUCKET):
            client.make_bucket(settings.MINIO_BUCKET)

    return client


def reset_client():
    global client
    client = None
