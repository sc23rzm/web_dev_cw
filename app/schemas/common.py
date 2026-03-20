from pydantic import BaseModel


class PaginatedResponse(BaseModel):
    """Generic paginated response wrapper."""
    total: int
    page: int
    per_page: int
    items: list
