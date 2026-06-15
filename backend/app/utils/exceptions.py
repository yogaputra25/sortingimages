from fastapi import HTTPException, status


class PhotoNotFoundError(HTTPException):
    def __init__(self, photo_id: str):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Photo not found: {photo_id}"
        )


class FaceNotFoundError(HTTPException):
    def __init__(self, photo_id: str):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No faces found for photo: {photo_id}"
        )


class UploadError(HTTPException):
    def __init__(self, detail: str = "Upload failed"):
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=detail
        )


class SearchError(HTTPException):
    def __init__(self, detail: str = "Search failed"):
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=detail
        )


class IndexError(HTTPException):
    def __init__(self, detail: str = "Index operation failed"):
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=detail
        )
