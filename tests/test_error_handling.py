from tests.conftest import auth_header


class TestValidationErrors:
    def test_invalid_json(self, client, admin_token):
        resp = client.post("/teams",
            content="not json",
            headers={**auth_header(admin_token), "Content-Type": "application/json"},
        )
        assert resp.status_code == 422

    def test_missing_required_field(self, client, admin_token):
        resp = client.post("/teams",
            json={"name": "Test"},  # missing required fields
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 422

    def test_invalid_field_value(self, client, admin_token):
        resp = client.post("/teams", json={
            "name": "Test", "short_name": "T", "city": "London",
            "founded_year": 1500,  # below minimum
            "stadium": "Stadium",
        }, headers=auth_header(admin_token))
        assert resp.status_code == 422


class TestNotFoundErrors:
    def test_team_not_found(self, client):
        assert client.get("/teams/99999").status_code == 404

    def test_player_not_found(self, client):
        assert client.get("/players/99999").status_code == 404

    def test_match_not_found(self, client):
        assert client.get("/matches/99999").status_code == 404


class TestAuthErrors:
    def test_invalid_token(self, client):
        resp = client.get("/users/me",
            headers={"Authorization": "Bearer invalidtoken"})
        assert resp.status_code == 401

    def test_expired_token_format(self, client):
        resp = client.get("/users/me",
            headers={"Authorization": "Bearer x.y.z"})
        assert resp.status_code == 401

    def test_non_admin_write(self, client, user_token):
        resp = client.post("/teams", json={
            "name": "Test", "short_name": "TST", "city": "Test",
            "country": "Test", "founded_year": 2000, "stadium": "Test",
        }, headers=auth_header(user_token))
        assert resp.status_code == 403
