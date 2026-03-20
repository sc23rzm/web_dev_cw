from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.crud.base import CRUDBase
from app.models.match import Match
from app.schemas.match import MatchCreate, MatchUpdate


class CRUDMatch(CRUDBase[Match, MatchCreate, MatchUpdate]):
    def get_by_team(
        self,
        db: Session,
        team_id: int,
        skip: int = 0,
        limit: int = 20,
        season: str | None = None,
    ) -> tuple[list[Match], int]:
        query = db.query(Match).filter(
            or_(Match.home_team_id == team_id, Match.away_team_id == team_id)
        )
        if season:
            query = query.filter(Match.season == season)
        query = query.order_by(Match.match_date.desc())
        total = query.count()
        items = query.offset(skip).limit(limit).all()
        return items, total


crud_match = CRUDMatch(Match)
