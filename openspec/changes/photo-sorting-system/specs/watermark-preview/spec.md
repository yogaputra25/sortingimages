## ADDED Requirements

### Requirement: System applies watermark to all photos in gallery and preview
The system SHALL overlay a configurable watermark on every photo when displayed in the gallery, preview modal, or any UI view. The original image Blob SHALL remain unmodified.

#### Scenario: Watermark on gallery thumbnails
- **WHEN** user uploads a photo and views it in the gallery grid
- **THEN** the thumbnail shows the watermark overlay (text "PREVIEW" at 50% opacity)

#### Scenario: Watermark on full-size preview
- **WHEN** user clicks a thumbnail to open the preview modal
- **THEN** the full-size preview also displays the watermark overlay

#### Scenario: Original file preserved
- **WHEN** system generates a watermarked display image
- **THEN** the original file in MinIO is preserved with no modifications

### Requirement: User can configure watermark text and position
The system SHALL provide a settings UI to customize watermark appearance.

#### Scenario: Change watermark text
- **WHEN** user changes watermark text to "© John Doe Photography 2026" and saves
- **THEN** all displayed photos update to show the new watermark text

#### Scenario: Change watermark position
- **WHEN** user selects watermark position "bottom-right"
- **THEN** watermark is rendered at the bottom-right corner of all preview images

#### Scenario: Disable watermark
- **WHEN** user toggles watermark off in settings
- **THEN** photos are displayed without watermark

### Requirement: Watermark is cached for performance
The system SHALL generate watermarked versions once and cache them as Blob URLs to avoid re-rendering on every view.

#### Scenario: Cached watermark
- **WHEN** a watermarked version has been generated for a photo
- **THEN** subsequent views use the cached watermarked Blob URL without re-rendering

#### Scenario: Invalidate cache on watermark change
- **WHEN** user changes watermark text or position
- **THEN** system regenerates all watermarked versions with the new settings

### Requirement: Exported photos have no watermark
The system SHALL use original (non-watermarked) Blobs for export, regardless of watermark settings.

#### Scenario: Export clean photos
- **WHEN** user triggers export via File System Access API or ZIP download
- **THEN** exported files are the original unmodified photos without any watermark
