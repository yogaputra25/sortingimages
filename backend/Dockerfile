FROM python:3.12-slim
WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends curl \
        libgl1 \
        libglib2.0-0t64 \
        libgomp1 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN pip install --no-cache-dir --timeout 120 \
    fastapi>=0.100.0 \
    uvicorn[standard]>=0.20.0 \
    minio>=7.0.0 \
    Pillow>=10.0.0 \
    scikit-learn>=1.3.0 \
    numpy>=1.24.0 \
    python-multipart>=0.0.5 \
    aiofiles>=23.0.0 \
    faiss-cpu>=1.7.0 \
    sqlalchemy>=2.0.0 \
    aiosqlite>=0.19.0

RUN pip install --no-cache-dir --timeout 300 insightface easyocr

COPY . .
COPY wait-for-minio.sh /wait-for-minio.sh
RUN chmod +x /wait-for-minio.sh

EXPOSE 8000
CMD ["/wait-for-minio.sh"]
