"""
Pickup Soccer - Flask front end.

Every route below is a STUB. The templates are finished; each route only
needs the data described in its docstring. Wherever you see `# TODO (SQL)`
replace the mock data / no-op with your own query against soccer.db.

Mock data lives in mock_data.py so the UI renders before the backend exists.
Delete that import once your queries are wired up.
"""
from flask import (Flask, render_template, request, redirect, url_for, flash,
                   abort, session, g)

#import mock_data as mock  # TODO: remove once real queries are in place
import os, sqlite3

app = Flask(__name__)
app.secret_key = "dev"  # needed for flash() messages

DATABASE = os.path.join(app.root_path, "soccer.db")

    

# Allowed values used to build dropdowns in the forms.
POSITIONS = ["Goalkeeper", "Defender", "Midfielder", "Forward"]
GENDERS = ["Male", "Female", "Non-binary"]
SURFACES = ["Grass", "Turf", "Indoor", "Futsal"]
GAME_STATUSES = ["scheduled", "completed", "cancelled"]
TEAMS = ["Red", "Blue"]
REG_STATUSES = ["registered", "waitlisted", "cancelled"]


@app.context_processor
def inject_choices():
    return dict(
        POSITIONS=POSITIONS, GENDERS=GENDERS, SURFACES=SURFACES,
        GAME_STATUSES=GAME_STATUSES, TEAMS=TEAMS, REG_STATUSES=REG_STATUSES,
        me=g.get("me"),
    )

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(e):
    db = g.pop("db", None)
    if db is not None:
        db.close()
    
    
def query(sql, params = (), one = False):
    """Select query return list of nodes"""
    
    rows = get_db().execute(sql, params).fetchall()
    if one:
        if rows:
            return rows[0]
        else:
            return None
    return rows

def execute(sql, params=()):
    """Insert, Update, Delete"""
    db = get_db()
    cursor = db.execute(sql, params)
    db.commit()
    return cursor

def blank_to_none(value):
    """Convert empty values to NULL"""
    if value:
        return value.strip()
    else:
        return None
    


#Game selection  and other shared queries

GAME_SELECT = """SELECT g.game_id, g.game_date, g.start_time, g.status, g.venue_id,
       v.name AS venue_name, g.organizer_id, p.name AS organizer_name,
       (SELECT COUNT(*) FROM registration r
         WHERE r.game_id = g.game_id AND r.team = 'Red'  AND r.status = 'registered') AS red_count,
       (SELECT COUNT(*) FROM registration r
         WHERE r.game_id = g.game_id AND r.team = 'Blue' AND r.status = 'registered') AS blue_count
FROM game g
LEFT JOIN venue  v ON v.venue_id  = g.venue_id
LEFT JOIN player p ON p.player_id = g.organizer_id"""

PLAYER_BY_ID = "SELECT * FROM player where player_id = ?"

#player's games played

PLAYER_HISTORY = """
    SELECT r.game_id, gm.game_date, gm.start_time, v.name AS venue_name,
           gm.status AS game_status, r.team, r.status, r.signup_time
    FROM registration r
    JOIN game gm      ON gm.game_id = r.game_id
    LEFT JOIN venue v ON v.venue_id = gm.venue_id
    WHERE r.player_id = ?
    ORDER BY gm.game_date DESC, gm.start_time DESC
"""

def get_player(player_id):
    player = query(PLAYER_BY_ID, (player_id,), one=True)
    if player is None:
        abort(404)
    
    return player

def player_form_values():
    f = request.form
    return (f['name'].strip(), f["email"].strip(), f.get("gender"), blank_to_none(f.get("position")))


@app.before_request
def load_me():
    """Needs: the player row for session['me'] (or None)."""
    g.me = None
    if "me" in session:
        g.me = query(PLAYER_BY_ID, (session["me"],), one=True)
        
        if g.me is None:          # player was deleted
            session.pop("me")


@app.route("/me")
def me():
    if g.me is None:
        players = query("SELECT player_id, name. email FROM player ORDER BY name")
        return render_template("me/start.html", players = players)
    my_games = query(PLAYER_HISTORY, (g.me["player_id"],))
    my_games = mock.player_history(g.me["player_id"])
    return render_template("me/profile.html", my_games=my_games)


@app.route("/me/create", methods=["POST"])
def me_create():
    cursor = execute(
        "INSERT INTO player (name, email, gender, position) VALUES (?, ?, ?, ?)",
        player_form_values(),
    )
    session["me"] = cursor.lastrowid        #player_id
    flash(f"Welcome, {request.form['name']}! Your profile is ready.", "success")
    return redirect(url_for("me"))




@app.route("/me/select", methods=["POST"])
def me_select():
    session["me"] = int(request.form["player_id"])
    flash("Signed in.", "success")
    return redirect(request.form.get("next") or url_for("me"))


@app.route("/me/update", methods=["POST"])
def me_update():
    """Update player info"""
    if g.me is None:
        return redirect(url_for("me"))
    execute("UPDATE player SET name = ?, email = ?, gender = ?, position = ? WHERE player_id = ?",
        player_form_values() + (g.me["player_id"],),)
    
    flash("Your profile was updated.", "success")
    return redirect(url_for("me"))


@app.route("/me/signout", methods=["POST"])
def me_signout():
    session.pop("me", None)
    flash("Signed out.", "success")
    return redirect(url_for("index"))


# ---------------------------------------------------------------- dashboard
@app.route("/")
def index():
    """Needs: upcoming_games (scheduled games, soonest first, same shape as
    games_list), and stats dict {players, venues, upcoming, registrations}."""
    # TODO (SQL)
    upcoming = [g for g in mock.GAMES if g["status"] == "scheduled"]
    stats = dict(players=len(mock.PLAYERS), venues=len(mock.VENUES),
                 upcoming=len(upcoming), registrations=len(mock.REGISTRATIONS))
    return render_template("index.html", upcoming_games=upcoming, stats=stats)


# players routes
@app.route("/players")
def players_list():
    q = request.args.get("q", "").strip()
    sql = """
        SELECT p.player_id, p.name, p.email, p.gender, p.position,
               COUNT(r.game_id) AS games_played
        FROM player p
        LEFT JOIN registration r
               ON r.player_id = p.player_id AND r.status = 'registered'
    """
    params = []
    if q:
        sql += " WHERE p.name LIKE ?"
        params.append(f"%{q}%")
    sql += " GROUP BY p.player_id ORDER BY p.name"
    return render_template("players/list.html", players=query(sql, params), q=q)


@app.route("/players/new")
def players_new():
    return render_template("players/form.html", player=None)


@app.route("/players", methods=["POST"])
def players_create():
    execute(
        "INSERT INTO player (name, email, gender, position) VALUES (?, ?, ?, ?)",
        player_form_values(),
    )
    flash(f"Player '{request.form['name']}' created.", "success")
    return redirect(url_for("players_list"))


@app.route("/players/<int:player_id>")
def players_detail(player_id):
    player = get_player_or_404(player_id)
    history = query(PLAYER_HISTORY, (player_id,))
    return render_template("players/detail.html", player=player, history=history)


@app.route("/players/<int:player_id>/edit")
def players_edit(player_id):
    return render_template("players/form.html", player=get_player_or_404(player_id))


@app.route("/players/<int:player_id>/update", methods=["POST"])
def players_update(player_id):
    execute(
        "UPDATE player SET name = ?, email = ?, gender = ?, position = ? WHERE player_id = ?",
        player_form_values() + (player_id,),
    )
    flash("Player updated.", "success")
    return redirect(url_for("players_detail", player_id=player_id))


@app.route("/players/<int:player_id>/delete", methods=["POST"])
def players_delete(player_id):
    # A game must have an organizer (organizer_id is NOT NULL), so block the delete.
    organized = query("SELECT COUNT(*) AS n FROM game WHERE organizer_id = ?",
                      (player_id,), one=True)["n"]
    if organized:
        flash(f"Can't delete: this player organizes {organized} game(s). "
              "Change the organizer or delete those games first.", "error")
        return redirect(url_for("players_detail", player_id=player_id))

    db = get_db()
    db.execute("DELETE FROM registration WHERE player_id = ?", (player_id,))
    db.execute("DELETE FROM player WHERE player_id = ?", (player_id,))
    db.commit()
    if session.get("me") == player_id:
        session.pop("me")
    flash("Player deleted.", "success")
    return redirect(url_for("players_list"))


#  venues
def get_venue(venue_id):
    venue = query("SELECT * FROM venue WHERE venue_id = ?", (venue_id,), one=True)
    if venue is None:
        abort(404)
    return venue


def venue_form_values():
    """(name, surface, street, city, state) from the form."""
    f = request.form
    return (f["name"].strip(), blank_to_none(f.get("surface")),
            f["street"].strip(), f["city"].strip(), f["state"].strip().upper())
    
    
@app.route("/venues")
def venues_list():
    venues = query("""
        SELECT v.venue_id, v.name, v.surface, v.street, v.city, v.state,
               COUNT(gm.game_id) AS game_count
        FROM venue v
        LEFT JOIN game gm ON gm.venue_id = v.venue_id
        GROUP BY v.venue_id
        ORDER BY v.name
    """)
    return render_template("venues/list.html", venues=venues)


@app.route("/venues/new")
def venues_new():
    return render_template("venues/form.html", venue=None)


@app.route("/venues", methods=["POST"])
def venues_create():
    execute(
        "INSERT INTO venue (name, surface, street, city, state) VALUES (?, ?, ?, ?, ?)",
        venue_form_values(),
    )
    flash(f"Venue '{request.form['name']}' created.", "success")
    return redirect(url_for("venues_list"))


@app.route("/venues/<int:venue_id>")
def venues_detail(venue_id):
    venue = get_venue(venue_id)
    games = query(GAME_SELECT + " WHERE gm.venue_id = ? ORDER BY gm.game_date DESC",
                  (venue_id,))
    return render_template("venues/detail.html", venue=venue, games=games)


@app.route("/venues/<int:venue_id>/edit")
def venues_edit(venue_id):
    return render_template("venues/form.html", venue=get_venue(venue_id))


@app.route("/venues/<int:venue_id>/update", methods=["POST"])
def venues_update(venue_id):
    execute(
        "UPDATE venue SET name = ?, surface = ?, street = ?, city = ?, state = ? "
        "WHERE venue_id = ?",
        venue_form_values() + (venue_id,),
    )
    flash("Venue updated.", "success")
    return redirect(url_for("venues_detail", venue_id=venue_id))

@app.route("/venues/<int:venue_id>/delete", methods=["POST"])
def venues_delete(venue_id):
    
    used = query("SELECT COUNT(*) AS n FROM game WHERE venue_id = ?",
                 (venue_id,), one=True)["n"]
    if used:
        flash(f"Can't delete: {used} game(s) are hosted at this venue.", "error")
        return redirect(url_for("venues_detail", venue_id=venue_id))
    execute("DELETE FROM venue WHERE venue_id = ?", (venue_id,))
    flash("Venue deleted.", "success")
    return redirect(url_for("venues_list"))

# ---------------------------------------------------------------- games
@app.route("/games")
def games_list():
    """Needs: games -> list of {game_id, game_date, start_time, status, venue_id,
    venue_name, organizer_id, organizer_name, red_count, blue_count}.
    Optional ?status= filter."""
    status = request.args.get("status", "")
    # TODO (SQL)
    games = [g for g in mock.GAMES if not status or g["status"] == status]
    return render_template("games/list.html", games=games, status=status)


@app.route("/games/new")
def games_new():
    """Needs: venues and players for the dropdowns."""
    # TODO (SQL)
    return render_template("games/form.html", game=None,
                           venues=mock.VENUES, players=mock.PLAYERS)


@app.route("/games", methods=["POST"])
def games_create():
    """Form fields: game_date, start_time, venue_id, organizer_id, status."""
    # TODO (SQL)
    flash("Game created.", "success")
    return redirect(url_for("games_list"))


@app.route("/games/<int:game_id>")
def games_detail(game_id):
    """Needs: game (games_list shape), registrations -> list of {player_id,
    player_name, position, team, status, signup_time}, and players (everyone
    NOT yet registered, for the register dropdown)."""
    # TODO (SQL)
    game = mock.find(mock.GAMES, "game_id", game_id) or abort(404)
    regs = mock.game_roster(game_id)
    taken = {r["player_id"] for r in regs}
    available = [p for p in mock.PLAYERS if p["player_id"] not in taken]
    return render_template("games/detail.html", game=game,
                           registrations=regs, players=available)


@app.route("/games/<int:game_id>/edit")
def games_edit(game_id):
    # TODO (SQL)
    game = mock.find(mock.GAMES, "game_id", game_id) or abort(404)
    return render_template("games/form.html", game=game,
                           venues=mock.VENUES, players=mock.PLAYERS)


@app.route("/games/<int:game_id>/update", methods=["POST"])
def games_update(game_id):
    # TODO (SQL)
    flash("Game updated.", "success")
    return redirect(url_for("games_detail", game_id=game_id))


@app.route("/games/<int:game_id>/delete", methods=["POST"])
def games_delete(game_id):
    # TODO (SQL): also handle this game's registrations
    flash("Game deleted.", "success")
    return redirect(url_for("games_list"))


# ---------------------------------------------------------------- registrations
@app.route("/games/<int:game_id>/register", methods=["POST"])
def registration_create(game_id):
    """Form fields: player_id, team, status. signup_time = now."""
    # TODO (SQL)
    flash("Player registered.", "success")
    return redirect(url_for("games_detail", game_id=game_id))


@app.route("/games/<int:game_id>/registrations/<int:player_id>/update", methods=["POST"])
def registration_update(game_id, player_id):
    """Form fields: team, status."""
    # TODO (SQL)
    flash("Registration updated.", "success")
    return redirect(request.form.get("next") or url_for("games_detail", game_id=game_id))


@app.route("/games/<int:game_id>/registrations/<int:player_id>/delete", methods=["POST"])
def registration_delete(game_id, player_id):
    # TODO (SQL)
    flash("Player unregistered.", "success")
    return redirect(request.form.get("next") or url_for("games_detail", game_id=game_id))


# ---------------------------------------------------------------- player search
SEARCH_FIELDS = {
    # key: (label, input type, operators)
    "name":         ("Name",                "text",   ["contains", "equals", "starts with"]),
    "email":        ("Email",               "text",   ["contains", "equals", "ends with"]),
    "gender":       ("Gender",              "gender", ["is", "is not"]),
    "position":     ("Position",            "position", ["is", "is not", "is empty"]),
    "games_played": ("Games played",        "number", ["=", ">", ">=", "<", "<="]),
    "team":         ("Has played on team",  "team",   ["is"]),
    "reg_status":   ("Registration status", "reg_status", ["is"]),
    "venue":        ("Has played at venue", "venue",  ["is"]),
    "game":         ("Registered for game", "game",   ["is", "is not"]),
}
SORT_FIELDS = {"name": "Name", "games_played": "Games played",
               "position": "Position", "player_id": "Player ID"}


@app.route("/search")
def search():
    """Query builder. Request args (all lists are parallel, one per condition row):
        field[] , op[] , value[]   -> the user's conditions
        match   -> 'all' (AND) | 'any' (OR)
        sort, order ('asc'|'desc'), limit
    Needs: results (players_list shape) and optionally sql_preview (the
    generated query string, shown to the user - great for a DB class demo).
    """
    conditions = list(zip(request.args.getlist("field[]"),
                          request.args.getlist("op[]"),
                          request.args.getlist("value[]")))
    searched = "match" in request.args
    # TODO (SQL): build a parameterized query from `conditions`
    results = mock.PLAYERS if searched else []
    sql_preview = None
    return render_template(
        "search.html", fields=SEARCH_FIELDS, sort_fields=SORT_FIELDS,
        conditions=conditions, searched=searched, results=results,
        sql_preview=sql_preview, venues=mock.VENUES, games=mock.GAMES,
        args=request.args,
    )


@app.errorhandler(404)
def not_found(e):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=True)
