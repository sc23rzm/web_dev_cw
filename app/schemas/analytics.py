from pydantic import BaseModel


class StandingsEntry(BaseModel):
    position: int
    team_id: int
    team_name: str
    played: int
    won: int
    drawn: int
    lost: int
    goals_for: int
    goals_against: int
    goal_difference: int
    points: int


class TopScorer(BaseModel):
    player_id: int
    player_name: str
    team_name: str
    goals: int
    assists: int
    matches_played: int


class TeamForm(BaseModel):
    team_id: int
    team_name: str
    form: str  # e.g. "W-W-D-L-W"
    matches: list[dict]


class HeadToHead(BaseModel):
    team1_id: int
    team1_name: str
    team2_id: int
    team2_name: str
    total_matches: int
    team1_wins: int
    team2_wins: int
    draws: int
    team1_goals: int
    team2_goals: int


class PlayerSummary(BaseModel):
    player_id: int
    player_name: str
    team_name: str
    position: str
    total_matches: int
    total_minutes: int
    total_goals: int
    total_assists: int
    total_yellow_cards: int
    total_red_cards: int
    total_shots_on_target: int
    total_passes_completed: int
    total_tackles: int
    total_saves: int
    average_rating: float | None
