from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.auth.dependencies import require_admin
from app.crud.match import crud_match
from app.crud.player import crud_player
from app.crud.player_performance import crud_performance
from app.database import get_db
from app.exceptions.custom import NotFoundException
from app.models.user import User
from app.schemas.common import PaginatedResponse
from app.schemas.player_performance import (
    PerformanceCreate,
    PerformanceResponse,
    PerformanceUpdate,
)

router = APIRouter(prefix="/performances", tags=["Player Performances"])


@router.get("", response_model=PaginatedResponse)
def list_performances(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    player_id: int | None = None,
    match_id: int | None = None,
    db: Session = Depends(get_db),
):
    """List all player performances with pagination and optional filtering."""
    skip = (page - 1) * per_page
    items, total = crud_performance.get_multi(
        db, skip=skip, limit=per_page, player_id=player_id, match_id=match_id
    )
    return PaginatedResponse(
        total=total,
        page=page,
        per_page=per_page,
        items=[PerformanceResponse.model_validate(p) for p in items],
    )


@router.post("", response_model=PerformanceResponse, status_code=201)
def create_performance(
    perf_in: PerformanceCreate,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    """Create a new player performance record (admin only)."""
    if not crud_player.get(db, perf_in.player_id):
        raise NotFoundException("Player", perf_in.player_id)
    if not crud_match.get(db, perf_in.match_id):
        raise NotFoundException("Match", perf_in.match_id)
    return crud_performance.create(db, obj_in=perf_in)


@router.get("/{performance_id}", response_model=PerformanceResponse)
def get_performance(performance_id: int, db: Session = Depends(get_db)):
    """Get a player performance by ID."""
    perf = crud_performance.get(db, performance_id)
    if not perf:
        raise NotFoundException("PlayerPerformance", performance_id)
    return perf


@router.put("/{performance_id}", response_model=PerformanceResponse)
def update_performance(
    performance_id: int,
    perf_in: PerformanceUpdate,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    """Update a player performance record (admin only)."""
    perf = crud_performance.get(db, performance_id)
    if not perf:
        raise NotFoundException("PlayerPerformance", performance_id)
    return crud_performance.update(db, db_obj=perf, obj_in=perf_in)


@router.delete("/{performance_id}", status_code=204)
def delete_performance(
    performance_id: int,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    """Delete a player performance record (admin only)."""
    perf = crud_performance.delete(db, id=performance_id)
    if not perf:
        raise NotFoundException("PlayerPerformance", performance_id)
