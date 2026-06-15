## ADDED Requirements

### Requirement: User can upload multiple photos via frontend
The system SHALL allow users to upload multiple image files via file picker or drag-and-drop. Files SHALL be uploaded to MinIO via backend presigned URL.

#### Scenario: Upload via file picker
- **WHEN** user clicks "Upload" button and selects 10 photo files
- **THEN** frontend requests presigned URL from backend, uploads each file directly to MinIO, and shows progress

#### Scenario: Upload via drag-and-drop folder
- **WHEN** user drags a folder of 50 photos onto the upload zone
- **THEN** frontend recursively reads all supported files (including subfolders), uploads each to MinIO via presigned URL

#### Scenario: Upload via folder picker
- **WHEN** user clicks "Upload Folder" button and selects a folder
- **THEN** frontend recursively reads all supported image files and uploads to MinIO

#### Scenario: Large file upload (50MB+)
- **WHEN** user uploads a 50MB photo file
- **THEN** frontend streams the file directly to MinIO via presigned URL, backend generates thumbnail asynchronously

#### Scenario: Concurrent upload progress
- **WHEN** user uploads 200 photos
- **THEN** frontend uploads 5-10 files concurrently, shows per-file and overall progress bar

#### Scenario: Reject unsupported format
- **WHEN** user uploads a file with .gif extension
- **THEN** frontend shows error and skips the file

### Requirement: Backend generates thumbnails on upload
The backend SHALL generate a 400px-max thumbnail for each uploaded photo via Pillow and store it in MinIO.

#### Scenario: Generate thumbnail after upload
- **WHEN** upload is confirmed to MinIO
- **THEN** backend downloads original from MinIO → resize with Pillow (max 400px) → upload thumbnail back to MinIO

#### Scenario: Thumbnail generation progress
- **WHEN** 200 photos are uploaded
- **THEN** backend processes thumbnails in background queue, frontend polls for status

### Requirement: User can browse and preview photos
The frontend SHALL display photos in a virtual-scrolling grid gallery with thumbnails loaded from MinIO.

#### Scenario: Gallery displays thumbnails
- **WHEN** user has uploaded 100 photos
- **THEN** frontend loads thumbnails from MinIO via presigned URLs and displays in virtual-scrolling grid

#### Scenario: Virtual scrolling for large gallery
- **WHEN** user has uploaded 5000 photos
- **THEN** gallery uses virtual scrolling — only renders visible thumbnails, memory stays under 200MB

#### Scenario: View full-size preview
- **WHEN** user clicks on a thumbnail
- **THEN** frontend requests presigned download URL from backend and displays full-size preview

#### Scenario: Photos persist after page refresh
- **WHEN** user refreshes the browser page
- **THEN** frontend fetches photo list from backend API, thumbnails are still in MinIO

### Requirement: User can delete photos
The system SHALL allow users to remove photos from MinIO and IndexedDB.

#### Scenario: Delete single photo
- **WHEN** user clicks delete on a photo
- **THEN** frontend calls backend API → backend deletes from MinIO (original + thumbnail + results)
