## ADDED Requirements

### Requirement: Backend extracts dominant clothing color from each photo
The backend SHALL analyze the body region (below face bounding box) using Pillow + KMeans to extract dominant colors.

#### Scenario: Extract clothing color
- **WHEN** a photo has a detected face
- **THEN** backend crops body region, runs KMeans (k=3), returns top 3 hex colors with percentages

#### Scenario: No face detected fallback
- **WHEN** a photo has no detected face
- **THEN** backend returns empty color data (user can manually select region later)

### Requirement: Frontend filters/sorts by clothing color
The frontend SHALL allow users to filter gallery by clothing color or sort by color similarity.

#### Scenario: Filter by color
- **WHEN** user selects "Red" as filter
- **THEN** frontend shows only photos with dominant red clothing

#### Scenario: Combine with face group
- **WHEN** user is viewing face group "Budi" and applies "Blue" filter
- **THEN** frontend shows only photos of Budi wearing blue
