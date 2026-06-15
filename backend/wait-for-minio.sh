#!/bin/sh
set -e

MINIO_ENDPOINT="${MINIO_ENDPOINT:-minio:9000}"
echo "Waiting for MinIO at $MINIO_ENDPOINT..."

# Extract host and port from endpoint
HOST=$(echo "$MINIO_ENDPOINT" | cut -d: -f1)
PORT=$(echo "$MINIO_ENDPOINT" | cut -d: -f2)

# Wait up to 60 seconds for MinIO
for i in $(seq 1 60); do
  if curl -s -o /dev/null "http://$HOST:$PORT/minio/health/live"; then
    echo "MinIO is ready"
    exec uvicorn app.main:app --host 0.0.0.0 --port 8000
  fi
  echo "Waiting for MinIO... ($i/60)"
  sleep 1
done

echo "ERROR: MinIO did not start within 60 seconds"
exit 1
