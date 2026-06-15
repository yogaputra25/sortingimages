import os
from minio import Minio
from minio.error import S3Error

client: Minio | None = None


def get_minio() -> Minio:
    global client
    if client is None:
        endpoint = os.getenv("MINIO_ENDPOINT", "localhost:9000")
        access_key = os.getenv("MINIO_ACCESS_KEY", "minioadmin")
        secret_key = os.getenv("MINIO_SECRET_KEY", "minioadmin")
        secure = os.getenv("MINIO_SECURE", "false").lower() == "true"

        client = Minio(
            endpoint=endpoint,
            access_key=access_key,
            secret_key=secret_key,
            secure=secure,
        )

        bucket = os.getenv("MINIO_BUCKET", "photos")
        if not client.bucket_exists(bucket):
            client.make_bucket(bucket)

    return client


def reset_client():
    global client
    client = None
