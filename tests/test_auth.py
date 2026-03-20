from tests.conftest import auth_header


class TestRegister:
    def test_register_success(self, client):
        resp = client.post("/auth/register", json={
            "username": "newuser", "email": "new@test.com", "password": "pass123"
        })
        assert resp.status_code == 201
        data = resp.json()
        assert data["username"] == "newuser"
        assert data["email"] == "new@test.com"
        assert data["role"] == "user"
        assert "hashed_password" not in data

    def test_register_duplicate_username(self, client):
        client.post("/auth/register", json={
            "username": "dup", "email": "a@test.com", "password": "pass123"
        })
        resp = client.post("/auth/register", json={
            "username": "dup", "email": "b@test.com", "password": "pass123"
        })
        assert resp.status_code == 409

    def test_register_duplicate_email(self, client):
        client.post("/auth/register", json={
            "username": "user1", "email": "same@test.com", "password": "pass123"
        })
        resp = client.post("/auth/register", json={
            "username": "user2", "email": "same@test.com", "password": "pass123"
        })
        assert resp.status_code == 409

    def test_register_short_password(self, client):
        resp = client.post("/auth/register", json={
            "username": "user", "email": "x@test.com", "password": "12345"
        })
        assert resp.status_code == 422

    def test_register_invalid_email(self, client):
        resp = client.post("/auth/register", json={
            "username": "user", "email": "not-an-email", "password": "pass123"
        })
        assert resp.status_code == 422


class TestLogin:
    def test_login_success(self, client):
        client.post("/auth/register", json={
            "username": "loginuser", "email": "login@test.com", "password": "pass123"
        })
        resp = client.post("/auth/login", json={
            "username": "loginuser", "email": "login@test.com", "password": "pass123"
        })
        assert resp.status_code == 200
        data = resp.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    def test_login_wrong_password(self, client):
        client.post("/auth/register", json={
            "username": "user", "email": "u@test.com", "password": "pass123"
        })
        resp = client.post("/auth/login", json={
            "username": "user", "email": "u@test.com", "password": "wrongpass"
        })
        assert resp.status_code == 401

    def test_login_nonexistent_user(self, client):
        resp = client.post("/auth/login", json={
            "username": "ghost", "email": "g@test.com", "password": "pass123"
        })
        assert resp.status_code == 401


class TestUserProfile:
    def test_get_profile(self, client, user_token):
        resp = client.get("/users/me", headers=auth_header(user_token))
        assert resp.status_code == 200
        assert resp.json()["username"] == "testuser"

    def test_update_profile(self, client, user_token):
        resp = client.put("/users/me",
            json={"email": "updated@test.com"},
            headers=auth_header(user_token),
        )
        assert resp.status_code == 200
        assert resp.json()["email"] == "updated@test.com"

    def test_get_profile_no_auth(self, client):
        resp = client.get("/users/me")
        assert resp.status_code == 403
