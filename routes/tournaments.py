"""routes/tournaments.py — Tournaments, matches, votes, standings."""

import random
from collections import defaultdict
from datetime import date

from flask import Blueprint, render_template, request, redirect, session, flash
from helpers import get_db, get_user_id

tournaments_bp = Blueprint("tournaments", __name__)


# ================= ALL MATCHES =================

@tournaments_bp.route("/matches")
def all_matches():
    if "user" not in session:
        return redirect("/login")

    db = get_db()
    cursor = db.cursor()

    cursor.execute("""
        SELECT m.*,
               t1.team_name AS team1_name, (t1.logo IS NOT NULL) AS team1_logo,
               t2.team_name AS team2_name, (t2.logo IS NOT NULL) AS team2_logo,
               tr.name AS tournament_name, tr.tournament_id AS trn_id
        FROM "match" m
        LEFT JOIN team t1 ON m.team1_id = t1.team_id
        LEFT JOIN team t2 ON m.team2_id = t2.team_id
        LEFT JOIN tournament tr ON m.tournament_id = tr.tournament_id
        ORDER BY m.match_date DESC, m.match_time DESC
    """)
    matches = cursor.fetchall()

    for m in matches:
        m["team1_logo"] = bool(m.get("team1_logo"))
        m["team2_logo"] = bool(m.get("team2_logo"))

    cursor.execute("SELECT tournament_id, name FROM tournament ORDER BY name")
    all_tournaments = cursor.fetchall()

    db.close()
    return render_template("matches.html",
        matches=matches,
        all_tournaments=all_tournaments,
        now_date=date.today().strftime("%Y-%m-%d"),
    )


# ================= TOURNAMENTS LIST =================

@tournaments_bp.route("/tournaments")
def tournaments():
    if "user" not in session:
        return redirect("/login")

    db = get_db()
    cursor = db.cursor()
    cursor.execute("""
        SELECT tournament.*, game.game_name
        FROM tournament
        LEFT JOIN game ON tournament.game_id = game.game_id
    """)
    tournaments_data = cursor.fetchall()
    db.close()
    return render_template("tournaments.html", tournaments=tournaments_data)


# ================= TOURNAMENT DETAIL =================

@tournaments_bp.route("/tournament/<int:id>")
def tournament_detail(id):
    if "user" not in session:
        return redirect("/login")

    db = get_db()
    cursor = db.cursor()

    cursor.execute("""
        SELECT tournament.*, game.game_name, game.game_logo
        FROM tournament
        LEFT JOIN game ON tournament.game_id = game.game_id
        WHERE tournament.tournament_id=%s
    """, (id,))
    tournament = cursor.fetchone()

    if not tournament:
        db.close()
        return "Tournament not found", 404

    tournament["bg_image"] = bool(tournament.get("background_image"))
    tournament["game_logo"] = bool(tournament.get("game_logo"))
    tournament.pop("background_image", None)

    cursor.execute("""
        SELECT m.*,
               t1.team_name AS team1_name, (t1.logo IS NOT NULL) AS team1_logo,
               t2.team_name AS team2_name, (t2.logo IS NOT NULL) AS team2_logo
        FROM "match" m
        LEFT JOIN team t1 ON m.team1_id = t1.team_id
        LEFT JOIN team t2 ON m.team2_id = t2.team_id
        WHERE m.tournament_id = %s
        ORDER BY m.match_date, m.match_time
    """, (id,))
    matches = cursor.fetchall()

    user_id = get_user_id(cursor, session["user"])
    user_votes = {}
    vote_counts = {}

    if user_id:
        cursor.execute("SELECT match_id, team_id FROM vote WHERE user_id=%s", (user_id,))
        for v in cursor.fetchall():
            user_votes[v["match_id"]] = v["team_id"]

    cursor.execute("SELECT match_id, team_id, COUNT(*) as cnt FROM vote GROUP BY match_id, team_id")
    for v in cursor.fetchall():
        if v["match_id"] not in vote_counts:
            vote_counts[v["match_id"]] = {}
        vote_counts[v["match_id"]][v["team_id"]] = v["cnt"]

    for m in matches:
        m["team1_logo"] = bool(m.get("team1_logo"))
        m["team2_logo"] = bool(m.get("team2_logo"))

    # Standings
    cursor.execute("""
        SELECT ts.standing_id, ts.placement, ts.prize, t.team_id, t.team_name, t.logo
        FROM tournament_standing ts
        JOIN team t ON ts.team_id = t.team_id
        WHERE ts.tournament_id = %s
        ORDER BY ts.placement
    """, (id,))
    standings = cursor.fetchall()
    for s in standings:
        s["logo"] = bool(s.get("logo"))

    cursor.execute("""
        SELECT t.team_id, t.team_name
        FROM team t
        JOIN team_tournament tt ON tt.team_id = t.team_id
        WHERE tt.tournament_id = %s
        ORDER BY t.team_name
    """, (id,))
    tournament_teams = cursor.fetchall()

    is_admin = session.get("role") == "admin"
    all_games = []
    if is_admin:
        cursor.execute("SELECT game_id, game_name FROM game ORDER BY game_name")
        all_games = cursor.fetchall()

    # Daily Spotlight
    excluded_roles = {'analyst', 'manager', 'caster', 'host', 'observer', 'streamer'}
    cursor.execute("""
        SELECT p.player_id, p.nickname, p.role, p.image, t.team_name
        FROM player p
        LEFT JOIN team t ON p.team_id = t.team_id
        JOIN team_tournament tt ON tt.team_id = t.team_id AND tt.tournament_id = %s
        WHERE p.game_id = %s AND p.role IS NOT NULL AND p.role != ''
    """, (id, tournament["game_id"]))
    all_role_players = cursor.fetchall()

    role_map = defaultdict(list)
    for pl in all_role_players:
        raw_role = pl.get('role') or ''
        # Normalize role to Title Case to prevent duplicates like 'IGL' vs 'igl' or 'coach' vs 'Coach'
        role_key = raw_role.strip().title()
        if role_key.lower() not in excluded_roles:
            role_map[role_key].append(pl)

    daily_seed = int(date.today().strftime("%Y%m%d")) + id
    rng = random.Random(daily_seed)
    
    all_roles = list(role_map.keys())
    rng.shuffle(all_roles)
    
    # Limit to maximum 6 roles (e.g. 5 players + 1 coach)
    selected_roles = all_roles[:6]
    
    top_players = []
    for role in selected_roles:
        players = role_map[role]
        chosen = rng.choice(players)
        chosen["image"] = bool(chosen.get("image"))
        chosen["role"] = role  # Use normalized role for display
        top_players.append(chosen)
        
    # Sort logically (e.g. Coach usually goes last, others alphabetically)
    top_players.sort(key=lambda x: 'z' + x["role"] if x["role"].lower() == 'coach' else x["role"])

    db.close()

    return render_template("tournament_detail.html",
        tournament=tournament,
        matches=matches,
        user_votes=user_votes,
        vote_counts=vote_counts,
        user_id=user_id,
        top_players=top_players,
        standings=standings,
        tournament_teams=tournament_teams,
        is_admin=is_admin,
        all_games=all_games,
    )


# ================= MATCH DETAIL =================

@tournaments_bp.route("/match/<int:id>")
def match_detail(id):
    if "user" not in session:
        return redirect("/login")

    db = get_db()
    cursor = db.cursor()

    cursor.execute("""
        SELECT m.*,
               t1.team_name AS team1_name, (t1.logo IS NOT NULL) AS team1_logo, t1.brand_color AS team1_color,
               t2.team_name AS team2_name, (t2.logo IS NOT NULL) AS team2_logo, t2.brand_color AS team2_color,
               tr.name AS tournament_name, tr.game_id,
               g.game_name
        FROM "match" m
        LEFT JOIN team t1 ON m.team1_id = t1.team_id
        LEFT JOIN team t2 ON m.team2_id = t2.team_id
        LEFT JOIN tournament tr ON m.tournament_id = tr.tournament_id
        LEFT JOIN game g ON tr.game_id = g.game_id
        WHERE m.match_id = %s
    """, (id,))
    match = cursor.fetchone()

    if not match:
        db.close()
        return "Match not found", 404

    match["team1_logo"] = bool(match.get("team1_logo"))
    match["team2_logo"] = bool(match.get("team2_logo"))

    user_id = get_user_id(cursor, session["user"])
    user_votes = {}
    vote_counts = {}

    if user_id:
        cursor.execute("SELECT team_id FROM vote WHERE match_id=%s AND user_id=%s", (id, user_id))
        v = cursor.fetchone()
        if v:
            user_votes[id] = v["team_id"]

    cursor.execute("SELECT team_id, COUNT(*) as cnt FROM vote WHERE match_id=%s GROUP BY team_id", (id,))
    for v in cursor.fetchall():
        if id not in vote_counts:
            vote_counts[id] = {}
        vote_counts[id][v["team_id"]] = v["cnt"]

    cursor.execute("""
        SELECT player_id, nickname, role, bio, instagram, youtube, nationality, achievements,
               mouse, keyboard, headset, mousepad, monitor,
               stat1, stat2, stat3, stat4, stat5, stat6,
               (image IS NOT NULL) AS image, team_id
        FROM player WHERE team_id IN (%s, %s) AND game_id = %s
    """, (match["team1_id"], match["team2_id"], match["game_id"]))
    all_players = cursor.fetchall()

    team1_players, team2_players = [], []
    for p in all_players:
        p["image"] = bool(p.get("image"))
        if p["team_id"] == match["team1_id"]:
            team1_players.append(p)
        elif p["team_id"] == match["team2_id"]:
            team2_players.append(p)

    db.close()

    return render_template("match_detail.html",
        match=match,
        user_votes=user_votes,
        vote_counts=vote_counts,
        team1_players=team1_players,
        team2_players=team2_players,
        is_admin=session.get("role") == "admin",
    )


# ================= VOTE =================

@tournaments_bp.route("/vote/<int:match_id>/<int:team_id>", methods=["POST"])
def vote(match_id, team_id):
    if "user" not in session:
        return redirect("/login")

    db = get_db()
    cursor = db.cursor()
    user_id = get_user_id(cursor, session["user"])

    if not user_id:
        db.close()
        return redirect("/")

    cursor.execute('SELECT tournament_id FROM "match" WHERE match_id=%s', (match_id,))
    match_row = cursor.fetchone()
    if not match_row:
        db.close()
        return redirect("/tournaments")
    tournament_id = match_row["tournament_id"]

    try:
        cursor.execute("""
            INSERT INTO vote (match_id, user_id, team_id)
            VALUES (%s, %s, %s)
            ON CONFLICT (match_id, user_id) DO UPDATE SET team_id=%s
        """, (match_id, user_id, team_id, team_id))
        db.commit()
    except Exception:
        db.rollback()

    db.close()
    return redirect(f"/tournament/{tournament_id}")


# ================= STANDINGS =================

@tournaments_bp.route("/tournament/<int:tid>/standing", methods=["POST"])
def save_standing(tid):
    if session.get("role") != "admin":
        return "Access Denied", 403

    team_id   = request.form.get("team_id")
    placement = request.form.get("placement")
    prize     = request.form.get("prize", "").strip() or None

    if not team_id or not placement:
        flash("กรุณาเลือกทีมและอันดับ", "warning")
        if request.form.get("from_admin"):
            return redirect("/admin?tab=tournaments")
        return redirect(f"/tournament/{tid}")

    db = get_db()
    cursor = db.cursor()
    try:
        cursor.execute("""
            INSERT INTO tournament_standing (tournament_id, team_id, placement, prize)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (tournament_id, placement) DO UPDATE SET team_id=%s, prize=%s
        """, (tid, team_id, placement, prize, team_id, prize))
        db.commit()
    except Exception:
        db.rollback()
    db.close()

    if request.form.get("from_admin"):
        return redirect("/admin?tab=tournaments")
    return redirect(f"/tournament/{tid}")


@tournaments_bp.route("/tournament/<int:tid>/standing/<int:sid>/delete", methods=["POST"])
def delete_standing(tid, sid):
    if session.get("role") != "admin":
        return "Access Denied", 403

    db = get_db()
    cursor = db.cursor()
    cursor.execute("DELETE FROM tournament_standing WHERE standing_id=%s AND tournament_id=%s", (sid, tid))
    db.commit()
    db.close()

    if request.form.get("from_admin"):
        return redirect("/admin?tab=tournaments")
    return redirect(f"/tournament/{tid}")
