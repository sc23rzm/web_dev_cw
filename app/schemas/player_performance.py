from datetime import datetime

from pydantic import BaseModel, Field


class PerformanceBase(BaseModel):
    player_id: int
    match_id: int
    minutes_played: int = Field(default=0, ge=0, le=120)
    goals: int = Field(default=0, ge=0)
    assists: int = Field(default=0, ge=0)
    yellow_cards: int = Field(default=0, ge=0, le=2)
    red_cards: int = Field(default=0, ge=0, le=1)
    shots_on_target: int = Field(default=0, ge=0)
    passes_completed: int = Field(default=0, ge=0)
    tackles: int = Field(default=0, ge=0)
    saves: int = Field(default=0, ge=0)
    rating: float | None = Field(None, ge=0.0, le=10.0)


class PerformanceCreate(PerformanceBase):
    pass


class PerformanceUpdate(BaseModel):
    minutes_played: int | None = Field(None, ge=0, le=120)
    goals: int | None = Field(None, ge=0)
    assists: int | None = Field(None, ge=0)
    yellow_cards: int | None = Field(None, ge=0, le=2)
    red_cards: int | None = Field(None, ge=0, le=1)
    shots_on_target: int | None = Field(None, ge=0)
    passes_completed: int | None = Field(None, ge=0)
    tackles: int | None = Field(None, ge=0)
    saves: int | None = Field(None, ge=0)
    rating: float | None = Field(None, ge=0.0, le=10.0)


class PerformanceResponse(PerformanceBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
