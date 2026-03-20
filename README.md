# Football Statistics API

A comprehensive RESTful API for football (soccer) statistics built with FastAPI, featuring full CRUD operations on multiple interconnected data models, JWT authentication, and advanced analytics endpoints.

## Tech Stack

- **Framework**: FastAPI (Python 3.11+)
- **Database**: SQLite via SQLAlchemy 2.0 (ORM with mapped columns)
- **Authentication**: JWT tokens (python-jose) + bcrypt password hashing (passlib)
- **Validation**: Pydantic v2 with strict field constraints
- **Testing**: pytest + httpx with isolated in-memory SQLite per test
- **Documentation**: Auto-generated Swagger UI at `/docs`

## Quick Start

### 1. Install Dependencies

```bash
cd sports-stats-api
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env with your preferred settings
```

### 3. Seed the Database

```bash
python -m app.seed
```

This creates demo data: 2 users, 6 Premier League teams, 40 players, 30 matches, and 400+ performance records.

### 4. Run the Server

```bash
uvicorn app.main:app --reload
```

### 5. Explore the API

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### 6. Run Tests

```bash
pytest -v --cov=app
```

## Authentication

The API uses JWT Bearer token authentication.

1. **Register**: `POST /auth/register` with username, email, password
2. **Login**: `POST /auth/login` to get a JWT access token
3. **Use token**: Include `Authorization: Bearer <token>` header on protected endpoints

### Role-Based Access

- **Public**: All GET endpoints (list, retrieve, analytics)
- **Admin**: All POST, PUT, DELETE endpoints (create, update, delete resources)
- **Authenticated**: View/update own user profile

Default admin credentials (after seeding): `admin` / `admin123`

## Data Models

| Model | Description | Relationships |
|-------|-------------|---------------|
| **User** | API users with roles (admin/user) | - |
| **Team** | Football clubs | Has many Players, Matches |
| **Player** | Individual footballers | Belongs to Team, has many Performances |
| **Match** | Fixtures/results between teams | Belongs to home/away Team, has many Performances |
| **PlayerPerformance** | Per-match player statistics | Belongs to Player and Match |

## API Endpoints (27 total)

### Authentication (2)
- `POST /auth/register` - Register new user
- `POST /auth/login` - Login and get JWT token

### Users (2)
- `GET /users/me` - Get current user profile
- `PUT /users/me` - Update current user profile

### Teams (7)
- `GET /teams` - List all teams (paginated, filterable by country)
- `POST /teams` - Create team (admin)
- `GET /teams/{id}` - Get team by ID
- `PUT /teams/{id}` - Update team (admin)
- `DELETE /teams/{id}` - Delete team (admin)
- `GET /teams/{id}/players` - List team's players
- `GET /teams/{id}/matches` - List team's matches

### Players (5)
- `GET /players` - List players (paginated, filterable by position/team)
- `POST /players` - Create player (admin)
- `GET /players/{id}` - Get player by ID
- `PUT /players/{id}` - Update player (admin)
- `DELETE /players/{id}` - Delete player (admin)

### Matches (5)
- `GET /matches` - List matches (paginated, filterable by season/status)
- `POST /matches` - Create match (admin)
- `GET /matches/{id}` - Get match by ID
- `PUT /matches/{id}` - Update match (admin)
- `DELETE /matches/{id}` - Delete match (admin)

### Performances (5)
- `GET /performances` - List performances (paginated, filterable)
- `POST /performances` - Create performance (admin)
- `GET /performances/{id}` - Get performance by ID
- `PUT /performances/{id}` - Update performance (admin)
- `DELETE /performances/{id}` - Delete performance (admin)

### Analytics (5)
- `GET /analytics/standings?season=` - League table with W/D/L/GF/GA/GD/Pts
- `GET /analytics/top-scorers?season=&limit=` - Top N scorers
- `GET /analytics/team/{id}/form?last_n=` - Recent form string (W-D-L)
- `GET /analytics/head-to-head?team1_id=&team2_id=` - H2H record
- `GET /analytics/player/{id}/summary` - Aggregated career stats

## Architecture

```
app/
├── main.py           # FastAPI app entry point, middleware, router registration
├── config.py         # Settings via pydantic-settings (.env support)
├── database.py       # SQLAlchemy engine, session factory, Base
├── models/           # SQLAlchemy ORM models (5 models)
├── schemas/          # Pydantic request/response schemas
├── crud/             # Data access layer with generic CRUD base class
├── routers/          # API endpoint definitions (7 routers)
├── auth/             # JWT handling, password hashing, auth dependencies
├── exceptions/       # Custom exception hierarchy + global handlers
└── seed.py           # Database seeding script
```

### Key Design Patterns

1. **Generic CRUD Base**: `CRUDBase[Model, Create, Update]` eliminates boilerplate
2. **Dependency Injection**: FastAPI `Depends()` for DB sessions, auth, admin checks
3. **Layered Architecture**: Models → CRUD → Routers (separation of concerns)
4. **Custom Exceptions**: `SportsAPIException` hierarchy with global handlers
5. **Paginated Responses**: Consistent pagination on all list endpoints

## Testing

The test suite uses isolated in-memory SQLite databases (tables created/dropped per test) to ensure test independence. Run with coverage:

```bash
pytest -v --cov=app --cov-report=term-missing
```
