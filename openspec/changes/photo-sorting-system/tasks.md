## 1. Project Setup

- [x] 1.1 Create project structure: `frontend/` (Nuxt), `backend/` (FastAPI), `docker-compose.yml`
- [x] 1.2 Set up FastAPI project: main.py, routers/, models/, services/, worker/
- [x] 1.3 Set up Nuxt 3 SPA (ssr: false) + Pinia + dependencies
- [x] 1.4 Create Dockerfile untuk frontend (nginx statis) dan backend (Python)
- [x] 1.5 Create docker-compose.yml dengan 3 service: frontend, backend, minio
- [x] 1.6 Setup environment variables (.env) untuk MinIO config
- [x] 1.7 Install Python deps: fastapi, uvicorn, minio-py, insightface, easyocr, Pillow, scikit-learn
- [x] 1.8 Install JS deps: pinia, vue-virtual-scroller, axios

## 2. Backend — MinIO & Upload API

- [x] 2.1 Implement MinIO client service (minio-py) — initialize, bucket check
- [x] 2.2 Implement `POST /api/upload/presigned` — return presigned upload URL + fileId
- [x] 2.3 Implement `POST /api/upload/confirm` — confirm upload done, trigger thumbnail gen
- [x] 2.4 Implement `GET /api/photos` — list all photos for a session
- [x] 2.5 Implement `DELETE /api/photos/{id}` — delete from MinIO (original + thumbnail + results)
- [x] 2.6 Implement `GET /api/photos/{id}/download` — return presigned download URL

## 3. Backend — Processing Pipeline

- [x] 3.1 Implement thumbnail generator (Pillow resize to 400px, upload to MinIO)
- [x] 3.2 Implement face detection service (insightface — detect + extract embedding)
- [x] 3.3 Implement OCR service (easyocr — crop chest region, read number)
- [x] 3.4 Implement clothing color service (Pillow + KMeans — dominant colors)
- [x] 3.5 Implement `POST /api/process/batch` — trigger all processing for all unprocessed photos
- [x] 3.6 Implement `GET /api/process/status/{id}` — check processing status
- [x] 3.7 Implement WebSocket `/ws/progress` — real-time progress for batch processing
- [x] 3.8 Store processing results as JSON in MinIO (`results/{fileId}_face.json`, etc.)

## 4. Backend — Search

- [x] 4.1 Implement `GET /api/search/bib?q=` — filter OCR results by bib number prefix
- [x] 4.2 Implement `POST /api/search/face` — upload sample → extract embedding → cosine similarity → ranking
- [x] 4.3 Add face embedding index in memory for fast similarity search (load all session embeddings at once)

## 5. Backend — Export

- [x] 5.1 Implement `POST /api/export/zip` — accept group config, stream ZIP from MinIO files
- [x] 5.2 Add streaming ZIP generator (io.BytesIO streaming, no full file in memory)

## 6. Frontend — Upload & Gallery

- [x] 6.1 Build UploadZone component (file picker + folder DnD via webkitGetAsEntry)
- [x] 6.2 Build upload service: get presigned URL → upload to MinIO → confirm
- [x] 6.3 Add concurrent upload queue (5-10 parallel) with progress
- [x] 6.4 Build GalleryGrid component with virtual scrolling
- [x] 6.5 Build PreviewModal (load full-res from MinIO via backend URL)
- [x] 6.6 Build /upload page with upload zone + gallery
- [x] 6.7 Build polling service untuk cek status processing dari backend

## 7. Frontend — Search

- [x] 7.1 Build search bar component (input with autocomplete dropdown)
- [x] 7.2 Implement bib number search: call `GET /api/search/bib`, display results
- [x] 7.3 Build sample photo upload widget (drag-drop single file)
- [x] 7.4 Implement face similarity search: upload sample → call `POST /api/search/face` → display results grid with similarity badges
- [x] 7.5 Integrate search into navigation (search bar di header, available di semua halaman)

## 8. Frontend — Sorting & Grouping

- [x] 8.1 Build FaceGroupPanel component (sidebar list of groups)
- [x] 8.2 Implement face grouping logic (cosine similarity clustering dari embeddings)
- [x] 8.3 Implement merge/split groups UI
- [x] 8.4 Implement group naming UI
- [x] 8.5 Build color filter UI (swatch selector for clothing colors)
- [x] 8.6 Build bib number display and manual edit UI
- [x] 8.7 Build batch assign bib number UI
- [x] 8.8 Build /sort page with gallery + group panel + filters

## 9. Frontend — Export

- [x] 9.1 Build ExportPreview component (tree view with file counts)
- [x] 9.2 Implement folder rename in preview
- [x] 9.3 Implement ZIP download from backend (`/api/export/zip`)
- [x] 9.4 Implement File System Access API export (download one by one from MinIO)
- [x] 9.5 Build /export page with preview + export buttons

## 10. Frontend — Watermark

- [x] 10.1 Build watermark utility (Canvas overlay on thumbnail with configurable text/position)
- [x] 10.2 Integrate watermark into gallery thumbnails and preview modal
- [x] 10.3 Build watermark settings UI (text, position, toggle)
- [x] 10.4 Ensure export uses originals from MinIO, never watermarked

## 11. Navigation & Polish

- [x] 11.1 Set up Nuxt routing (/upload, /sort, /export)
- [x] 11.2 Build navigation bar (Upload → Sort → Export stepper)
- [x] 11.3 Build search bar in navigation header (available across all pages)
- [x] 11.4 Wire frontend stores for seamless data flow across pages
- [x] 11.5 Add empty states for each page
- [x] 11.6 Handle browser compatibility: File System Access API warning
- [x] 11.7 Handle MinIO/backend connection error gracefully
- [x] 11.8 Test with sample photos: detect faces, OCR, color, search by bib, search by face, export
