class SportsAPIException(Exception):
    """Base exception for the Sports Stats API."""

    def __init__(self, detail: str, status_code: int = 400):
        self.detail = detail
        self.status_code = status_code
        super().__init__(detail)


class NotFoundException(SportsAPIException):
    def __init__(self, resource: str, resource_id: int):
        super().__init__(
            detail=f"{resource} with id {resource_id} not found",
            status_code=404,
        )


class DuplicateException(SportsAPIException):
    def __init__(self, detail: str = "Resource already exists"):
        super().__init__(detail=detail, status_code=409)


class ForbiddenException(SportsAPIException):
    def __init__(self, detail: str = "Access forbidden"):
        super().__init__(detail=detail, status_code=403)
