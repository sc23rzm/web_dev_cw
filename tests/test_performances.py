from tests.conftest import auth_header


def setup_match_with_player(client, admin_token):
    t1 = client.post("/teams", json={
        "name": "Arsenal", "short_name": "ARS", "city": "London",
        "country": "England", "founded_year": 1886, "stadium": "Emirates",
    }, headers=auth_header(admin_token)).json()["id"]
    t2 = client.post("/teams", json={
        "name": "Chelsea", "short_name": "CHE", "city": "London",
        "country": "England", "founded_year": 1905, "stadium": "Stamford Bridge",
    }, headers=auth_header(admin_token)).json()["id"]
    player = client.post("/players", json={
        "name": "Saka", "date_of_birth": "2001-09-05", "nationality": "England",
        "position": "FWD", "shirt_number": 7, "team_id": t1,
    }, headers=auth_header(admin_token)).json()["id"]
    match = client.post("/matches", json={
        "home_team_id": t1, "away_team_id": t2,
        "match_date": "2024-10-15T15:00:00", "season": "2024-25",
        "matchday": 1, "home_score": 2, "away_score": 1,
        "status": "completed", "venue": "Emirates",
    }, headers=auth_header(admin_token)).json()["id"]
    return player, match


def sample_perf(player_id, match_id):
    return {
        "player_id": player_id,
        "match_id": match_id,
        "minutes_played": 90,
        "goals": 1,
        "assists": 1,
        "yellow_cards": 0,
        "red_cards": 0,
        "shots_on_target": 3,
        "passes_completed": 42,
        "tackles": 2,
        "saves": 0,
        "rating": 8.5,
    }


class TestCreatePerformance:
    def test_create_performance(self, client, admin_token):
        pid, mid = setup_match_with_player(client, admin_token)
        resp = client.post("/performances",
            json=sample_perf(pid, mid), headers=auth_header(admin_token))
        assert resp.status_code == 201
        assert resp.json()["goals"] == 1

    def test_create_performance_no_auth(self, client, admin_token):
        pid, mid = setup_match_with_player(client, admin_token)
        resp = client.post("/performances", json=sample_perf(pid, mid))
        assert resp.status_code == 403

    def test_create_performance_invalid_player(self, client, admin_token):
        _, mid = setup_match_with_player(client, admin_token)
        resp = client.post("/performances",
            json=sample_perf(999, mid), headers=auth_header(admin_token))
        assert resp.status_code == 404


class TestListPerformances:
    def test_list_performances(self, client, admin_token):
        pid, mid = setup_match_with_player(client, admin_token)
        client.post("/performances",
            json=sample_perf(pid, mid), headers=auth_header(admin_token))
        resp = client.get("/performances")
        assert resp.json()["total"] == 1

    def test_list_performances_filter(self, client, admin_token):
        pid, mid = setup_match_with_player(client, admin_token)
        client.post("/performances",
            json=sample_perf(pid, mid), headers=auth_header(admin_token))
        resp = client.get(f"/performances?player_id={pid}")
        assert resp.json()["total"] == 1
        resp2 = client.get("/performances?player_id=999")
        assert resp2.json()["total"] == 0


class TestGetPerformance:
    def test_get_performance(self, client, admin_token):
        pid, mid = setup_match_with_player(client, admin_token)
        create = client.post("/performances",
            json=sample_perf(pid, mid), headers=auth_header(admin_token))
        perf_id = create.json()["id"]
        resp = client.get(f"/performances/{perf_id}")
        assert resp.status_code == 200

    def test_get_performance_not_found(self, client):
        assert client.get("/performances/999").status_code == 404


class TestDeletePerformance:
    def test_delete_performance(self, client, admin_token):
        pid, mid = setup_match_with_player(client, admin_token)
        create = client.post("/performances",
            json=sample_perf(pid, mid), headers=auth_header(admin_token))
        perf_id = create.json()["id"]
        resp = client.delete(f"/performances/{perf_id}",
                             headers=auth_header(admin_token))
        assert resp.status_code == 204
