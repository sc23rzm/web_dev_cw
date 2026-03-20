from tests.conftest import auth_header


def create_two_teams(client, admin_token):
    t1 = client.post("/teams", json={
        "name": "Arsenal", "short_name": "ARS", "city": "London",
        "country": "England", "founded_year": 1886, "stadium": "Emirates",
    }, headers=auth_header(admin_token)).json()["id"]
    t2 = client.post("/teams", json={
        "name": "Chelsea", "short_name": "CHE", "city": "London",
        "country": "England", "founded_year": 1905, "stadium": "Stamford Bridge",
    }, headers=auth_header(admin_token)).json()["id"]
    return t1, t2


def sample_match(t1, t2):
    return {
        "home_team_id": t1,
        "away_team_id": t2,
        "match_date": "2024-10-15T15:00:00",
        "season": "2024-25",
        "matchday": 1,
        "home_score": 2,
        "away_score": 1,
        "status": "completed",
        "venue": "Emirates Stadium",
        "referee": "Michael Oliver",
        "attendance": 60000,
    }


class TestListMatches:
    def test_list_matches_empty(self, client):
        resp = client.get("/matches")
        assert resp.status_code == 200
        assert resp.json()["total"] == 0

    def test_list_matches_filter_season(self, client, admin_token):
        t1, t2 = create_two_teams(client, admin_token)
        client.post("/matches", json=sample_match(t1, t2),
                     headers=auth_header(admin_token))
        resp = client.get("/matches?season=2024-25")
        assert resp.json()["total"] == 1
        resp2 = client.get("/matches?season=2023-24")
        assert resp2.json()["total"] == 0


class TestCreateMatch:
    def test_create_match_admin(self, client, admin_token):
        t1, t2 = create_two_teams(client, admin_token)
        resp = client.post("/matches", json=sample_match(t1, t2),
                           headers=auth_header(admin_token))
        assert resp.status_code == 201
        assert resp.json()["home_score"] == 2

    def test_create_match_no_auth(self, client, admin_token):
        t1, t2 = create_two_teams(client, admin_token)
        resp = client.post("/matches", json=sample_match(t1, t2))
        assert resp.status_code == 403

    def test_create_match_same_team(self, client, admin_token):
        t1, _ = create_two_teams(client, admin_token)
        resp = client.post("/matches", json=sample_match(t1, t1),
                           headers=auth_header(admin_token))
        assert resp.status_code == 400

    def test_create_match_invalid_team(self, client, admin_token):
        t1, _ = create_two_teams(client, admin_token)
        resp = client.post("/matches", json=sample_match(t1, 999),
                           headers=auth_header(admin_token))
        assert resp.status_code == 404


class TestGetMatch:
    def test_get_match(self, client, admin_token):
        t1, t2 = create_two_teams(client, admin_token)
        create = client.post("/matches", json=sample_match(t1, t2),
                             headers=auth_header(admin_token))
        mid = create.json()["id"]
        resp = client.get(f"/matches/{mid}")
        assert resp.status_code == 200

    def test_get_match_not_found(self, client):
        assert client.get("/matches/999").status_code == 404


class TestUpdateMatch:
    def test_update_match(self, client, admin_token):
        t1, t2 = create_two_teams(client, admin_token)
        create = client.post("/matches", json=sample_match(t1, t2),
                             headers=auth_header(admin_token))
        mid = create.json()["id"]
        resp = client.put(f"/matches/{mid}",
            json={"home_score": 3}, headers=auth_header(admin_token))
        assert resp.status_code == 200
        assert resp.json()["home_score"] == 3


class TestDeleteMatch:
    def test_delete_match(self, client, admin_token):
        t1, t2 = create_two_teams(client, admin_token)
        create = client.post("/matches", json=sample_match(t1, t2),
                             headers=auth_header(admin_token))
        mid = create.json()["id"]
        resp = client.delete(f"/matches/{mid}", headers=auth_header(admin_token))
        assert resp.status_code == 204
