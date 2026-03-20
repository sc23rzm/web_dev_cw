from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.auth.dependencies import require_admin
from app.crud.match import crud_match
from app.crud.team import crud_team
from app.database import get_db
from app.exceptions.custom import NotFoundException, SportsAPIException
from app.models.user import User
from app.schemas.common import PaginatedResponse
from app.schemas.match import MatchCreate, MatchResponse, MatchUpdate

router = APIRouter(prefix="/matches", tags=["Matches"])


@router.get("", response_model=PaginatedResponse)
def list_matches(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    season: str | None = None,
    status: str | None = None,
    db: Session = Depends(get_db),
):
    """List all matches with pagination and optional filtering."""
    skip = (page - 1) * per_page
    items, total = crud_match.get_multi(
        db, skip=skip, limit=per_page, season=season, status=status
    )
    return PaginatedResponse(
        total=total,
        page=page,
        per_page=per_page,
        items=[MatchResponse.model_validate(m) for m in items],
    )


@router.post("", response_model=MatchResponse, status_code=201)
def create_match(
    match_in: MatchCreate,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    """Create a new match (admin only)."""
    if not crud_team.get(db, match_in.home_team_id):
        raise NotFoundException("Team", match_in.home_team_id)
    if not crud_team.get(db, match_in.away_team_id):
        raise NotFoundException("Team", match_in.away_team_id)
    if match_in.home_team_id == match_in.away_team_id:
        raise SportsAPIException("Home and away teams must be different", 400)
    return crud_match.create(db, obj_in=match_in)


@router.get("/{match_id}", response_model=MatchResponse)
def get_match(match_id: int, db: Session = Depends(get_db)):
    """Get a match by ID."""
    match = crud_match.get(db, match_id)
    if not match:
        raise NotFoundException("Match", match_id)
    return match


@router.put("/{match_id}", response_model=MatchResponse)
def update_match(
    match_id: int,
    match_in: MatchUpdate,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    """Update a match (admin only)."""
    match = crud_match.get(db, match_id)
    if not match:
        raise NotFoundException("Match", match_id)
    return crud_match.update(db, db_obj=match, obj_in=match_in)


@router.delete("/{match_id}", status_code=204)
def delete_match(
    match_id: int,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    """Delete a match (admin only)."""
    match = crud_match.delete(db, id=match_id)
    if not match:
        raise NotFoundException("Match", match_id)
