## Why

Seorang fotografer perlu menyortir ribuan foto peserta lari berdasarkan wajah, pakaian, dan nomor peserta. Sorting manual memakan waktu berhari-hari. Sistem ini akan mengotomatisasi sorting dan pengelompokan foto ke dalam folder, sehingga fotografer bisa mengirim hasil foto ke masing-masing peserta dengan cepat.

## What Changes

- Frontend Nuxt.js 3 (SPA) untuk upload, gallery, sorting UI
- Backend FastAPI (Python) untuk semua processing & storage orchestration
- MinIO untuk penyimpanan file original
- Deteksi wajah otomatis server-side (insightface) + grouping di frontend
- Deteksi pakaian server-side via color extraction (Pillow)
- OCR nomor peserta lari server-side (easyocr)
- Export ZIP dari backend atau streaming ke File System Access API
- Watermark pada preview gallery, file asli tanpa watermark saat export
- Search foto: by nomor peserta (teks) + by foto sample (face similarity)

## Capabilities

### New Capabilities
- `photo-management`: Upload, preview, dan manajemen foto
- `face-sorting`: Deteksi wajah (server) dan grouping (frontend)
- `clothing-sorting`: Deteksi warna pakaian (server)
- `bib-number-sorting`: OCR nomor peserta lari (server)
- `folder-export`: Export hasil sorting (ZIP server / FS Access API)
- `watermark-preview`: Watermark pada preview gallery
- `backend-processing`: FastAPI API untuk processing & storage
- `photo-search`: Search foto by nomor peserta dan by foto sample (face similarity)

## Impact

- **Nuxt.js 3 SPA** — frontend murni, tanpa server routes
- **FastAPI (Python)** — backend terpisah: MinIO integration, face detection (insightface), OCR (easyocr), thumbnail (Pillow), ZIP export
- **MinIO** (Docker) — penyimpanan file original
- **Docker Compose** — 3 service: frontend + backend + minio
- Library: insightface, easyocr, Pillow, minio-py (Python); Nuxt 3, Pinia (JS)
- Processing semua di server — total > Nuxt server routes approach
