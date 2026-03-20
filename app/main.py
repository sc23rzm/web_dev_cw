from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.exceptions.handlers import register_exception_handlers
from app.routers import analytics, auth, matches, performances, players, teams, users

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Football Statistics API",
    description="A comprehensive RESTful API for football (soccer) statistics, "
    "featuring teams, players, matches, performance tracking, and advanced analytics.",
    version="1.0.0",
    contact={"name": "COMP3011 Coursework"},
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register exception handlers
register_exception_handlers(app)

# Register routers
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(teams.router)
app.include_router(players.router)
app.include_router(matches.router)
app.include_router(performances.router)
app.include_router(analytics.router)


@app.get("/", tags=["Root"])
def root():
    """API root endpoint with basic information."""
    return {
        "title": "Football Statistics API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "auth": "/auth",
            "users": "/users",
            "teams": "/teams",
            "players": "/players",
            "matches": "/matches",
            "performances": "/performances",
            "analytics": "/analytics",
        },
    }
