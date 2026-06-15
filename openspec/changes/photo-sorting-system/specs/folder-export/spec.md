## ADDED Requirements

### Requirement: User can export sorted photos by person/bib number
The system SHALL export photos organized by face group or bib number.

#### Scenario: Export by face group via ZIP
- **WHEN** user has groups "Budi" (10 photos) and clicks "Export ZIP"
- **THEN** frontend sends group config to backend → backend generates ZIP from MinIO → frontend downloads

#### Scenario: Export by face group via File System Access API
- **WHEN** user clicks "Export to Folder" with File System Access API
- **THEN** frontend downloads each file from MinIO via presigned URL and writes to user's folder

#### Scenario: Export unknown photos
- **WHEN** some photos are unassigned
- **THEN** they are placed in an "unknown/" folder in the export

### Requirement: User can preview export structure
The frontend SHALL show a tree view preview before exporting.

#### Scenario: Preview export
- **WHEN** user clicks "Preview Export"
- **THEN** frontend displays folder tree with file count per folder

### Requirement: Export preserves original quality
The system SHALL export original files from MinIO, not compressed versions.

#### Scenario: Original quality
- **WHEN** user exports a 24MB JPEG
- **THEN** exported file is also 24MB with identical data
