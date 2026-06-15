## ADDED Requirements

### Requirement: Backend detects faces in each photo
The backend SHALL run face detection using insightface on each uploaded photo. Processing SHALL run asynchronously in background tasks.

#### Scenario: Detect single face
- **WHEN** backend processes a photo with one person's face
- **THEN** backend returns bounding box coordinates and a 512-dimension face embedding

#### Scenario: Detect multiple faces
- **WHEN** a photo contains 3 faces
- **THEN** backend returns 3 face embeddings, one per detected face

#### Scenario: No face detected
- **WHEN** a photo has no human face
- **THEN** backend marks photo as "no_face" and skips face grouping

#### Scenario: Batch processing progress
- **WHEN** user triggers face detection on 200 photos
- **THEN** backend processes in background queue, frontend shows real-time progress via WebSocket

### Requirement: Frontend groups photos by face similarity
The frontend SHALL cluster photos into groups using cosine similarity between face embeddings returned by backend.

#### Scenario: Group same person across photos
- **WHEN** 5 photos contain Person A and 3 contain Person B
- **THEN** frontend creates 2 groups with correct photos assigned

#### Scenario: Unknown person group
- **WHEN** a face embedding does not match any existing group above threshold
- **THEN** frontend creates a new "Unknown" group

### Requirement: User can review and merge face groups
The frontend SHALL display face groups and allow manual merge/split.

#### Scenario: Merge two groups
- **WHEN** user selects Group "Unknown-1" and "Unknown-2" and clicks "Merge"
- **THEN** frontend combines both groups into one

#### Scenario: Split a group
- **WHEN** user selects 2 photos from a group of 5 and clicks "Split"
- **THEN** frontend moves those 2 photos into a new group

### Requirement: User can name a face group
The frontend SHALL allow users to name each group.

#### Scenario: Assign name
- **WHEN** user types "Budi" as group name
- **THEN** frontend renames the group and persists
