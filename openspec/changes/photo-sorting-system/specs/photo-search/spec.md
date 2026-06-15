## ADDED Requirements

### Requirement: User can search photos by bib number (text)
The system SHALL provide a text search endpoint that matches bib numbers from OCR results using prefix/case-insensitive matching.

#### Scenario: Search by bib number
- **WHEN** user types "123" in search bar
- **THEN** system returns all photos with bib numbers starting with "123" (e.g., "1234", "12345")

#### Scenario: Search with full bib number
- **WHEN** user types "1234" and presses enter
- **THEN** system returns all photos with bib number "1234"

#### Scenario: No results found
- **WHEN** user types "99999" and no match exists
- **THEN** system shows "No results found" message

#### Scenario: Autocomplete suggestions
- **WHEN** user types "12" in search bar
- **THEN** system shows dropdown with matching bib numbers and photo count (e.g., "1234 (3 photos)", "1250 (2 photos)")

### Requirement: User can search photos by uploading a sample face photo
The system SHALL accept a sample photo upload, extract its face embedding, and return photos with similar faces ranked by similarity score.

#### Scenario: Search by sample face
- **WHEN** user uploads a photo of Person A's face
- **THEN** system returns up to 50 photos ranked by face similarity with similarity score (0-1)

#### Scenario: Sample photo has no detectable face
- **WHEN** user uploads a photo with no human face
- **THEN** system shows error "No face detected in sample photo"

#### Scenario: Multiple faces in sample
- **WHEN** user uploads a photo containing 3 faces
- **THEN** system uses the largest face as the search target, or lets user select which face

#### Scenario: Search results display
- **WHEN** search results are returned
- **THEN** frontend displays a grid of matching photos with similarity badge on each thumbnail

### Requirement: Search is scoped to current session
The system SHALL search only within the current session's photos.

#### Scenario: Session-scoped search
- **WHEN** user is in session "lari-2026" and searches for "1234"
- **THEN** system only returns results from "lari-2026" photos
