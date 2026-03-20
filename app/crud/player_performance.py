from app.crud.base import CRUDBase
from app.models.player_performance import PlayerPerformance
from app.schemas.player_performance import PerformanceCreate, PerformanceUpdate


class CRUDPerformance(CRUDBase[PlayerPerformance, PerformanceCreate, PerformanceUpdate]):
    pass


crud_performance = CRUDPerformance(PlayerPerformance)
