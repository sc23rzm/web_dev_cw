from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.auth.dependencies import require_admin
from app.crud.match import crud_match
from app.crud.player import crud_player
from app.crud.team import crud_team
from app.database import get_db
from app.exceptions.custom import DuplicateException, NotFoundException
from app.models.user import User
from app.schemas.common import PaginatedResponse
from app.schemas.match import MatchResponse
from app.schemas.player import PlayerResponse
from app.schemas.team import TeamCreate, TeamResponse, TeamUpdate

router = APIRouter(prefix="/teams", tags=["Teams"])


@router.get("", response_model=PaginatedResponse)
def list_teams(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    country: str | None = None,
    db: Session = Depends(get_db),
):
    """List all teams with pagination and optional filtering."""
    skip = (page - 1) * per_page
    items, total = crud_team.get_multi(db, skip=skip, limit=per_page, country=country)
    return PaginatedResponse(
        total=total,
        page=page,
        per_page=per_page,
        items=[TeamResponse.model_validate(t) for t in items],
    )


@router.post("", response_model=TeamResponse, status_code=201)
def create_team(
    team_in: TeamCreate,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    """Create a new team (admin only)."""
    if crud_team.get_by_name(db, team_in.name):
        raise DuplicateException(f"Team '{team_in.name}' already exists")
    return crud_team.create(db, obj_in=team_in)


@router.get("/{team_id}", response_model=TeamResponse)
def get_team(team_id: int, db: Session = Depends(get_db)):
    """Get a team by ID."""
    team = crud_team.get(db, team_id)
    if not team:
        raise NotFoundException("Team", team_id)
    return team


@router.put("/{team_id}", response_model=TeamResponse)
def update_team(
    team_id: int,
    team_in: TeamUpdate,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    """Update a team (admin only)."""
    team = crud_team.get(db, team_id)
    if not team:
        raise NotFoundException("Team", team_id)
    return crud_team.update(db, db_obj=team, obj_in=team_in)


@router.delete("/{team_id}", status_code=204)
def delete_team(
    team_id: int,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    """Delete a team (admin only)."""
    team = crud_team.delete(db, id=team_id)
    if not team:
        raise NotFoundException("Team", team_id)


@router.get("/{team_id}/players", response_model=PaginatedResponse)
def list_team_players(
    team_id: int,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """List all players for a specific team."""
    team = crud_team.get(db, team_id)
    if not team:
        raise NotFoundException("Team", team_id)
    skip = (page - 1) * per_page
    items, total = crud_player.get_by_team(db, team_id, skip=skip, limit=per_page)
    return PaginatedResponse(
        total=total,
        page=page,
        per_page=per_page,
        items=[PlayerResponse.model_validate(p) for p in items],
    )


@router.get("/{team_id}/matches", response_model=PaginatedResponse)
def list_team_matches(
    team_id: int,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    season: str | None = None,
    db: Session = Depends(get_db),
):
    """List all matches for a specific team."""
    team = crud_team.get(db, team_id)
    if not team:
        raise NotFoundException("Team", team_id)
    skip = (page - 1) * per_page
    items, total = crud_match.get_by_team(
        db, team_id, skip=skip, limit=per_page, season=season
    )
    return PaginatedResponse(
        total=total,
        page=page,
        per_page=per_page,
        items=[MatchResponse.model_validate(m) for m in items],
    )
