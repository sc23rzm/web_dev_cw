from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.database import get_db
from app.exceptions.custom import NotFoundException
from app.models.match import Match
from app.models.player import Player
from app.models.player_performance import PlayerPerformance
from app.models.team import Team
from app.schemas.analytics import (
    HeadToHead,
    PlayerSummary,
    StandingsEntry,
    TeamForm,
    TopScorer,
)

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/standings", response_model=list[StandingsEntry])
def get_standings(
    season: str = Query(..., description="Season filter, e.g. '2024-25'"),
    db: Session = Depends(get_db),
):
    """Calculate league standings for a given season."""
    matches = (
        db.query(Match)
        .filter(Match.season == season, Match.status == "completed")
        .all()
    )

    team_stats: dict[int, dict] = {}
    for match in matches:
        for tid in (match.home_team_id, match.away_team_id):
            if tid not in team_stats:
                team_stats[tid] = dict(
                    played=0, won=0, drawn=0, lost=0, goals_for=0, goals_against=0
                )

        hs, aws = match.home_score, match.away_score
        h, a = match.home_team_id, match.away_team_id

        team_stats[h]["played"] += 1
        team_stats[a]["played"] += 1
        team_stats[h]["goals_for"] += hs
        team_stats[h]["goals_against"] += aws
        team_stats[a]["goals_for"] += aws
        team_stats[a]["goals_against"] += hs

        if hs > aws:
            team_stats[h]["won"] += 1
            team_stats[a]["lost"] += 1
        elif hs < aws:
            team_stats[a]["won"] += 1
            team_stats[h]["lost"] += 1
        else:
            team_stats[h]["drawn"] += 1
            team_stats[a]["drawn"] += 1

    # Build standings entries
    entries = []
    for tid, s in team_stats.items():
        team = db.query(Team).filter(Team.id == tid).first()
        gd = s["goals_for"] - s["goals_against"]
        pts = s["won"] * 3 + s["drawn"]
        entries.append(
            StandingsEntry(
                position=0,
                team_id=tid,
                team_name=team.name if team else "Unknown",
                played=s["played"],
                won=s["won"],
                drawn=s["drawn"],
                lost=s["lost"],
                goals_for=s["goals_for"],
                goals_against=s["goals_against"],
                goal_difference=gd,
                points=pts,
            )
        )

    # Sort: points desc, goal_difference desc, goals_for desc
    entries.sort(key=lambda e: (-e.points, -e.goal_difference, -e.goals_for))
    for i, entry in enumerate(entries, 1):
        entry.position = i

    return entries


@router.get("/top-scorers", response_model=list[TopScorer])
def get_top_scorers(
    season: str = Query(..., description="Season filter"),
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db),
):
    """Get top scorers for a given season."""
    results = (
        db.query(
            PlayerPerformance.player_id,
            func.sum(PlayerPerformance.goals).label("total_goals"),
            func.sum(PlayerPerformance.assists).label("total_assists"),
            func.count(PlayerPerformance.id).label("matches_played"),
        )
        .join(Match, PlayerPerformance.match_id == Match.id)
        .filter(Match.season == season)
        .group_by(PlayerPerformance.player_id)
        .having(func.sum(PlayerPerformance.goals) > 0)
        .order_by(func.sum(PlayerPerformance.goals).desc())
        .limit(limit)
        .all()
    )

    scorers = []
    for row in results:
        player = db.query(Player).filter(Player.id == row.player_id).first()
        team = db.query(Team).filter(Team.id == player.team_id).first() if player else None
        scorers.append(
            TopScorer(
                player_id=row.player_id,
                player_name=player.name if player else "Unknown",
                team_name=team.name if team else "Unknown",
                goals=row.total_goals,
                assists=row.total_assists,
                matches_played=row.matches_played,
            )
        )

    return scorers


@router.get("/team/{team_id}/form", response_model=TeamForm)
def get_team_form(
    team_id: int,
    last_n: int = Query(5, ge=1, le=20),
    db: Session = Depends(get_db),
):
    """Get a team's recent form (last N matches)."""
    team = db.query(Team).filter(Team.id == team_id).first()
    if not team:
        raise NotFoundException("Team", team_id)

    matches = (
        db.query(Match)
        .filter(
            or_(Match.home_team_id == team_id, Match.away_team_id == team_id),
            Match.status == "completed",
        )
        .order_by(Match.match_date.desc())
        .limit(last_n)
        .all()
    )

    form_list = []
    match_details = []
    for m in matches:
        if m.home_team_id == team_id:
            team_goals, opp_goals = m.home_score, m.away_score
        else:
            team_goals, opp_goals = m.away_score, m.home_score

        if team_goals > opp_goals:
            form_list.append("W")
        elif team_goals < opp_goals:
            form_list.append("L")
        else:
            form_list.append("D")

        opp_team = db.query(Team).filter(
            Team.id == (m.away_team_id if m.home_team_id == team_id else m.home_team_id)
        ).first()
        match_details.append({
            "match_id": m.id,
            "opponent": opp_team.name if opp_team else "Unknown",
            "score": f"{team_goals}-{opp_goals}",
            "result": form_list[-1],
            "date": m.match_date.isoformat(),
        })

    return TeamForm(
        team_id=team_id,
        team_name=team.name,
        form="-".join(form_list),
        matches=match_details,
    )


@router.get("/head-to-head", response_model=HeadToHead)
def get_head_to_head(
    team1_id: int = Query(...),
    team2_id: int = Query(...),
    db: Session = Depends(get_db),
):
    """Get head-to-head record between two teams."""
    team1 = db.query(Team).filter(Team.id == team1_id).first()
    if not team1:
        raise NotFoundException("Team", team1_id)
    team2 = db.query(Team).filter(Team.id == team2_id).first()
    if not team2:
        raise NotFoundException("Team", team2_id)

    matches = (
        db.query(Match)
        .filter(
            Match.status == "completed",
            or_(
                (Match.home_team_id == team1_id) & (Match.away_team_id == team2_id),
                (Match.home_team_id == team2_id) & (Match.away_team_id == team1_id),
            ),
        )
        .all()
    )

    t1_wins = t2_wins = draws = t1_goals = t2_goals = 0
    for m in matches:
        if m.home_team_id == team1_id:
            t1_g, t2_g = m.home_score, m.away_score
        else:
            t1_g, t2_g = m.away_score, m.home_score
        t1_goals += t1_g
        t2_goals += t2_g
        if t1_g > t2_g:
            t1_wins += 1
        elif t1_g < t2_g:
            t2_wins += 1
        else:
            draws += 1

    return HeadToHead(
        team1_id=team1_id,
        team1_name=team1.name,
        team2_id=team2_id,
        team2_name=team2.name,
        total_matches=len(matches),
        team1_wins=t1_wins,
        team2_wins=t2_wins,
        draws=draws,
        team1_goals=t1_goals,
        team2_goals=t2_goals,
    )


@router.get("/player/{player_id}/summary", response_model=PlayerSummary)
def get_player_summary(player_id: int, db: Session = Depends(get_db)):
    """Get aggregated career statistics for a player."""
    player = db.query(Player).filter(Player.id == player_id).first()
    if not player:
        raise NotFoundException("Player", player_id)
    team = db.query(Team).filter(Team.id == player.team_id).first()

    stats = (
        db.query(
            func.count(PlayerPerformance.id).label("total_matches"),
            func.sum(PlayerPerformance.minutes_played).label("total_minutes"),
            func.sum(PlayerPerformance.goals).label("total_goals"),
            func.sum(PlayerPerformance.assists).label("total_assists"),
            func.sum(PlayerPerformance.yellow_cards).label("total_yellow"),
            func.sum(PlayerPerformance.red_cards).label("total_red"),
            func.sum(PlayerPerformance.shots_on_target).label("total_shots"),
            func.sum(PlayerPerformance.passes_completed).label("total_passes"),
            func.sum(PlayerPerformance.tackles).label("total_tackles"),
            func.sum(PlayerPerformance.saves).label("total_saves"),
            func.avg(PlayerPerformance.rating).label("avg_rating"),
        )
        .filter(PlayerPerformance.player_id == player_id)
        .first()
    )

    return PlayerSummary(
        player_id=player.id,
        player_name=player.name,
        team_name=team.name if team else "Unknown",
        position=player.position,
        total_matches=stats.total_matches or 0,
        total_minutes=stats.total_minutes or 0,
        total_goals=stats.total_goals or 0,
        total_assists=stats.total_assists or 0,
        total_yellow_cards=stats.total_yellow or 0,
        total_red_cards=stats.total_red or 0,
        total_shots_on_target=stats.total_shots or 0,
        total_passes_completed=stats.total_passes or 0,
        total_tackles=stats.total_tackles or 0,
        total_saves=stats.total_saves or 0,
        average_rating=round(stats.avg_rating, 2) if stats.avg_rating else None,
    )
