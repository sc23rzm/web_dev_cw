from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Match(Base):
    __tablename__ = "matches"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    home_team_id: Mapped[int] = mapped_column(ForeignKey("teams.id"), index=True)
    away_team_id: Mapped[int] = mapped_column(ForeignKey("teams.id"), index=True)
    match_date: Mapped[datetime] = mapped_column(DateTime)
    season: Mapped[str] = mapped_column(String(20))  # e.g. "2024-25"
    matchday: Mapped[int] = mapped_column(Integer)
    home_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    away_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    status: Mapped[str] = mapped_column(
        String(20), default="scheduled"
    )  # scheduled, in_progress, completed
    venue: Mapped[str] = mapped_column(String(100))
    referee: Mapped[str | None] = mapped_column(String(100), nullable=True)
    attendance: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    home_team: Mapped["Team"] = relationship(  # noqa: F821
        foreign_keys=[home_team_id], back_populates="home_matches"
    )
    away_team: Mapped["Team"] = relationship(  # noqa: F821
        foreign_keys=[away_team_id], back_populates="away_matches"
    )
    performances: Mapped[list["PlayerPerformance"]] = relationship(  # noqa: F821
        back_populates="match", cascade="all, delete-orphan"
    )
