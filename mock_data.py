"""
Hard-coded sample data so the templates render before the backend exists.
Shapes match what each route's docstring in app.py says the template needs.
DELETE THIS FILE once real queries are wired up.
"""

PLAYERS = [
    dict(player_id=1, name="Marcus Johnson", email="marcus.johnson@example.com", gender="Male", position="Midfielder", games_played=4),
    dict(player_id=2, name="Sofia Ramirez", email="sofia.ramirez@example.com", gender="Female", position="Forward", games_played=3),
    dict(player_id=3, name="Daniel Kim", email="daniel.kim@example.com", gender="Male", position="Defender", games_played=5),
    dict(player_id=4, name="Aisha Patel", email="aisha.patel@example.com", gender="Female", position="Goalkeeper", games_played=2),
    dict(player_id=5, name="Liam O'Connor", email="liam.oconnor@example.com", gender="Male", position=None, games_played=3),
    dict(player_id=11, name="Tyler Nguyen", email="tyler.nguyen@example.com", gender="Non-binary", position="Midfielder", games_played=1),
]

VENUES = [
    dict(venue_id=1, name="Riverside Park Field 1", surface="Grass", street="120 River Rd", city="Brooklyn", state="NY", game_count=2),
    dict(venue_id=2, name="Metro Indoor Arena", surface="Turf", street="45 Industrial Ave", city="Queens", state="NY", game_count=2),
    dict(venue_id=5, name="Eastside Futsal Court", surface=None, street="310 E 9th St", city="New York", state="NY", game_count=1),
]

GAMES = [
    dict(game_id=1, game_date="2026-11-07", start_time="10:00:00", status="completed", venue_id=1, venue_name="Riverside Park Field 1", organizer_id=1, organizer_name="Marcus Johnson", red_count=3, blue_count=2),
    dict(game_id=4, game_date="2026-11-28", start_time="17:00:00", status="cancelled", venue_id=1, venue_name="Riverside Park Field 1", organizer_id=2, organizer_name="Sofia Ramirez", red_count=0, blue_count=0),
    dict(game_id=5, game_date="2026-12-12", start_time="10:00:00", status="scheduled", venue_id=2, venue_name="Metro Indoor Arena", organizer_id=1, organizer_name="Marcus Johnson", red_count=2, blue_count=2),
    dict(game_id=7, game_date="2026-12-19", start_time="11:00:00", status="scheduled", venue_id=5, venue_name="Eastside Futsal Court", organizer_id=4, organizer_name="Aisha Patel", red_count=1, blue_count=1),
]

REGISTRATIONS = [
    dict(game_id=1, player_id=1, team="Red", status="registered", signup_time="2026-10-30 03:56:00"),
    dict(game_id=1, player_id=5, team="Blue", status="registered", signup_time="2026-10-28 03:57:00"),
    dict(game_id=1, player_id=3, team="Red", status="registered", signup_time="2026-11-01 03:51:00"),
    dict(game_id=1, player_id=4, team="Blue", status="registered", signup_time="2026-11-02 09:25:00"),
    dict(game_id=1, player_id=2, team="Red", status="registered", signup_time="2026-11-03 01:08:00"),
    dict(game_id=5, player_id=1, team="Red", status="registered", signup_time="2026-12-01 10:00:00"),
    dict(game_id=5, player_id=2, team="Blue", status="registered", signup_time="2026-12-01 11:00:00"),
    dict(game_id=5, player_id=3, team="Red", status="registered", signup_time="2026-12-02 12:00:00"),
    dict(game_id=5, player_id=11, team="Blue", status="registered", signup_time="2026-12-03 09:30:00"),
    dict(game_id=5, player_id=5, team="Blue", status="waitlisted", signup_time="2026-12-04 08:15:00"),
    dict(game_id=7, player_id=4, team="Red", status="registered", signup_time="2026-12-05 14:00:00"),
    dict(game_id=7, player_id=3, team="Blue", status="registered", signup_time="2026-12-06 16:45:00"),
]


def find(rows, key, value):
    return next((r for r in rows if r[key] == value), None)


def game_roster(game_id):
    out = []
    for r in REGISTRATIONS:
        if r["game_id"] == game_id:
            p = find(PLAYERS, "player_id", r["player_id"])
            out.append(dict(r, player_name=p["name"], position=p["position"]))
    return out


def player_history(player_id):
    out = []
    for r in REGISTRATIONS:
        if r["player_id"] == player_id:
            g = find(GAMES, "game_id", r["game_id"])
            out.append(dict(r, game_date=g["game_date"], start_time=g["start_time"],
                            venue_name=g["venue_name"], game_status=g["status"]))
    return out
