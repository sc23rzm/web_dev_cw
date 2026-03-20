# Football Statistics API - Full Documentation

## Base URL

```
http://localhost:8000
```

Interactive documentation available at `/docs` (Swagger UI) and `/redoc` (ReDoc).

## Authentication

All write operations require JWT authentication with admin role. Read operations are public.

### Register

```
POST /auth/register
Content-Type: application/json

{
  "username": "newuser",
  "email": "user@example.com",
  "password": "securepass123"
}
```

**Response** (201):
```json
{
  "id": 1,
  "username": "newuser",
  "email": "user@example.com",
  "role": "user",
  "is_active": true,
  "created_at": "2024-10-15T12:00:00",
  "updated_at": "2024-10-15T12:00:00"
}
```

### Login

```
POST /auth/login
Content-Type: application/json

{
  "username": "admin",
  "email": "admin@football.com",
  "password": "admin123"
}
```

**Response** (200):
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer"
}
```

Use the token in subsequent requests:
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIs...
```

---

## Teams

### List Teams

```
GET /teams?page=1&per_page=20&country=England
```

**Query Parameters:**
| Param | Type | Default | Description |
|-------|------|---------|-------------|
| page | int | 1 | Page number |
| per_page | int | 20 | Items per page (max 100) |
| country | string | - | Filter by country |

**Response** (200):
```json
{
  "total": 6,
  "page": 1,
  "per_page": 20,
  "items": [
    {
      "id": 1,
      "name": "Arsenal",
      "short_name": "ARS",
      "city": "London",
      "country": "England",
      "founded_year": 1886,
      "stadium": "Emirates Stadium",
      "logo_url": null,
      "created_at": "2024-10-15T12:00:00",
      "updated_at": "2024-10-15T12:00:00"
    }
  ]
}
```

### Create Team (Admin)

```
POST /teams
Authorization: Bearer <token>
Content-Type: application/json

{
  "name": "Arsenal",
  "short_name": "ARS",
  "city": "London",
  "country": "England",
  "founded_year": 1886,
  "stadium": "Emirates Stadium"
}
```

### Get Team

```
GET /teams/{team_id}
```

### Update Team (Admin)

```
PUT /teams/{team_id}
Authorization: Bearer <token>
Content-Type: application/json

{
  "stadium": "New Stadium"
}
```

### Delete Team (Admin)

```
DELETE /teams/{team_id}
Authorization: Bearer <token>
```

**Response**: 204 No Content

### Get Team's Players

```
GET /teams/{team_id}/players?page=1&per_page=20
```

### Get Team's Matches

```
GET /teams/{team_id}/matches?page=1&per_page=20&season=2024-25
```

---

## Players

### List Players

```
GET /players?page=1&per_page=20&position=FWD&team_id=1
```

**Query Parameters:**
| Param | Type | Description |
|-------|------|-------------|
| position | string | Filter by position (GK, DEF, MID, FWD) |
| team_id | int | Filter by team ID |

### Create Player (Admin)

```
POST /players
Authorization: Bearer <token>
Content-Type: application/json

{
  "name": "Bukayo Saka",
  "date_of_birth": "2001-09-05",
  "nationality": "England",
  "position": "FWD",
  "shirt_number": 7,
  "team_id": 1
}
```

### Get / Update / Delete Player

```
GET    /players/{player_id}
PUT    /players/{player_id}   (Admin, partial update)
DELETE /players/{player_id}   (Admin)
```

---

## Matches

### List Matches

```
GET /matches?page=1&per_page=20&season=2024-25&status=completed
```

### Create Match (Admin)

```
POST /matches
Authorization: Bearer <token>
Content-Type: application/json

{
  "home_team_id": 1,
  "away_team_id": 2,
  "match_date": "2024-10-15T15:00:00",
  "season": "2024-25",
  "matchday": 1,
  "home_score": 2,
  "away_score": 1,
  "status": "completed",
  "venue": "Emirates Stadium",
  "referee": "Michael Oliver",
  "attendance": 60000
}
```

**Validation**: home_team_id and away_team_id must be different.

### Get / Update / Delete Match

```
GET    /matches/{match_id}
PUT    /matches/{match_id}   (Admin, partial update)
DELETE /matches/{match_id}   (Admin)
```

---

## Player Performances

### List Performances

```
GET /performances?page=1&per_page=20&player_id=1&match_id=1
```

### Create Performance (Admin)

```
POST /performances
Authorization: Bearer <token>
Content-Type: application/json

{
  "player_id": 1,
  "match_id": 1,
  "minutes_played": 90,
  "goals": 1,
  "assists": 1,
  "yellow_cards": 0,
  "red_cards": 0,
  "shots_on_target": 3,
  "passes_completed": 42,
  "tackles": 2,
  "saves": 0,
  "rating": 8.5
}
```

### Get / Update / Delete Performance

```
GET    /performances/{performance_id}
PUT    /performances/{performance_id}   (Admin)
DELETE /performances/{performance_id}   (Admin)
```

---

## Analytics

### League Standings

```
GET /analytics/standings?season=2024-25
```

**Response** (200):
```json
[
  {
    "position": 1,
    "team_id": 1,
    "team_name": "Arsenal",
    "played": 10,
    "won": 8,
    "drawn": 1,
    "lost": 1,
    "goals_for": 25,
    "goals_against": 10,
    "goal_difference": 15,
    "points": 25
  }
]
```

### Top Scorers

```
GET /analytics/top-scorers?season=2024-25&limit=10
```

**Response** (200):
```json
[
  {
    "player_id": 1,
    "player_name": "Erling Haaland",
    "team_name": "Manchester City",
    "goals": 15,
    "assists": 3,
    "matches_played": 10
  }
]
```

### Team Form

```
GET /analytics/team/{team_id}/form?last_n=5
```

**Response** (200):
```json
{
  "team_id": 1,
  "team_name": "Arsenal",
  "form": "W-W-D-L-W",
  "matches": [
    {
      "match_id": 30,
      "opponent": "Chelsea",
      "score": "2-1",
      "result": "W",
      "date": "2024-11-20T15:00:00"
    }
  ]
}
```

### Head-to-Head

```
GET /analytics/head-to-head?team1_id=1&team2_id=2
```

**Response** (200):
```json
{
  "team1_id": 1,
  "team1_name": "Arsenal",
  "team2_id": 2,
  "team2_name": "Chelsea",
  "total_matches": 5,
  "team1_wins": 2,
  "team2_wins": 1,
  "draws": 2,
  "team1_goals": 8,
  "team2_goals": 5
}
```

### Player Summary

```
GET /analytics/player/{player_id}/summary
```

**Response** (200):
```json
{
  "player_id": 1,
  "player_name": "Bukayo Saka",
  "team_name": "Arsenal",
  "position": "FWD",
  "total_matches": 10,
  "total_minutes": 850,
  "total_goals": 7,
  "total_assists": 5,
  "total_yellow_cards": 2,
  "total_red_cards": 0,
  "total_shots_on_target": 25,
  "total_passes_completed": 350,
  "total_tackles": 15,
  "total_saves": 0,
  "average_rating": 7.85
}
```

---

## Error Responses

All errors follow a consistent format:

```json
{
  "detail": "Error message here"
}
```

### Status Codes

| Code | Description |
|------|-------------|
| 200 | Success |
| 201 | Created |
| 204 | Deleted (no content) |
| 400 | Bad request (e.g., same home/away team) |
| 401 | Unauthorized (invalid/missing token) |
| 403 | Forbidden (insufficient permissions) |
| 404 | Resource not found |
| 409 | Conflict (duplicate resource) |
| 422 | Validation error (invalid input) |
| 500 | Internal server error |
