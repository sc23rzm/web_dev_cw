from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class MatchStatus(str, Enum):
    SCHEDULED = "scheduled"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


class MatchBase(BaseModel):
    home_team_id: int
    away_team_id: int
    match_date: datetime
    season: str = Field(..., min_length=4, max_length=20)
    matchday: int = Field(..., ge=1, le=50)
    home_score: int | None = None
    away_score: int | None = None
    status: MatchStatus = MatchStatus.SCHEDULED
    venue: str = Field(..., min_length=1, max_length=100)
    referee: str | None = None
    attendance: int | None = Field(None, ge=0)


class MatchCreate(MatchBase):
    pass


class MatchUpdate(BaseModel):
    home_team_id: int | None = None
    away_team_id: int | None = None
    match_date: datetime | None = None
    season: str | None = Field(None, min_length=4, max_length=20)
    matchday: int | None = Field(None, ge=1, le=50)
    home_score: int | None = None
    away_score: int | None = None
    status: MatchStatus | None = None
    venue: str | None = Field(None, min_length=1, max_length=100)
    referee: str | None = None
    attendance: int | None = Field(None, ge=0)


class MatchResponse(MatchBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
