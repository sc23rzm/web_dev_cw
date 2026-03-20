from tests.conftest import auth_header


class TestListTeams:
    def test_list_teams_empty(self, client):
        resp = client.get("/teams")
        assert resp.status_code == 200
        data = resp.json()
        assert data["total"] == 0
        assert data["items"] == []

    def test_list_teams_with_data(self, client, admin_token, sample_team):
        client.post("/teams", json=sample_team, headers=auth_header(admin_token))
        resp = client.get("/teams")
        assert resp.status_code == 200
        assert resp.json()["total"] == 1

    def test_list_teams_pagination(self, client, admin_token, sample_team, sample_team2):
        client.post("/teams", json=sample_team, headers=auth_header(admin_token))
        client.post("/teams", json=sample_team2, headers=auth_header(admin_token))
        resp = client.get("/teams?page=1&per_page=1")
        data = resp.json()
        assert data["total"] == 2
        assert len(data["items"]) == 1
        assert data["page"] == 1
        assert data["per_page"] == 1


class TestCreateTeam:
    def test_create_team_admin(self, client, admin_token, sample_team):
        resp = client.post("/teams", json=sample_team, headers=auth_header(admin_token))
        assert resp.status_code == 201
        data = resp.json()
        assert data["name"] == "Arsenal"
        assert data["short_name"] == "ARS"

    def test_create_team_no_auth(self, client, sample_team):
        resp = client.post("/teams", json=sample_team)
        assert resp.status_code == 403

    def test_create_team_user_forbidden(self, client, user_token, sample_team):
        resp = client.post("/teams", json=sample_team, headers=auth_header(user_token))
        assert resp.status_code == 403

    def test_create_team_duplicate(self, client, admin_token, sample_team):
        client.post("/teams", json=sample_team, headers=auth_header(admin_token))
        resp = client.post("/teams", json=sample_team, headers=auth_header(admin_token))
        assert resp.status_code == 409


class TestGetTeam:
    def test_get_team_success(self, client, admin_token, sample_team):
        create = client.post("/teams", json=sample_team, headers=auth_header(admin_token))
        tid = create.json()["id"]
        resp = client.get(f"/teams/{tid}")
        assert resp.status_code == 200
        assert resp.json()["name"] == "Arsenal"

    def test_get_team_not_found(self, client):
        resp = client.get("/teams/999")
        assert resp.status_code == 404


class TestUpdateTeam:
    def test_update_team(self, client, admin_token, sample_team):
        create = client.post("/teams", json=sample_team, headers=auth_header(admin_token))
        tid = create.json()["id"]
        resp = client.put(f"/teams/{tid}",
            json={"city": "North London"},
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 200
        assert resp.json()["city"] == "North London"

    def test_update_team_not_found(self, client, admin_token):
        resp = client.put("/teams/999",
            json={"city": "X"}, headers=auth_header(admin_token))
        assert resp.status_code == 404


class TestDeleteTeam:
    def test_delete_team(self, client, admin_token, sample_team):
        create = client.post("/teams", json=sample_team, headers=auth_header(admin_token))
        tid = create.json()["id"]
        resp = client.delete(f"/teams/{tid}", headers=auth_header(admin_token))
        assert resp.status_code == 204
        assert client.get(f"/teams/{tid}").status_code == 404

    def test_delete_team_not_found(self, client, admin_token):
        resp = client.delete("/teams/999", headers=auth_header(admin_token))
        assert resp.status_code == 404
