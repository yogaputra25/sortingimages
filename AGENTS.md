# sortingimages

Photo sorting app: upload → face detection → group by similarity → export zip.

## Stack

- **Backend**: Python 3.12, FastAPI, MinIO (S3), insightface, easyocr
- **Frontend**: Nuxt 3 SPA (`ssr: false`, `nuxt generate` → static files, served by nginx)
- **Infra**: Docker Compose (frontend:3000, backend:8000, minio:9000/9001)
- **MinIO creds**: `minioadmin`/`minioadmin` (in `.env`)

## Directory layout

```
backend/app/
  main.py              — FastAPI app, CORS (localhost:3000 only), router mounts
  routers/
    upload.py          — POST /api/upload/upload (direct upload, not presigned)
    photos.py          — GET list, groups, /{id}/thumbnail, /{id}/download, DELETE
    process.py         — POST /api/process/batch, GET /api/process/status/{id}
    search.py          — GET /api/search/bib, POST /api/search/face
    export.py          — POST /api/export/zip
    ws.py              — WS /ws/progress (broadcast during batch processing)
  services/
    minio_service.py   — singleton MinIO client, auto-creates bucket
    storage.py         — CRUD helpers (key format, mime detection)
    face_detection.py  — insightface buffalo_l, CPU
    thumbnail.py       — generate + upload thumbnails
    ocr.py             — easyocr bib number reader
    color_extraction.py
frontend/
  composables/useApi.ts — all API calls, base URL from window.__NUXT__.config.public.apiBaseUrl
  pages/upload.vue     — session_{Date.now()} → localStorage('currentSessionId')
  pages/sort.vue       — auto-triggers batch processing, polls until all "done"
  pages/export.vue
  nuxt.config.ts       — ssr: false, runtimeConfig.public.apiBaseUrl
  nginx.conf           — SPA fallback to /index.html
```

## Storage key format

```
{session_id}/original/{file_id}_{filename}
{session_id}/thumbnails/{file_id}.jpg
{session_id}/results/{file_id}_face.json
{session_id}/results/{file_id}_ocr.json
{session_id}/results/{file_id}_color.json
```

- `file_id` = `uuid4().hex[:12]` (12 hex chars)
- `session_id` = client-generated `session_{Date.now()}`, stored in `localStorage.getItem('currentSessionId')`

## Dev commands

```bash
# Build & run all services
docker-compose up -d --build

# Rebuild a single service (code is baked into image, no volume mount for dev)
docker-compose build backend && docker-compose up -d backend
docker-compose build frontend && docker-compose up -d frontend

# Restart without rebuild
docker-compose restart backend

# View logs
docker-compose logs backend
docker-compose logs frontend

# Access MinIO web console: http://localhost:9001
```

## Workflow

- **Use OpenSpec for any change**: explore → propose → apply → archive (skills run via `/skill`).
- **Record session notes in `MEMORY.md`** at repo root — decisions, gotchas found, state when interrupted.

## Known quirks & gotchas

### Backend
- **Batch processing runs async** (`asyncio.create_task`). Status stored in-memory (`_process_status` dict), lost on restart.
- **Status values**: `pending` → `processing` → `done` | `error` (NOT `"completed"` — frontend must check `"done"`).
- **Thumbnail fallback**: if no thumbnail exists, serves original via `_find_original_key()`, which searches MinIO by file_id prefix when filename isn't provided.
- **No healthcheck on MinIO** after startup — if MinIO restarts, backend needs restart too.
- `image/jpeg` is the fallback MIME; actual detection checks PNG/JPEG/WEBP signatures.
- CORS hardcoded to `http://localhost:3000` only.

### Frontend
- **Must rebuild Docker image after any code change** (no volume mount for dev).
- API base URL: reads from `window.__NUXT__.config.public.apiBaseUrl` (NOT `__nuxt`).
- Session flow: upload generates `session_{Date.now()}`, saves to `localStorage('currentSessionId')`, sort page reads it back.
- Auto-starts batch processing on sort page if groups are empty.
- Only 1 service (frontend on 3000) — backend is accessed client-side via `localhost:8000`.

### MinIO
- Bucket auto-created on first backend startup.
- No SSL (`MINIO_SECURE=false`).
- Data persisted in Docker volume `photos_data`.

## Missing / not wired up

- Watermark components (`WatermarkSettings.vue`, `WatermarkOverlay.vue`) exist but are unused.
- No test scripts, lint, or typecheck commands in any manifest.
