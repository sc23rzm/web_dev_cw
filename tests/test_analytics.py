from tests.conftest import auth_header


def seed_analytics_data(client, admin_token):
    """Create two teams, two players, two matches, and performances."""
    t1 = client.post("/teams", json={
        "name": "Arsenal", "short_name": "ARS", "city": "London",
        "country": "England", "founded_year": 1886, "stadium": "Emirates",
    }, headers=auth_header(admin_token)).json()["id"]
    t2 = client.post("/teams", json={
        "name": "Chelsea", "short_name": "CHE", "city": "London",
        "country": "England", "founded_year": 1905, "stadium": "Stamford Bridge",
    }, headers=auth_header(admin_token)).json()["id"]

    p1 = client.post("/players", json={
        "name": "Saka", "date_of_birth": "2001-09-05", "nationality": "England",
        "position": "FWD", "shirt_number": 7, "team_id": t1,
    }, headers=auth_header(admin_token)).json()["id"]
    p2 = client.post("/players", json={
        "name": "Palmer", "date_of_birth": "2002-05-06", "nationality": "England",
        "position": "MID", "shirt_number": 20, "team_id": t2,
    }, headers=auth_header(admin_token)).json()["id"]

    # Match 1: Arsenal 2-1 Chelsea
    m1 = client.post("/matches", json={
        "home_team_id": t1, "away_team_id": t2,
        "match_date": "2024-10-15T15:00:00", "season": "2024-25",
        "matchday": 1, "home_score": 2, "away_score": 1,
        "status": "completed", "venue": "Emirates",
    }, headers=auth_header(admin_token)).json()["id"]
    # Match 2: Chelsea 0-0 Arsenal
    m2 = client.post("/matches", json={
        "home_team_id": t2, "away_team_id": t1,
        "match_date": "2024-11-20T15:00:00", "season": "2024-25",
        "matchday": 2, "home_score": 0, "away_score": 0,
        "status": "completed", "venue": "Stamford Bridge",
    }, headers=auth_header(admin_token)).json()["id"]

    # Performances
    client.post("/performances", json={
        "player_id": p1, "match_id": m1, "minutes_played": 90,
        "goals": 2, "assists": 0, "yellow_cards": 0, "red_cards": 0,
        "shots_on_target": 4, "passes_completed": 35, "tackles": 1,
        "saves": 0, "rating": 9.0,
    }, headers=auth_header(admin_token))
    client.post("/performances", json={
        "player_id": p2, "match_id": m1, "minutes_played": 90,
        "goals": 1, "assists": 0, "yellow_cards": 1, "red_cards": 0,
        "shots_on_target": 2, "passes_completed": 40, "tackles": 3,
        "saves": 0, "rating": 7.0,
    }, headers=auth_header(admin_token))
    client.post("/performances", json={
        "player_id": p1, "match_id": m2, "minutes_played": 90,
        "goals": 0, "assists": 0, "yellow_cards": 0, "red_cards": 0,
        "shots_on_target": 1, "passes_completed": 30, "tackles": 2,
        "saves": 0, "rating": 6.5,
    }, headers=auth_header(admin_token))

    return t1, t2, p1, p2


class TestStandings:
    def test_standings(self, client, admin_token):
        seed_analytics_data(client, admin_token)
        resp = client.get("/analytics/standings?season=2024-25")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) == 2
        # Arsenal: W + D = 4pts, Chelsea: L + D = 1pt
        assert data[0]["team_name"] == "Arsenal"
        assert data[0]["points"] == 4
        assert data[1]["team_name"] == "Chelsea"
        assert data[1]["points"] == 1

    def test_standings_empty_season(self, client):
        resp = client.get("/analytics/standings?season=1999-00")
        assert resp.status_code == 200
        assert resp.json() == []


class TestTopScorers:
    def test_top_scorers(self, client, admin_token):
        seed_analytics_data(client, admin_token)
        resp = client.get("/analytics/top-scorers?season=2024-25")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) == 2
        assert data[0]["player_name"] == "Saka"
        assert data[0]["goals"] == 2


class TestTeamForm:
    def test_team_form(self, client, admin_token):
        t1, _, _, _ = seed_analytics_data(client, admin_token)
        resp = client.get(f"/analytics/team/{t1}/form?last_n=5")
        assert resp.status_code == 200
        data = resp.json()
        assert "W" in data["form"] or "D" in data["form"]
        assert len(data["matches"]) == 2

    def test_team_form_not_found(self, client):
        resp = client.get("/analytics/team/999/form")
        assert resp.status_code == 404


class TestHeadToHead:
    def test_head_to_head(self, client, admin_token):
        t1, t2, _, _ = seed_analytics_data(client, admin_token)
        resp = client.get(f"/analytics/head-to-head?team1_id={t1}&team2_id={t2}")
        assert resp.status_code == 200
        data = resp.json()
        assert data["total_matches"] == 2
        assert data["team1_wins"] == 1
        assert data["draws"] == 1

    def test_head_to_head_not_found(self, client):
        resp = client.get("/analytics/head-to-head?team1_id=999&team2_id=998")
        assert resp.status_code == 404


class TestPlayerSummary:
    def test_player_summary(self, client, admin_token):
        _, _, p1, _ = seed_analytics_data(client, admin_token)
        resp = client.get(f"/analytics/player/{p1}/summary")
        assert resp.status_code == 200
        data = resp.json()
        assert data["total_goals"] == 2
        assert data["total_matches"] == 2
        assert data["average_rating"] is not None

    def test_player_summary_not_found(self, client):
        resp = client.get("/analytics/player/999/summary")
        assert resp.status_code == 404
