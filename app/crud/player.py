from sqlalchemy.orm import Session

from app.crud.base import CRUDBase
from app.models.player import Player
from app.schemas.player import PlayerCreate, PlayerUpdate


class CRUDPlayer(CRUDBase[Player, PlayerCreate, PlayerUpdate]):
    def get_by_team(
        self, db: Session, team_id: int, skip: int = 0, limit: int = 20
    ) -> tuple[list[Player], int]:
        query = db.query(Player).filter(Player.team_id == team_id)
        total = query.count()
        items = query.offset(skip).limit(limit).all()
        return items, total


crud_player = CRUDPlayer(Player)
