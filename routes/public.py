"""routes/public.py — Main public-facing pages: home, games, teams, players."""

import json
import random
from collections import defaultdict
from datetime import date

from flask import Blueprint, render_template, request, redirect, session
from helpers import (
    get_db, get_user_id, get_user_favorites,
    get_stat_labels, make_embed_url, blob_to_src
)

public_bp = Blueprint("public", __name__)


# ================= HOME =================

@public_bp.route("/")
def home():
    if "user" not in session:
        return redirect("/login")

    db = get_db()
    cursor = db.cursor()

    cursor.execute("SELECT game_id, game_name, genre, (game_logo IS NOT NULL) AS logo FROM game")
    games = cursor.fetchall()

    cursor.execute("SELECT team_id, team_name, short_name, brand_color, (logo IS NOT NULL) AS logo FROM team")
    teams_data = cursor.fetchall()

    cursor.execute("""
        SELECT tournament.tournament_id, tournament.name, tournament.date,
               (tournament.background_image IS NOT NULL) AS bg_image, game.game_name
        FROM tournament
        JOIN game ON tournament.game_id = game.game_id
    """)
    tournaments = cursor.fetchall()

    cursor.execute("""
        SELECT player.player_id, player.nickname, (player.image IS NOT NULL) AS image,
               team.team_name, game.game_name
        FROM player
        LEFT JOIN team ON player.team_id = team.team_id
        LEFT JOIN game ON player.game_id = game.game_id
    """)
    players_all = cursor.fetchall()

    cursor.execute("""
        SELECT m.*,
               t1.team_name AS team1_name, (t1.logo IS NOT NULL) AS team1_logo, t1.brand_color AS team1_color,
               t2.team_name AS team2_name, (t2.logo IS NOT NULL) AS team2_logo, t2.brand_color AS team2_color,
               trn.name AS tournament_name
        FROM "match" m
        LEFT JOIN team t1 ON m.team1_id = t1.team_id
        LEFT JOIN team t2 ON m.team2_id = t2.team_id
        LEFT JOIN tournament trn ON m.tournament_id = trn.tournament_id
        WHERE m.match_date >= CURRENT_DATE
        ORDER BY m.match_date ASC, m.match_time ASC
        LIMIT 10
    """)
    matches = cursor.fetchall()

    if not matches:
        cursor.execute("""
            SELECT m.*,
                   t1.team_name AS team1_name, (t1.logo IS NOT NULL) AS team1_logo, t1.brand_color AS team1_color,
                   t2.team_name AS team2_name, (t2.logo IS NOT NULL) AS team2_logo, t2.brand_color AS team2_color,
                   trn.name AS tournament_name
            FROM "match" m
            LEFT JOIN team t1 ON m.team1_id = t1.team_id
            LEFT JOIN team t2 ON m.team2_id = t2.team_id
            LEFT JOIN tournament trn ON m.tournament_id = trn.tournament_id
            WHERE m.match_date < CURRENT_DATE
            ORDER BY m.match_date DESC, m.match_time DESC
            LIMIT 10
        """)
        matches = cursor.fetchall()

    for m in matches:
        m["team1_logo"] = bool(m.get("team1_logo"))
        m["team2_logo"] = bool(m.get("team2_logo"))
        m["highlight_gif"] = m.get("highlight_gif")
        t = m.get("match_time")
        if t is not None and hasattr(t, "total_seconds"):
            secs = int(t.total_seconds())
            m["match_time"] = f"{secs // 3600:02d}:{(secs % 3600) // 60:02d}"

    user_id = get_user_id(cursor, session["user"])
    favs = get_user_favorites(cursor, user_id) if user_id else {"team": set(), "player": set(), "game": set()}

    cursor.execute("SELECT (avatar IS NOT NULL) AS has_avatar FROM users WHERE username=%s", (session["user"],))
    user_row = cursor.fetchone()
    user_avatar = bool(user_row and user_row.get("has_avatar"))

    db.close()

    return render_template("index.html",
        games=games,
        teams=teams_data,
        tournaments=tournaments,
        players_all=players_all,
        matches=matches,
        favs=favs,
        user_avatar=user_avatar,
    )


# ================= GAMES LIST =================

@public_bp.route("/games")
def games_list():
    if "user" not in session:
        return redirect("/login")

    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT game_id, game_name, genre, description, video_url, (game_logo IS NOT NULL) AS game_logo FROM game")
    games = cursor.fetchall()

    for g in games:
        g["logo"] = bool(g.get("game_logo"))
        g.pop("game_logo", None)

    user_id = get_user_id(cursor, session["user"])
    favs = get_user_favorites(cursor, user_id) if user_id else {"team": set(), "player": set(), "game": set()}

    db.close()
    return render_template("games.html", games=games, favs=favs)


# ================= GAME DETAIL =================

@public_bp.route("/game/<int:id>")
def game_detail(id):
    if "user" not in session:
        return redirect("/login")

    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "SELECT game_id, game_name, genre, description, video_url, (game_logo IS NOT NULL) AS game_logo FROM game WHERE game_id=%s",
        (id,)
    )
    game = cursor.fetchone()

    if not game:
        db.close()
        return "Game not found", 404

    game["logo"] = bool(game.get("game_logo"))
    game.pop("game_logo", None)
    game["video_url"] = make_embed_url(game.get("video_url"))

    cursor.execute(
        "SELECT tournament_id, name, location, date, (background_image IS NOT NULL) AS background_image, game_id FROM tournament WHERE game_id=%s ORDER BY date DESC",
        (id,)
    )
    game_tournaments = cursor.fetchall()
    for t in game_tournaments:
        t["bg_image"] = bool(t.get("background_image"))
        t.pop("background_image", None)

    cursor.execute("""
        SELECT team.team_id, team.team_name, team.short_name, team.logo,
               team.brand_color, tt.tournament_id, tr.name AS tournament_name,
               COUNT(DISTINCT player.player_id) as player_count
        FROM team
        JOIN team_tournament tt ON tt.team_id = team.team_id
        JOIN tournament tr ON tr.tournament_id = tt.tournament_id
        LEFT JOIN player ON player.team_id = team.team_id AND player.game_id = %s
        WHERE tr.game_id = %s
        GROUP BY team.team_id, team.team_name, team.short_name, team.logo,
                 team.brand_color, tt.tournament_id, tr.name
        ORDER BY tr.name, team.team_name
    """, (id, id))
    game_teams = cursor.fetchall()
    for t in game_teams:
        t["logo"] = bool(t.get("logo"))

    cursor.execute("""
        SELECT player.*, team.team_name, tt.tournament_id
        FROM player
        LEFT JOIN team ON player.team_id = team.team_id
        LEFT JOIN team_tournament tt ON tt.team_id = team.team_id
        WHERE player.game_id = %s
    """, (id,))
    game_players = cursor.fetchall()
    for p in game_players:
        p["image"] = bool(p.get("image"))

    cursor.execute("""
        SELECT m.*, t1.team_name AS team1_name, t2.team_name AS team2_name,
               tr.name AS tournament_name
        FROM "match" m
        LEFT JOIN team t1 ON m.team1_id = t1.team_id
        LEFT JOIN team t2 ON m.team2_id = t2.team_id
        LEFT JOIN tournament tr ON m.tournament_id = tr.tournament_id
        WHERE tr.game_id = %s
        ORDER BY m.match_date DESC, m.match_time DESC
        LIMIT 10
    """, (id,))
    game_matches = cursor.fetchall()

    # Daily Spotlight
    excluded_roles = {'coach', 'analyst', 'manager', 'caster', 'host', 'observer'}
    cursor.execute("""
        SELECT p.player_id, p.nickname, p.role, p.image, t.team_name
        FROM player p
        LEFT JOIN team t ON p.team_id = t.team_id
        WHERE p.game_id = %s AND p.role IS NOT NULL AND p.role != ''
    """, (id,))
    all_role_players = cursor.fetchall()

    role_map = defaultdict(list)
    for pl in all_role_players:
        role_lower = (pl.get('role') or '').strip().lower()
        if role_lower not in excluded_roles and role_lower != '':
            role_map[role_lower].append(pl)

    daily_seed = int(date.today().strftime("%Y%m%d")) + id
    rng = random.Random(daily_seed)
    top_players = []
    for role, players in role_map.items():
        chosen = rng.choice(players)
        chosen["image"] = bool(chosen.get("image"))
        chosen["role"] = role.upper() # Standardize role name
        top_players.append(chosen)
    top_players.sort(key=lambda x: x.get("role") or "")

    # Game Characters & Skills
    cursor.execute("""
        SELECT character_id, name, role, skill, image, video_url,
               (video IS NOT NULL OR video_url IS NOT NULL) AS has_video
        FROM game_character WHERE game_id = %s ORDER BY name
    """, (id,))
    game_characters = cursor.fetchall()

    if game_characters:
        char_ids = tuple([ch["character_id"] for ch in game_characters])
        format_strings = ','.join(['%s'] * len(char_ids))
        cursor.execute(f"""
            SELECT skill_id, character_id, skill_key, name, description, image
            FROM character_skill WHERE character_id IN ({format_strings})
            ORDER BY character_id, skill_id
        """, char_ids)
        all_skills = cursor.fetchall()

        skills_by_char = {}
        for sk in all_skills:
            sk["image"] = bool(sk.get("image"))
            cid = sk["character_id"]
            if cid not in skills_by_char:
                skills_by_char[cid] = []
            skills_by_char[cid].append(sk)

        for ch in game_characters:
            ch["image"] = bool(ch.get("image"))
            ch["skills"] = skills_by_char.get(ch["character_id"], [])

    user_id = get_user_id(cursor, session["user"])
    is_fav = False
    if user_id:
        cursor.execute(
            "SELECT 1 FROM favorite WHERE user_id=%s AND item_type='game' AND item_id=%s",
            (user_id, id)
        )
        is_fav = cursor.fetchone() is not None
    db.close()

    return render_template("game_detail.html",
        game=game,
        is_fav=is_fav,
        game_tournaments=game_tournaments,
        game_teams=game_teams,
        game_players=game_players,
        game_matches=game_matches,
        total_prize=0,
        top_players=top_players,
        game_characters=game_characters,
        is_admin=session.get("role") == "admin",
    )


# ================= TEAMS =================

@public_bp.route("/teams")
def teams():
    if "user" not in session:
        return redirect("/login")

    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "SELECT team_id, team_name, short_name, description, founded_year, brand_color, instagram, youtube, achievements, stat1, stat2, stat3, stat4, stat5, stat6, (logo IS NOT NULL) AS logo FROM team ORDER BY team_name ASC"
    )
    teams_data = cursor.fetchall()
    db.close()

    for t in teams_data:
        t["logo"] = bool(t.get("logo"))

    if teams_data:
        daily_index = int(date.today().strftime("%Y%m%d")) % len(teams_data)
        featured = teams_data[daily_index]
        others = [t for t in teams_data if t["team_id"] != featured["team_id"]]
        teams_ordered = [featured] + others
    else:
        teams_ordered = teams_data

    return render_template("teams.html", teams=teams_ordered)


# ================= TEAM DETAIL =================

@public_bp.route("/team/<int:id>")
def team_detail(id):
    if "user" not in session:
        return redirect("/login")

    db = get_db()
    cursor = db.cursor()

    cursor.execute(
        "SELECT team_id, team_name, short_name, description, founded_year, brand_color, instagram, youtube, achievements, stat1, stat2, stat3, stat4, stat5, stat6, (logo IS NOT NULL) AS logo FROM team WHERE team_id=%s",
        (id,)
    )
    team = cursor.fetchone()

    if not team:
        db.close()
        return "Team not found", 404

    cursor.execute("""
        SELECT player.*, game.game_name
        FROM player
        LEFT JOIN game ON player.game_id = game.game_id
        WHERE player.team_id=%s
        ORDER BY player.player_id ASC
    """, (id,))
    players = cursor.fetchall()

    cursor.execute("""
        SELECT DISTINCT game.game_id, game.game_name, game.game_logo, game.genre
        FROM player
        JOIN game ON player.game_id = game.game_id
        WHERE player.team_id=%s
    """, (id,))
    team_games = cursor.fetchall()

    cursor.execute("""
        SELECT tr.tournament_id, tr.name, tr.location, tr.date,
               tr.prize_pool, tr.game_id, g.game_name, g.game_logo
        FROM team_tournament tt
        JOIN tournament tr ON tr.tournament_id = tt.tournament_id
        LEFT JOIN game g ON tr.game_id = g.game_id
        WHERE tt.team_id = %s
        ORDER BY tr.date DESC
    """, (id,))
    tournaments = cursor.fetchall()
    for t in tournaments:
        t["game_logo"] = bool(t.get("game_logo"))

    team["logo"] = bool(team.get("logo"))
    for p in players:
        p["image"] = bool(p.get("image"))
    for g in team_games:
        g["logo"] = bool(g.get("game_logo"))
        g.pop("game_logo", None)

    user_id = get_user_id(cursor, session["user"])
    is_fav_team = False
    fav_players = set()
    if user_id:
        cursor.execute(
            "SELECT 1 FROM favorite WHERE user_id=%s AND item_type='team' AND item_id=%s",
            (user_id, id)
        )
        is_fav_team = cursor.fetchone() is not None
        cursor.execute("SELECT item_id FROM favorite WHERE user_id=%s AND item_type='player'", (user_id,))
        fav_players = {r["item_id"] for r in cursor.fetchall()}

    is_admin = session.get("role") == "admin"
    all_tournaments = []
    if is_admin:
        cursor.execute("SELECT tournament_id, name FROM tournament ORDER BY name")
        all_tournaments = cursor.fetchall()

    db.close()

    genre = team_games[0].get("genre") if team_games else None
    stat_labels = json.dumps(get_stat_labels(genre, "team"))

    return render_template("team_detail.html",
        team=team,
        players=players,
        games=team_games,
        tournaments=tournaments,
        is_fav_team=is_fav_team,
        fav_players=fav_players,
        stat_labels=stat_labels,
        is_admin=is_admin,
        all_tournaments=all_tournaments,
    )


# ================= PLAYER DETAIL =================

@public_bp.route("/player/<int:id>")
def player_detail(id):
    if "user" not in session:
        return redirect("/login")

    db = get_db()
    cursor = db.cursor()
    cursor.execute("""
        SELECT player.*, team.team_name, game.game_name, game.genre
        FROM player
        LEFT JOIN team ON player.team_id = team.team_id
        LEFT JOIN game ON player.game_id = game.game_id
        WHERE player.player_id=%s
    """, (id,))
    player = cursor.fetchone()

    if not player:
        db.close()
        return "Player not found", 404

    player["image"] = bool(player.get("image"))
    raw_cover = player.get("cover_image")
    if isinstance(raw_cover, str):
        player["cover"] = raw_cover
    else:
        player["cover"] = bool(raw_cover)
    player.pop("cover_image", None)
    player["mouse_img"]    = bool(player.get("mouse_img"))
    player["keyboard_img"] = bool(player.get("keyboard_img"))
    player["headset_img"]  = bool(player.get("headset_img"))
    player["mousepad_img"] = bool(player.get("mousepad_img"))
    player["monitor_img"]  = bool(player.get("monitor_img"))

    user_id = get_user_id(cursor, session["user"])
    is_fav = False
    if user_id:
        cursor.execute(
            "SELECT 1 FROM favorite WHERE user_id=%s AND item_type='player' AND item_id=%s",
            (user_id, id)
        )
        is_fav = cursor.fetchone() is not None

    # prev / next
    team_id = player.get("team_id")
    game_id = player.get("game_id")
    prev_row = next_row = None
    if team_id and game_id:
        cursor.execute(
            "SELECT player_id FROM player WHERE team_id=%s AND game_id=%s AND player_id<%s ORDER BY player_id DESC LIMIT 1",
            (team_id, game_id, id)
        )
        prev_row = cursor.fetchone()
        cursor.execute(
            "SELECT player_id FROM player WHERE team_id=%s AND game_id=%s AND player_id>%s ORDER BY player_id ASC LIMIT 1",
            (team_id, game_id, id)
        )
        next_row = cursor.fetchone()

    prev_id = prev_row["player_id"] if prev_row else None
    next_id = next_row["player_id"] if next_row else None

    # Signature Characters
    cursor.execute("""
        SELECT gc.character_id, gc.name, gc.role, gc.image, gc.video_url,
               (gc.video IS NOT NULL OR gc.video_url IS NOT NULL) AS has_video,
               g.game_name, g.game_id
        FROM player_character pc
        JOIN game_character gc ON pc.character_id = gc.character_id
        LEFT JOIN game g ON gc.game_id = g.game_id
        WHERE pc.player_id = %s
        ORDER BY gc.name
    """, (id,))
    player_characters = cursor.fetchall()
    for ch in player_characters:
        ch["image"] = bool(ch.get("image"))

    if player_characters:
        char_ids = [ch["character_id"] for ch in player_characters]
        fmt = ','.join(['%s'] * len(char_ids))
        cursor.execute(f"""
            SELECT skill_id, character_id, skill_key, name, description, image
            FROM character_skill WHERE character_id IN ({fmt})
            ORDER BY character_id, skill_id
        """, tuple(char_ids))
        skills_rows = cursor.fetchall()
        skills_by_char = {}
        for sk in skills_rows:
            sk["image"] = bool(sk.get("image"))
            cid = sk["character_id"]
            if cid not in skills_by_char:
                skills_by_char[cid] = []
            skills_by_char[cid].append(sk)
        for ch in player_characters:
            ch["skills"] = skills_by_char.get(ch["character_id"], [])

    is_admin = session.get("role") == "admin"
    all_teams = []
    all_games = []
    if is_admin:
        cursor.execute("SELECT team_id, team_name FROM team ORDER BY team_name")
        all_teams = cursor.fetchall()
        cursor.execute("SELECT game_id, game_name FROM game ORDER BY game_name")
        all_games = cursor.fetchall()

    db.close()

    genre = player.get("genre")
    stat_labels = json.dumps(get_stat_labels(genre, "player"))

    return render_template("player_detail.html",
        player=player,
        is_fav=is_fav,
        stat_labels=stat_labels,
        prev_id=prev_id,
        next_id=next_id,
        player_characters=player_characters,
        is_admin=is_admin,
        all_teams=all_teams,
        all_games=all_games,
    )
