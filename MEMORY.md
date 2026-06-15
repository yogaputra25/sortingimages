# Session notes

## 2026-06-14 — Photo display & batch fixes

- Images broken initially: FaceGroupPanel thumbnails missing `filename` param → fixed backend `_find_original_key()` fallback that searches MinIO by `file_id` when filename not provided.
- `window.__nuxt` vs `window.__NUXT__`: Nuxt 3 serializes runtime config under `window.__NUXT__.config.public`, not `window.__nuxt.$config`. Used by `getApiBase()` in `useApi.ts`.
- Batch process polling looped forever: frontend checked `status !== "completed"` but backend sets `"done"`. Fixed to check `"done"`.
- No "Process All" button existed on sort page — added button + auto-trigger when groups empty.
- Backend code is baked into Docker image (no volume mount) — must `docker-compose build backend && docker-compose up -d backend` after any change.
- Frontend also baked — must `docker-compose build frontend && docker-compose up -d frontend`.
- AGENTS.md created from scratch to document project structure, commands, and gotchas.
