## ADDED Requirements

### Requirement: Backend detects bib numbers using OCR
The backend SHALL use easyocr to read bib numbers from participant photos. OCR SHALL run after face detection (uses face bounding box to crop chest region).

#### Scenario: Successful OCR
- **WHEN** a photo clearly shows bib number "1234" on the runner's chest
- **THEN** backend returns "1234" with confidence score

#### Scenario: No bib number detected
- **WHEN** a photo has no visible bib in the chest region
- **THEN** backend marks field as "not_detected"

#### Scenario: Low confidence detection
- **WHEN** OCR confidence is below 0.3
- **THEN** backend still returns result but with "low_confidence" flag

### Requirement: Frontend groups by bib number
The frontend SHALL group photos with the same detected bib number.

#### Scenario: Group by bib number
- **WHEN** 3 photos have "1234" and 2 have "5678"
- **THEN** frontend creates 2 groups: "Bib-1234" and "Bib-5678"

### Requirement: User can manually input or correct bib numbers
The frontend SHALL allow manual override for any photo.

#### Scenario: Manual override
- **WHEN** user sees wrong OCR "1234" and types "1235"
- **THEN** frontend updates bib number and moves photo to correct group

#### Scenario: Batch assign
- **WHEN** user selects 5 photos and types "9999"
- **THEN** frontend assigns "9999" to all selected photos
