from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.auth.dependencies import require_admin
from app.crud.player import crud_player
from app.crud.team import crud_team
from app.database import get_db
from app.exceptions.custom import NotFoundException
from app.models.user import User
from app.schemas.common import PaginatedResponse
from app.schemas.player import PlayerCreate, PlayerResponse, PlayerUpdate

router = APIRouter(prefix="/players", tags=["Players"])


@router.get("", response_model=PaginatedResponse)
def list_players(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    position: str | None = None,
    team_id: int | None = None,
    db: Session = Depends(get_db),
):
    """List all players with pagination and optional filtering."""
    skip = (page - 1) * per_page
    items, total = crud_player.get_multi(
        db, skip=skip, limit=per_page, position=position, team_id=team_id
    )
    return PaginatedResponse(
        total=total,
        page=page,
        per_page=per_page,
        items=[PlayerResponse.model_validate(p) for p in items],
    )


@router.post("", response_model=PlayerResponse, status_code=201)
def create_player(
    player_in: PlayerCreate,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    """Create a new player (admin only)."""
    if not crud_team.get(db, player_in.team_id):
        raise NotFoundException("Team", player_in.team_id)
    return crud_player.create(db, obj_in=player_in)


@router.get("/{player_id}", response_model=PlayerResponse)
def get_player(player_id: int, db: Session = Depends(get_db)):
    """Get a player by ID."""
    player = crud_player.get(db, player_id)
    if not player:
        raise NotFoundException("Player", player_id)
    return player


@router.put("/{player_id}", response_model=PlayerResponse)
def update_player(
    player_id: int,
    player_in: PlayerUpdate,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    """Update a player (admin only)."""
    player = crud_player.get(db, player_id)
    if not player:
        raise NotFoundException("Player", player_id)
    if player_in.team_id is not None and not crud_team.get(db, player_in.team_id):
        raise NotFoundException("Team", player_in.team_id)
    return crud_player.update(db, db_obj=player, obj_in=player_in)


@router.delete("/{player_id}", status_code=204)
def delete_player(
    player_id: int,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    """Delete a player (admin only)."""
    player = crud_player.delete(db, id=player_id)
    if not player:
        raise NotFoundException("Player", player_id)
