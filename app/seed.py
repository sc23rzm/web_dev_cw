"""Database seeding script. Run with: python -m app.seed"""

import random
from datetime import date, datetime

from app.auth.password import hash_password
from app.database import Base, SessionLocal, engine
from app.models.match import Match
from app.models.player import Player
from app.models.player_performance import PlayerPerformance
from app.models.team import Team
from app.models.user import User


def seed():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        # --- Users ---
        admin = User(
            username="admin",
            email="admin@football.com",
            hashed_password=hash_password("admin123"),
            role="admin",
        )
        viewer = User(
            username="viewer",
            email="viewer@football.com",
            hashed_password=hash_password("viewer123"),
            role="user",
        )
        db.add_all([admin, viewer])
        db.flush()

        # --- Teams ---
        teams_data = [
            ("Arsenal", "ARS", "London", 1886, "Emirates Stadium"),
            ("Chelsea", "CHE", "London", 1905, "Stamford Bridge"),
            ("Liverpool", "LIV", "Liverpool", 1892, "Anfield"),
            ("Manchester City", "MCI", "Manchester", 1880, "Etihad Stadium"),
            ("Manchester United", "MUN", "Manchester", 1878, "Old Trafford"),
            ("Tottenham Hotspur", "TOT", "London", 1882, "Tottenham Hotspur Stadium"),
        ]
        teams = []
        for name, short, city, year, stadium in teams_data:
            t = Team(
                name=name,
                short_name=short,
                city=city,
                country="England",
                founded_year=year,
                stadium=stadium,
            )
            teams.append(t)
        db.add_all(teams)
        db.flush()

        # --- Players ---
        players_data = [
            # Arsenal (team index 0)
            ("Bukayo Saka", date(2001, 9, 5), "England", "FWD", 7, 0),
            ("Martin Odegaard", date(1998, 12, 17), "Norway", "MID", 8, 0),
            ("William Saliba", date(2001, 3, 24), "France", "DEF", 2, 0),
            ("Aaron Ramsdale", date(1998, 5, 14), "England", "GK", 1, 0),
            ("Gabriel Jesus", date(1997, 4, 3), "Brazil", "FWD", 9, 0),
            ("Declan Rice", date(1999, 1, 14), "England", "MID", 41, 0),
            ("Ben White", date(1997, 10, 8), "England", "DEF", 4, 0),
            # Chelsea (team index 1)
            ("Cole Palmer", date(2002, 5, 6), "England", "MID", 20, 1),
            ("Nicolas Jackson", date(2001, 6, 20), "Senegal", "FWD", 15, 1),
            ("Moises Caicedo", date(2001, 11, 2), "Ecuador", "MID", 25, 1),
            ("Robert Sanchez", date(1997, 11, 18), "Spain", "GK", 1, 1),
            ("Reece James", date(1999, 12, 8), "England", "DEF", 24, 1),
            ("Enzo Fernandez", date(2001, 1, 17), "Argentina", "MID", 8, 1),
            # Liverpool (team index 2)
            ("Mohamed Salah", date(1992, 6, 15), "Egypt", "FWD", 11, 2),
            ("Virgil van Dijk", date(1991, 7, 8), "Netherlands", "DEF", 4, 2),
            ("Alisson Becker", date(1992, 10, 2), "Brazil", "GK", 1, 2),
            ("Trent Alexander-Arnold", date(1998, 10, 7), "England", "DEF", 66, 2),
            ("Luis Diaz", date(1997, 1, 13), "Colombia", "FWD", 7, 2),
            ("Alexis Mac Allister", date(1998, 12, 24), "Argentina", "MID", 10, 2),
            ("Darwin Nunez", date(1999, 6, 24), "Uruguay", "FWD", 9, 2),
            # Manchester City (team index 3)
            ("Erling Haaland", date(2000, 7, 21), "Norway", "FWD", 9, 3),
            ("Kevin De Bruyne", date(1991, 6, 28), "Belgium", "MID", 17, 3),
            ("Phil Foden", date(2000, 5, 28), "England", "MID", 47, 3),
            ("Ederson", date(1993, 8, 17), "Brazil", "GK", 31, 3),
            ("Ruben Dias", date(1997, 5, 14), "Portugal", "DEF", 3, 3),
            ("Bernardo Silva", date(1994, 8, 10), "Portugal", "MID", 20, 3),
            ("Jack Grealish", date(1995, 9, 10), "England", "FWD", 10, 3),
            # Manchester United (team index 4)
            ("Marcus Rashford", date(1997, 10, 31), "England", "FWD", 10, 4),
            ("Bruno Fernandes", date(1994, 9, 8), "Portugal", "MID", 8, 4),
            ("Casemiro", date(1992, 2, 23), "Brazil", "MID", 18, 4),
            ("Andre Onana", date(1996, 4, 2), "Cameroon", "GK", 24, 4),
            ("Lisandro Martinez", date(1998, 1, 18), "Argentina", "DEF", 6, 4),
            ("Alejandro Garnacho", date(2004, 7, 1), "Argentina", "FWD", 17, 4),
            # Tottenham (team index 5)
            ("Son Heung-min", date(1992, 7, 8), "South Korea", "FWD", 7, 5),
            ("James Maddison", date(1996, 11, 23), "England", "MID", 10, 5),
            ("Guglielmo Vicario", date(1996, 10, 7), "Italy", "GK", 13, 5),
            ("Cristian Romero", date(1998, 4, 27), "Argentina", "DEF", 17, 5),
            ("Richarlison", date(1997, 5, 10), "Brazil", "FWD", 9, 5),
            ("Dejan Kulusevski", date(2000, 4, 25), "Sweden", "MID", 21, 5),
        ]
        players = []
        for name, dob, nat, pos, shirt, team_idx in players_data:
            p = Player(
                name=name,
                date_of_birth=dob,
                nationality=nat,
                position=pos,
                shirt_number=shirt,
                team_id=teams[team_idx].id,
            )
            players.append(p)
        db.add_all(players)
        db.flush()

        # --- Matches (round-robin: each pair plays home & away = 30 matches) ---
        random.seed(42)
        matches = []
        matchday = 0
        for i in range(6):
            for j in range(6):
                if i == j:
                    continue
                matchday += 1
                hs = random.randint(0, 4)
                aws = random.randint(0, 3)
                m = Match(
                    home_team_id=teams[i].id,
                    away_team_id=teams[j].id,
                    match_date=datetime(2024, 9, 1 + (matchday % 28), 15, 0),
                    season="2024-25",
                    matchday=matchday,
                    home_score=hs,
                    away_score=aws,
                    status="completed",
                    venue=teams[i].stadium,
                    referee=random.choice([
                        "Michael Oliver", "Anthony Taylor", "Paul Tierney",
                        "Simon Hooper", "Craig Pawson",
                    ]),
                    attendance=random.randint(30000, 62000),
                )
                matches.append(m)
        db.add_all(matches)
        db.flush()

        # --- Player Performances ---
        performances = []
        for match in matches:
            home_players = [p for p in players if p.team_id == match.home_team_id]
            away_players = [p for p in players if p.team_id == match.away_team_id]

            for p in home_players + away_players:
                is_gk = p.position == "GK"
                perf = PlayerPerformance(
                    player_id=p.id,
                    match_id=match.id,
                    minutes_played=random.choice([90, 90, 90, 75, 60, 45]),
                    goals=random.choices([0, 0, 0, 0, 1, 1, 2], weights=[40, 20, 15, 10, 8, 5, 2])[0] if not is_gk else 0,
                    assists=random.choices([0, 0, 0, 1, 1, 2], weights=[40, 20, 15, 12, 8, 5])[0],
                    yellow_cards=random.choices([0, 0, 0, 1], weights=[70, 15, 10, 5])[0],
                    red_cards=random.choices([0, 0, 0, 0, 1], weights=[90, 5, 3, 1, 1])[0],
                    shots_on_target=random.randint(0, 4) if not is_gk else 0,
                    passes_completed=random.randint(15, 70),
                    tackles=random.randint(0, 6),
                    saves=random.randint(2, 8) if is_gk else 0,
                    rating=round(random.uniform(5.5, 9.5), 1),
                )
                performances.append(perf)
        db.add_all(performances)
        db.commit()

        print(f"Seeded: {len([admin, viewer])} users, {len(teams)} teams, "
              f"{len(players)} players, {len(matches)} matches, "
              f"{len(performances)} performances")

    finally:
        db.close()


if __name__ == "__main__":
    seed()
