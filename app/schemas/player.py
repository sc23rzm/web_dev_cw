from datetime import date, datetime
from enum import Enum

from pydantic import BaseModel, Field


class Position(str, Enum):
    GK = "GK"
    DEF = "DEF"
    MID = "MID"
    FWD = "FWD"


class PlayerBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    date_of_birth: date
    nationality: str = Field(..., min_length=1, max_length=100)
    position: Position
    shirt_number: int = Field(..., ge=1, le=99)
    team_id: int


class PlayerCreate(PlayerBase):
    pass


class PlayerUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=100)
    date_of_birth: date | None = None
    nationality: str | None = Field(None, min_length=1, max_length=100)
    position: Position | None = None
    shirt_number: int | None = Field(None, ge=1, le=99)
    team_id: int | None = None


class PlayerResponse(PlayerBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
