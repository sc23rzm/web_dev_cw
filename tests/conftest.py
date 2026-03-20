import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app

SQLALCHEMY_DATABASE_URL = "sqlite://"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(autouse=True)
def db():
    """Create fresh tables for each test."""
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client(db):
    """Test client with overridden DB dependency."""

    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def admin_token(client):
    """Register an admin user and return a valid JWT token."""
    client.post("/auth/register", json={
        "username": "admin", "email": "admin@test.com", "password": "admin123"
    })
    # Manually set role to admin in DB
    from app.models.user import User
    db_session = next(app.dependency_overrides[get_db]())
    user = db_session.query(User).filter(User.username == "admin").first()
    user.role = "admin"
    db_session.commit()
    resp = client.post("/auth/login", json={
        "username": "admin", "email": "admin@test.com", "password": "admin123"
    })
    return resp.json()["access_token"]


@pytest.fixture
def user_token(client):
    """Register a normal user and return a valid JWT token."""
    client.post("/auth/register", json={
        "username": "testuser", "email": "user@test.com", "password": "user1234"
    })
    resp = client.post("/auth/login", json={
        "username": "testuser", "email": "user@test.com", "password": "user1234"
    })
    return resp.json()["access_token"]


def auth_header(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def sample_team():
    return {
        "name": "Arsenal",
        "short_name": "ARS",
        "city": "London",
        "country": "England",
        "founded_year": 1886,
        "stadium": "Emirates Stadium",
    }


@pytest.fixture
def sample_team2():
    return {
        "name": "Chelsea",
        "short_name": "CHE",
        "city": "London",
        "country": "England",
        "founded_year": 1905,
        "stadium": "Stamford Bridge",
    }
