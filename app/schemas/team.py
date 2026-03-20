from datetime import datetime

from pydantic import BaseModel, Field


class TeamBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    short_name: str = Field(..., min_length=2, max_length=10)
    city: str = Field(..., min_length=1, max_length=100)
    country: str = Field(default="England", max_length=100)
    founded_year: int = Field(..., ge=1800, le=2100)
    stadium: str = Field(..., min_length=1, max_length=100)
    logo_url: str | None = None


class TeamCreate(TeamBase):
    pass


class TeamUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=100)
    short_name: str | None = Field(None, min_length=2, max_length=10)
    city: str | None = Field(None, min_length=1, max_length=100)
    country: str | None = Field(None, max_length=100)
    founded_year: int | None = Field(None, ge=1800, le=2100)
    stadium: str | None = Field(None, min_length=1, max_length=100)
    logo_url: str | None = None


class TeamResponse(TeamBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
