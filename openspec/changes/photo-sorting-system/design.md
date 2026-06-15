## Context

Aplikasi 3-tier untuk sorting foto peserta lari: Nuxt 3 (frontend) → FastAPI (backend) → MinIO (storage). Processing berat (face detection, OCR, thumbnail) di backend Python. Frontend hanya untuk UI, sorting manual, dan preview.

## Goals / Non-Goals

**Goals:**
- Upload ribuan foto (20-50MB each) ke MinIO via backend presigned URL
- Face detection server-side dengan insightface (GPU/CPU)
- OCR nomor peserta server-side dengan easyocr
- Clothing color extraction server-side dengan Pillow
- Sorting & grouping UI di frontend (merge, split, nama group)
- Export ZIP dari backend atau streaming ke filesystem user
- Semua data persist di MinIO — tidak hilang walau refresh

**Non-Goals:**
- Tidak ada autentikasi/login multi-user
- Tidak ada real-time processing saat pemotretan
- Bukan replacement for Lightroom/culling

## Architecture

```
Nuxt 3 SPA (:3000) ──HTTP── FastAPI (:8000) ── MinIO (:9000)
     │                      │
     │  upload photo ──────→│──presigned URL──→ browser uploads langsung ke MinIO
     │  upload thumbnail ──→│──simpan ke MinIO juga
     │  trigger process ───→│──face / ocr / color──→ simpan hasil ke MinIO (JSON)
     │  poll status ───────→│──return progress
     │  download ZIP ──────→│──generate ZIP stream──→ download
```

### Frontend (Nuxt 3 SPA)
- Mode `spa` (static client-side) — tidak ada server Nuxt
- Pinia untuk state management
- Komunikasi dengan backend via REST API
- Gallery dengan virtual scrolling
- Sorting UI (face groups, merge/split, naming)

### Backend (FastAPI)
- REST API endpoints untuk upload/download/process/export
- MinIO client (minio-py) untuk storage operations
- Processing pipeline (face, OCR, clothing, thumbnail)
- Background tasks untuk batch processing
- WebSocket endpoint untuk progress real-time

### Storage (MinIO) — Flat Structure
MinIO menyimpan file **flat** (tidak ada folder grouping di sini). Grouping adalah metadata — folder beneran baru dibuat saat export.

```
photos/{sessionId}/
├── original/{fileId}.jpg        ← file asli (flat by ID)
├── thumbnails/{fileId}.jpg      ← preview 400px
└── results/{fileId}.json        ← { face, ocr, color } hasil processing
```

- **Tidak ada folder per person/bib number** di MinIO — grouping adalah metadata di JSON results
- Akses via presigned URL (upload/download)

### Data Model — Metadata
**Photo record** (disimpan di backend memory/dict atau file JSON):
```json
{
  "fileId": "abc123",
  "filename": "DSC_1234.jpg",
  "sessionId": "lari-2026-06-14",
  "originalKey": "photos/lari-2026-06-14/original/abc123.jpg",
  "thumbnailKey": "photos/lari-2026-06-14/thumbnails/abc123.jpg",
  "processing": {
    "face": { "status": "done", "embedding": [...], "bbox": [...] },
    "ocr": { "status": "done", "text": "1234", "confidence": 0.87 },
    "color": { "status": "done", "colors": [{"hex": "#FF0000", "pct": 45}] }
  },
  "group": "group_budi",      ← assigned by frontend (optional)
  "bibNumber": "1234"         ← from OCR, editable by user
}
```

**Group record** (dibuat dan dikelola frontend):
```json
{
  "groupId": "group_budi",
  "name": "Budi",
  "type": "face" | "bib" | "unknown",
  "photoIds": ["abc123", "def456", ...]
}
```

## API Endpoints

### Upload
- `POST /api/upload/presigned` → `{ uploadUrl, fileId }`
- `POST /api/upload/confirm` → konfirmasi upload selesai → trigger thumbnail + processing queue

### Photos
- `GET /api/photos?session_id=` → list semua foto + metadata
- `GET /api/photos/{id}/download` → redirect ke presigned download URL
- `DELETE /api/photos/{id}` → hapus dari MinIO

### Processing
- `POST /api/process/{id}/face` → trigger face detection untuk satu foto
- `POST /api/process/{id}/ocr` → trigger OCR untuk satu foto
- `POST /api/process/{id}/color` → trigger color extraction
- `POST /api/process/batch` → trigger all processing untuk semua foto
- `GET /api/process/status/{id}` → cek status processing per foto
- `WS /ws/progress` → real-time progress untuk batch processing

### Search
- `GET /api/search/bib?q=1234` → cari foto by nomor peserta (prefix match)
- `POST /api/search/face` → upload foto sample → extract face embedding → cosine similarity ke semua embedding → return ranking hasil

### Export — Folder Structure Dibuat Saat Export
Grouping yang sudah dilakukan user (face grouping, naming, merging) disimpan sebagai metadata — folder fisik baru dibuat saat export.

**Flow:**
1. User sorting & grouping di frontend → group metadata tersimpan di Pinia (bisa di-save ke backend/MinIO)
2. Saat export, frontend kirim struktur ke backend:
   ```
   { "groups": {
       "Budi":     ["fileId1", "fileId2"],
       "Ani":      ["fileId3"],
       "unknown":  ["fileId4"]
     }
   }
   ```
3. Backend generate ZIP dengan folder structure:
   ```
   export.zip
   ├── Budi/photo1.jpg
   ├── Budi/photo2.jpg
   ├── Ani/photo3.jpg
   └── unknown/photo4.jpg
   ```
4. Atau via File System Access API — frontend download per-file dari MinIO dan tulis ke folder user

**Keuntungan:** User bisa merge/split/rename group seenaknya tanpa perlu mindahin file di storage.

## Processing Pipeline (Backend)

### Face Detection
- **Library**: insightface (insightface.app.FaceAnalysis)
- **Model**: buffalo_l (default) — detect + recognition
- **Output**: bounding box + 512-dim embedding per face
- **Threshold**: cosine similarity > 0.5 untuk same person
- **Storage**: Hasil disimpan ke MinIO sebagai JSON (`results/{id}_face.json`)

### OCR Bib Number
- **Library**: easyocr
- **Preprocessing**: Crop region dada (from face bbox: y_bawah + offset) → resize → grayscale
- **Output**: detected text + confidence per bounding box
- **Post-processing**: Filter hanya digit (nomor lari biasanya numerik)
- **Fallback**: confidence < 0.3 → return "low_confidence" flag

### Clothing Color
- **Library**: Pillow + scikit-learn (KMeans)
- **Method**: Crop body region (below face, 2x face height) → extract dominant colors via k-means (k=3)
- **Output**: top 3 hex colors + percentages

### Thumbnail
- **Library**: Pillow
- **Method**: Resize to 400px max (maintain aspect ratio), JPEG quality 85
- **Storage**: MinIO bucket `thumbnails/{id}.jpg`

## Frontend Components

### Pages
- `/upload` — upload zone + queue progress
- `/sort` — gallery + face group panel + sorting tools
- `/export` — export preview + download

### Key Components
- `UploadZone.vue` — file picker, folder DnD (webkitGetAsEntry)
- `GalleryGrid.vue` — virtual-scrolling thumbnail grid
- `PreviewModal.vue` — full-size preview
- `FaceGroupPanel.vue` — sidebar dengan groups + merge/split UI
- `ColorFilter.vue` — clothing color filter
- `ExportPreview.vue` — tree view struktur export

## Docker Compose

```yaml
services:
  frontend:
    build: ./frontend
    ports: ["3000:3000"]
    environment:
      API_BASE_URL: http://backend:8000

  backend:
    build: ./backend
    ports: ["8000:8000"]
    environment:
      MINIO_ENDPOINT: minio:9000
      MINIO_ACCESS_KEY: ${MINIO_ACCESS_KEY}
      MINIO_SECRET_KEY: ${MINIO_SECRET_KEY}
      MINIO_BUCKET: photos
    depends_on: [minio]
    volumes: ["models_cache:/root/.insightface"]

  minio:
    image: minio/minio
    command: server /data --console-address ":9001"
    ports: ["9000:9000", "9001:9001"]
    volumes: ["photos_data:/data"]
    environment:
      MINIO_ROOT_USER: ${MINIO_ACCESS_KEY}
      MINIO_ROOT_PASSWORD: ${MINIO_SECRET_KEY}

volumes:
  photos_data:
  models_cache:
```

## Search

### By Nomor Peserta (teks)
- **Endpoint**: `GET /api/search/bib?q=`
- **Method**: Filter dari stored OCR results — prefix/case-insensitive match
- **Response**: `{ results: [{ fileId, bibNumber, confidence, thumbnailUrl, groupName }] }` — groupName adalah nama group yang sudah di-assign user (jika ada)
- **Frontend**: Search bar di header/sidebar, autocomplete saat mengetik

### By Foto Sample (face similarity)
- **Flow**: User upload 1 foto sample → backend extract face embedding → cosine similarity ke semua embeddings di session → return top-N matches
- **Backend**: `POST /api/search/face` → multipart upload foto → detect face → compare embeddings → return ranked hasil
- **Threshold**: Hanya tampilkan hasil dengan similarity > 0.4
- **Response**: `{ results: [{ fileId, similarity, thumbnailUrl, groupName }] }`
- **Frontend**: Upload widget kecil (drag-drop single file) → tampilkan hasil sebagai grid thumbnail dengan similarity badge + info group

## Risks / Trade-offs

| Risk | Mitigasi |
|------|----------|
| Face detection lambat tanpa GPU | Gunakan CPU dengan model lightweight (buffalo_s); batch processing async; WebSocket progress |
| easyocr lambat di CPU | Cache hasil; process setelah face detection selesai (crop region lebih kecil); pakai model English-only lebih ringan |
| Upload 5000+ foto (≈150GB) ke MinIO | Concurrent upload via presigned URL (5-10 paralel); progress per file; sesi batch |
| Backend processing overwhelmed | Queue system (background tasks); limit concurrent processing per session |
| insightface + easyocr model size besar (≈500MB total) | Download sekali, simpan di volume Docker `models_cache`; lazy load saat startup |
| Memory backend untuk 5000 foto | Process streaming dari MinIO, jangan load full image; cleanup after process |
| Browser download ZIP besar (10GB+) | Stream ZIP dari backend (tidak perlu build full file di memory); atau export via File System Access API langsung |
