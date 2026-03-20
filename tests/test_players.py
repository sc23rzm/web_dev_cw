from tests.conftest import auth_header


def create_team(client, admin_token):
    resp = client.post("/teams", json={
        "name": "Arsenal", "short_name": "ARS", "city": "London",
        "country": "England", "founded_year": 1886, "stadium": "Emirates",
    }, headers=auth_header(admin_token))
    return resp.json()["id"]


def sample_player(team_id):
    return {
        "name": "Bukayo Saka",
        "date_of_birth": "2001-09-05",
        "nationality": "England",
        "position": "FWD",
        "shirt_number": 7,
        "team_id": team_id,
    }


class TestListPlayers:
    def test_list_players_empty(self, client):
        resp = client.get("/players")
        assert resp.status_code == 200
        assert resp.json()["total"] == 0

    def test_list_players_filter_position(self, client, admin_token):
        tid = create_team(client, admin_token)
        client.post("/players", json=sample_player(tid), headers=auth_header(admin_token))
        resp = client.get("/players?position=FWD")
        assert resp.json()["total"] == 1
        resp2 = client.get("/players?position=GK")
        assert resp2.json()["total"] == 0


class TestCreatePlayer:
    def test_create_player_admin(self, client, admin_token):
        tid = create_team(client, admin_token)
        resp = client.post("/players", json=sample_player(tid),
                           headers=auth_header(admin_token))
        assert resp.status_code == 201
        assert resp.json()["name"] == "Bukayo Saka"

    def test_create_player_no_auth(self, client, admin_token):
        tid = create_team(client, admin_token)
        resp = client.post("/players", json=sample_player(tid))
        assert resp.status_code == 403

    def test_create_player_invalid_team(self, client, admin_token):
        resp = client.post("/players", json=sample_player(999),
                           headers=auth_header(admin_token))
        assert resp.status_code == 404

    def test_create_player_invalid_position(self, client, admin_token):
        tid = create_team(client, admin_token)
        data = sample_player(tid)
        data["position"] = "XYZ"
        resp = client.post("/players", json=data, headers=auth_header(admin_token))
        assert resp.status_code == 422


class TestGetPlayer:
    def test_get_player(self, client, admin_token):
        tid = create_team(client, admin_token)
        create = client.post("/players", json=sample_player(tid),
                             headers=auth_header(admin_token))
        pid = create.json()["id"]
        resp = client.get(f"/players/{pid}")
        assert resp.status_code == 200
        assert resp.json()["name"] == "Bukayo Saka"

    def test_get_player_not_found(self, client):
        assert client.get("/players/999").status_code == 404


class TestUpdatePlayer:
    def test_update_player(self, client, admin_token):
        tid = create_team(client, admin_token)
        create = client.post("/players", json=sample_player(tid),
                             headers=auth_header(admin_token))
        pid = create.json()["id"]
        resp = client.put(f"/players/{pid}",
            json={"shirt_number": 10}, headers=auth_header(admin_token))
        assert resp.status_code == 200
        assert resp.json()["shirt_number"] == 10


class TestDeletePlayer:
    def test_delete_player(self, client, admin_token):
        tid = create_team(client, admin_token)
        create = client.post("/players", json=sample_player(tid),
                             headers=auth_header(admin_token))
        pid = create.json()["id"]
        resp = client.delete(f"/players/{pid}", headers=auth_header(admin_token))
        assert resp.status_code == 204
