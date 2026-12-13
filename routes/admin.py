"""routes/admin.py — Admin panel and all CRUD routes."""
import os, uuid
from flask import Blueprint, render_template, request, redirect, session, jsonify
from helpers import get_db, compress_image

admin_bp = Blueprint("admin", __name__)


def require_admin():
    return session.get("role") == "admin"


@admin_bp.before_request
def guard_admin():
    """Require admin role for every route in this blueprint."""
    if not require_admin():
        return "Access Denied", 403

# ================= DASHBOARD =================
@admin_bp.route("/admin")
def admin():
    if not require_admin(): return "Access Denied", 403
    tab = request.args.get("tab", "dashboard")
    db = get_db(); cursor = db.cursor()
    cursor.execute("SELECT COUNT(*) as total FROM users"); users_count = cursor.fetchone()["total"]
    cursor.execute("SELECT COUNT(*) as total FROM game"); games_count = cursor.fetchone()["total"]
    cursor.execute("SELECT COUNT(*) as total FROM team"); teams_count = cursor.fetchone()["total"]
    cursor.execute("SELECT COUNT(*) as total FROM player"); players_count = cursor.fetchone()["total"]
    cursor.execute("SELECT COUNT(*) as total FROM tournament"); tournaments_count = cursor.fetchone()["total"]
    cursor.execute("SELECT user_id, username, role, display_name, bio, (avatar IS NOT NULL) AS avatar FROM users")
    users_list = cursor.fetchall()
    cursor.execute("SELECT game_id, game_name, genre, description, video_url, (game_logo IS NOT NULL) AS game_logo FROM game")
    games_list = cursor.fetchall()
    cursor.execute("SELECT team_id, team_name, short_name, description, founded_year, brand_color, instagram, youtube, achievements, stat1, stat2, stat3, stat4, stat5, stat6, (logo IS NOT NULL) AS logo FROM team")
    teams_list = cursor.fetchall()
    cursor.execute("SELECT team_id, STRING_AGG(tournament_id::text, ',') as tournament_ids FROM team_tournament GROUP BY team_id")
    tt_map = {r["team_id"]: (r["tournament_ids"] or "") for r in cursor.fetchall()}
    for t in teams_list: t["tournament_ids"] = tt_map.get(t["team_id"], "")
    cursor.execute("""SELECT player.player_id, player.nickname, player.role, player.team_id, player.game_id, player.bio, player.instagram, player.youtube, player.nationality, player.achievements, player.mouse, player.keyboard, player.headset, player.mousepad, player.monitor, player.stat1, player.stat2, player.stat3, player.stat4, player.stat5, player.stat6, (player.image IS NOT NULL) AS image, team.team_name, game.game_name FROM player LEFT JOIN team ON player.team_id=team.team_id LEFT JOIN game ON player.game_id=game.game_id""")
    players_list = cursor.fetchall()
    cursor.execute("SELECT tournament.*, game.game_name FROM tournament LEFT JOIN game ON tournament.game_id=game.game_id")
    tournaments_list = cursor.fetchall()
    cursor.execute("""SELECT m.*, t1.team_name AS team1_name, t2.team_name AS team2_name, tr.name AS tournament_name FROM "match" m LEFT JOIN team t1 ON m.team1_id=t1.team_id LEFT JOIN team t2 ON m.team2_id=t2.team_id LEFT JOIN tournament tr ON m.tournament_id=tr.tournament_id ORDER BY m.match_date DESC, m.match_time DESC""")
    matches_list = cursor.fetchall()
    cursor.execute("SELECT gc.character_id, gc.game_id, gc.name, gc.role, gc.skill, gc.video_url, (gc.image IS NOT NULL) AS image, (gc.video IS NOT NULL) AS video, g.game_name FROM game_character gc LEFT JOIN game g ON gc.game_id=g.game_id ORDER BY g.game_name, gc.name")
    characters_list = cursor.fetchall()
    cursor.execute("SELECT cs.skill_id, cs.character_id, cs.skill_key, cs.name, cs.description, (cs.image IS NOT NULL) AS image, gc.name as character_name FROM character_skill cs LEFT JOIN game_character gc ON cs.character_id=gc.character_id ORDER BY gc.name, cs.skill_id")
    character_skills_list = cursor.fetchall()
    cursor.execute("SELECT pc.player_id, pc.character_id, gc.name AS character_name, g.game_name FROM player_character pc JOIN game_character gc ON pc.character_id=gc.character_id LEFT JOIN game g ON gc.game_id=g.game_id ORDER BY pc.player_id, gc.name")
    player_characters_list = cursor.fetchall()
    cursor.execute("SELECT ts.standing_id, ts.tournament_id, ts.placement, ts.prize, t.team_id, t.team_name, tr.name AS tournament_name FROM tournament_standing ts JOIN team t ON ts.team_id=t.team_id JOIN tournament tr ON ts.tournament_id=tr.tournament_id ORDER BY ts.tournament_id, ts.placement")
    standings_list = cursor.fetchall()
    db.close()
    data = dict(users=users_count, games=games_count, teams=teams_count, players=players_count, tournaments=tournaments_count,
                users_list=users_list, games_list=games_list, teams_list=teams_list, players_list=players_list,
                tournaments_list=tournaments_list, matches_list=matches_list, characters_list=characters_list,
                character_skills_list=character_skills_list, player_characters_list=player_characters_list, standings_list=standings_list)
    return render_template("admin.html", tab=tab, data=data)

# ================= GAMES =================
@admin_bp.route("/admin/add_game", methods=["POST"])
def add_game():
    db = get_db(); cursor = db.cursor()
    logo = compress_image(request.files["logo"].read()) if "logo" in request.files and request.files["logo"].filename else None
    cursor.execute("INSERT INTO game (game_name, description, genre, game_logo, video_url) VALUES (%s,%s,%s,%s,%s)",
                   (request.form["name"], request.form.get("desc"), request.form.get("genre"), logo, request.form.get("video_url","").strip() or None))
    db.commit(); db.close()
    return redirect("/admin?tab=games")

@admin_bp.route("/admin/edit_game/<int:id>", methods=["POST"])
def edit_game(id):
    db = get_db(); name = request.form.get("name")
    if name:
        cursor = db.cursor()
        logo = compress_image(request.files["logo"].read()) if "logo" in request.files and request.files["logo"].filename else None
        if logo:
            cursor.execute("UPDATE game SET game_name=%s, genre=%s, description=%s, game_logo=%s, video_url=%s WHERE game_id=%s",
                           (name, request.form.get("genre"), request.form.get("desc"), logo, request.form.get("video_url","").strip() or None, id))
        else:
            cursor.execute("UPDATE game SET game_name=%s, genre=%s, description=%s, video_url=%s WHERE game_id=%s",
                           (name, request.form.get("genre"), request.form.get("desc"), request.form.get("video_url","").strip() or None, id))
        db.commit()
    db.close()
    return redirect(request.form.get("redirect_to") or "/admin?tab=games")

@admin_bp.route("/admin/delete_game/<int:id>", methods=["POST"])
def delete_game(id):
    db = get_db(); cursor = db.cursor()
    cursor.execute("DELETE FROM game WHERE game_id=%s", (id,)); db.commit(); db.close()
    return redirect("/admin?tab=games")

# ================= TEAMS =================
@admin_bp.route("/admin/add_team", methods=["POST"])
def add_team():
    db = get_db(); cursor = db.cursor(); f = request.form
    logo = compress_image(request.files["logo"].read()) if "logo" in request.files and request.files["logo"].filename else None
    cursor.execute("INSERT INTO team (team_name,short_name,logo,description,founded_year,brand_color,instagram,youtube,achievements,stat1,stat2,stat3,stat4,stat5,stat6) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING team_id",
                   (f["name"],f.get("short_name"),logo,f.get("description"),f.get("founded_year") or None,f.get("brand_color") or "#ff3c1e",f.get("instagram") or None,f.get("youtube") or None,f.get("achievements") or None,f.get("stat1") or 0,f.get("stat2") or 0,f.get("stat3") or 0,f.get("stat4") or 0,f.get("stat5") or 0,f.get("stat6") or 0))
    team_id = cursor.fetchone()["team_id"]
    for tid in f.getlist("tournament_id"):
        if tid: cursor.execute("INSERT INTO team_tournament (team_id,tournament_id) VALUES (%s,%s) ON CONFLICT DO NOTHING", (team_id, tid))
    db.commit(); db.close()
    return redirect("/admin?tab=teams")

@admin_bp.route("/admin/edit_team/<int:id>", methods=["POST"])
def edit_team(id):
    db = get_db(); cursor = db.cursor(); f = request.form
    logo = compress_image(request.files["logo"].read()) if "logo" in request.files and request.files["logo"].filename else None
    base = [f["name"],f.get("short_name"),f.get("description"),f.get("founded_year") or None,f.get("brand_color") or "#ff3c1e",f.get("instagram") or None,f.get("youtube") or None,f.get("achievements") or None,f.get("stat1") or 0,f.get("stat2") or 0,f.get("stat3") or 0,f.get("stat4") or 0,f.get("stat5") or 0,f.get("stat6") or 0]
    if logo:
        cursor.execute("UPDATE team SET team_name=%s,short_name=%s,logo=%s,description=%s,founded_year=%s,brand_color=%s,instagram=%s,youtube=%s,achievements=%s,stat1=%s,stat2=%s,stat3=%s,stat4=%s,stat5=%s,stat6=%s WHERE team_id=%s", [base[0],base[1],logo]+base[2:]+[id])
    else:
        cursor.execute("UPDATE team SET team_name=%s,short_name=%s,description=%s,founded_year=%s,brand_color=%s,instagram=%s,youtube=%s,achievements=%s,stat1=%s,stat2=%s,stat3=%s,stat4=%s,stat5=%s,stat6=%s WHERE team_id=%s", base+[id])
    cursor.execute("DELETE FROM team_tournament WHERE team_id=%s", (id,))
    for tid in f.getlist("tournament_id"):
        if tid: cursor.execute("INSERT INTO team_tournament (team_id,tournament_id) VALUES (%s,%s) ON CONFLICT DO NOTHING", (id, tid))
    db.commit(); db.close()
    return redirect(request.form.get("redirect_to") or "/admin?tab=teams")

@admin_bp.route("/admin/delete_team/<int:id>", methods=["POST"])
def delete_team(id):
    db = get_db(); cursor = db.cursor()
    cursor.execute("DELETE FROM team WHERE team_id=%s", (id,)); db.commit(); db.close()
    return redirect("/admin?tab=teams")

# ================= PLAYERS =================
def _get_img(field, max_size=(800,800), quality=75):
    if field in request.files and request.files[field].filename:
        return compress_image(request.files[field].read(), max_size=max_size, quality=quality)
    return None

@admin_bp.route("/admin/add_player", methods=["POST"])
def add_player():
    db = get_db(); cursor = db.cursor(); f = request.form
    cursor.execute("INSERT INTO player (nickname,role,team_id,game_id,bio,image,instagram,youtube,cover_image,nationality,achievements,mouse,keyboard,headset,mousepad,monitor,mouse_img,keyboard_img,headset_img,mousepad_img,monitor_img,stat1,stat2,stat3,stat4,stat5,stat6) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                   (f["nickname"],f.get("role"),f.get("team_id") or None,f.get("game_id") or None,f.get("bio"),_get_img("image"),f.get("instagram"),f.get("youtube"),_get_img("cover_image",(1920,1080),85),f.get("nationality") or "TH",f.get("achievements"),f.get("mouse") or None,f.get("keyboard") or None,f.get("headset") or None,f.get("mousepad") or None,f.get("monitor") or None,_get_img("mouse_img"),_get_img("keyboard_img"),_get_img("headset_img"),_get_img("mousepad_img"),_get_img("monitor_img"),f.get("stat1") or 0,f.get("stat2") or 0,f.get("stat3") or 0,f.get("stat4") or 0,f.get("stat5") or 0,f.get("stat6") or 0))
    db.commit(); db.close()
    return redirect("/admin?tab=players")

@admin_bp.route("/admin/edit_player/<int:id>", methods=["POST"])
def edit_player(id):
    db = get_db(); cursor = db.cursor(); f = request.form
    fields = ["nickname=%s","role=%s","team_id=%s","game_id=%s","bio=%s","instagram=%s","youtube=%s","nationality=%s","achievements=%s","mouse=%s","keyboard=%s","headset=%s","mousepad=%s","monitor=%s","stat1=%s","stat2=%s","stat3=%s","stat4=%s","stat5=%s","stat6=%s"]
    values = [f["nickname"],f.get("role"),f.get("team_id") or None,f.get("game_id") or None,f.get("bio"),f.get("instagram"),f.get("youtube"),f.get("nationality") or "TH",f.get("achievements"),f.get("mouse") or None,f.get("keyboard") or None,f.get("headset") or None,f.get("mousepad") or None,f.get("monitor") or None,f.get("stat1") or 0,f.get("stat2") or 0,f.get("stat3") or 0,f.get("stat4") or 0,f.get("stat5") or 0,f.get("stat6") or 0]
    for fld, ms, q in [("image",(800,800),75),("cover_image",(1920,1080),85),("mouse_img",(800,800),75),("keyboard_img",(800,800),75),("headset_img",(800,800),75),("mousepad_img",(800,800),75),("monitor_img",(800,800),75)]:
        img = _get_img(fld, ms, q)
        if img: fields.append(f"{fld}=%s"); values.append(img)
    values.append(id)
    cursor.execute("UPDATE player SET " + ", ".join(fields) + " WHERE player_id=%s", tuple(values))
    db.commit(); db.close()
    return redirect(request.form.get("redirect_to") or "/admin?tab=players")

@admin_bp.route("/admin/delete_player/<int:id>", methods=["POST"])
def delete_player(id):
    db = get_db(); cursor = db.cursor()
    cursor.execute("DELETE FROM player WHERE player_id=%s", (id,)); db.commit(); db.close()
    return redirect("/admin?tab=players")

# ================= TOURNAMENTS =================
@admin_bp.route("/admin/add_tournament", methods=["POST"])
def add_tournament():
    db = get_db(); cursor = db.cursor(); f = request.form
    bg = compress_image(request.files["background_image"].read(),(1920,1080),80) if "background_image" in request.files and request.files["background_image"].filename else None
    cursor.execute("INSERT INTO tournament (name,game_id,location,date,background_image) VALUES (%s,%s,%s,%s,%s)",
                   (f["name"],f.get("game_id") or None,f.get("location"),f.get("date") or None,bg))
    db.commit(); db.close()
    return redirect("/admin?tab=tournaments")

@admin_bp.route("/admin/edit_tournament/<int:id>", methods=["POST"])
def edit_tournament(id):
    if not require_admin(): return "Access Denied", 403
    db = get_db(); cursor = db.cursor(); f = request.form
    name = f.get("name")
    if not name: db.close(); return redirect("/admin?tab=tournaments")
    extra, params = "", [name, f.get("game_id") or None, f.get("location"), f.get("date") or None]
    if "background_image" in request.files and request.files["background_image"].filename:
        extra = ", background_image=%s"
        params.append(compress_image(request.files["background_image"].read(),(1920,1080),80))
    params.append(id)
    cursor.execute(f"UPDATE tournament SET name=%s,game_id=%s,location=%s,date=%s{extra} WHERE tournament_id=%s", tuple(params))
    db.commit(); db.close()
    return redirect(f.get("redirect_to") or "/admin?tab=tournaments")

@admin_bp.route("/admin/delete_tournament/<int:id>", methods=["POST"])
def delete_tournament(id):
    db = get_db(); cursor = db.cursor()
    cursor.execute("DELETE FROM tournament WHERE tournament_id=%s", (id,)); db.commit(); db.close()
    return redirect("/admin?tab=tournaments")

# ================= MATCHES =================
@admin_bp.route("/admin/add_match", methods=["POST"])
def add_match():
    db = get_db(); cursor = db.cursor(); f = request.form
    gif = None
    if "highlight_gif" in request.files:
        file = request.files["highlight_gif"]
        if file and file.filename:
            ext = file.filename.rsplit(".", 1)[-1].lower()
            if ext not in ("gif","png","jpg","jpeg","webp"): ext = "gif"
            fname = f"match_{uuid.uuid4().hex[:8]}.{ext}"
            file.save(os.path.join(os.path.dirname(__file__), "..", "static", fname))
            gif = fname
    if not gif:
        gif = f.get("highlight_gif", "").strip() or None
    cursor.execute('INSERT INTO "match" (tournament_id,team1_id,team2_id,match_date,match_time,highlight_gif,stream_url) VALUES (%s,%s,%s,%s,%s,%s,%s)',
                   (f.get("tournament_id") or None, f.get("team1_id") or None, f.get("team2_id") or None, f.get("match_date") or None, f.get("match_time") or None, gif, f.get("stream_url") or None))
    db.commit(); db.close()
    return redirect("/admin?tab=scores")

@admin_bp.route("/admin/edit_match/<int:id>", methods=["POST"])
def edit_match(id):
    db = get_db(); f = request.form
    if f.get("team1_id") and f.get("team2_id"):
        cursor = db.cursor()
        cursor.execute('UPDATE "match" SET tournament_id=%s,team1_id=%s,team2_id=%s,match_date=%s,match_time=%s,highlight_gif=%s,stream_url=%s WHERE match_id=%s',
                       (f.get("tournament_id") or None, f.get("team1_id"), f.get("team2_id"), f.get("match_date") or None, f.get("match_time") or None, f.get("highlight_gif") or f.get("highlight") or None, f.get("stream_url") or None, id))
        db.commit()
    db.close()
    return redirect(request.form.get("redirect_to") or "/admin?tab=scores")

@admin_bp.route("/admin/delete_match/<int:id>", methods=["POST"])
def delete_match(id):
    db = get_db(); cursor = db.cursor()
    cursor.execute("DELETE FROM vote WHERE match_id=%s", (id,))
    cursor.execute('DELETE FROM "match" WHERE match_id=%s', (id,))
    db.commit(); db.close()
    return redirect("/admin?tab=scores")

@admin_bp.route("/admin/update_score/<int:match_id>", methods=["POST"])
def update_score(match_id):
    data = request.get_json() if request.is_json else request.form
    db = get_db(); cursor = db.cursor()
    cursor.execute('UPDATE "match" SET team1_score=%s,team2_score=%s WHERE match_id=%s',
                   (data.get("team1_score"), data.get("team2_score"), match_id))
    db.commit(); db.close()
    return {"success": True}, 200

# ================= USERS =================
@admin_bp.route("/admin/delete_user/<int:id>", methods=["POST"])
def delete_user(id):
    db = get_db(); cursor = db.cursor()
    cursor.execute("DELETE FROM users WHERE user_id=%s", (id,)); db.commit(); db.close()
    return redirect("/admin?tab=users")

# ================= CHARACTERS =================
@admin_bp.route("/admin/add_character", methods=["POST"])
def add_character():
    if not require_admin(): return "Access Denied", 403
    db = get_db(); cursor = db.cursor(); f = request.form
    img = compress_image(request.files["image"].read()) if "image" in request.files and request.files["image"].filename else None
    vid, vurl = None, f.get("video_url","").strip() or None
    if "video" in request.files and request.files["video"].filename:
        vid = request.files["video"].read(); vurl = None
    cursor.execute("INSERT INTO game_character (game_id,name,role,skill,image,video,video_url) VALUES (%s,%s,%s,%s,%s,%s,%s) RETURNING character_id",
                   (f.get("game_id") or None, f.get("name","").strip(), f.get("role","").strip() or None, f.get("skill","").strip() or None, img, vid, vurl))
    cid = cursor.fetchone()["character_id"]
    for i in range(1, 15):
        sname = f.get(f"skill_name_{i}")
        if sname and sname.strip():
            simg = compress_image(request.files[f"skill_image_{i}"].read()) if f"skill_image_{i}" in request.files and request.files[f"skill_image_{i}"].filename else None
            cursor.execute("INSERT INTO character_skill (character_id,skill_key,name,description,image) VALUES (%s,%s,%s,%s,%s)",
                           (cid, f.get(f"skill_key_{i}","").strip() or None, sname.strip(), f.get(f"skill_desc_{i}","").strip() or None, simg))
    db.commit(); db.close()
    return redirect("/admin?tab=characters")

@admin_bp.route("/admin/edit_character/<int:id>", methods=["POST"])
def edit_character(id):
    if not require_admin(): return "Access Denied", 403
    db = get_db(); cursor = db.cursor(); f = request.form
    extra, params = "", [f.get("game_id") or None, f.get("name","").strip(), f.get("role","").strip() or None, f.get("skill","").strip() or None]
    if "image" in request.files and request.files["image"].filename:
        extra += ", image=%s"; params.append(compress_image(request.files["image"].read()))
    vurl = f.get("video_url","").strip() or None
    if "video" in request.files and request.files["video"].filename:
        extra += ", video=%s, video_url=NULL"; params.append(request.files["video"].read())
    elif vurl:
        extra += ", video_url=%s, video=NULL"; params.append(vurl)
    params.append(id)
    cursor.execute(f"UPDATE game_character SET game_id=%s,name=%s,role=%s,skill=%s{extra} WHERE character_id=%s", tuple(params))
    db.commit(); db.close()
    return redirect("/admin?tab=characters")

@admin_bp.route("/admin/delete_character/<int:id>", methods=["POST"])
def delete_character(id):
    if not require_admin(): return "Access Denied", 403
    db = get_db(); cursor = db.cursor()
    cursor.execute("DELETE FROM game_character WHERE character_id=%s", (id,)); db.commit(); db.close()
    return redirect("/admin?tab=characters")

@admin_bp.route("/admin/add_character_skill", methods=["POST"])
def add_character_skill():
    if not require_admin(): return "Access Denied", 403
    db = get_db(); cursor = db.cursor(); f = request.form
    img = compress_image(request.files["image"].read()) if "image" in request.files and request.files["image"].filename else None
    cursor.execute("INSERT INTO character_skill (character_id,skill_key,name,description,image) VALUES (%s,%s,%s,%s,%s)",
                   (f.get("character_id"), f.get("skill_key","").strip() or None, f.get("name","").strip(), f.get("description","").strip() or None, img))
    db.commit(); db.close()
    return redirect("/admin?tab=characters")

@admin_bp.route("/admin/add_character_skills_batch", methods=["POST"])
def add_character_skills_batch():
    if not require_admin(): return "Access Denied", 403
    db = get_db(); cursor = db.cursor(); f = request.form
    cid = f.get("character_id")
    if not cid:
        db.close(); return redirect("/admin?tab=characters")
    count = 0
    for i in range(1, 50):
        sname = f.get(f"skill_name_{i}")
        if sname and sname.strip():
            simg = compress_image(request.files[f"skill_image_{i}"].read()) if f"skill_image_{i}" in request.files and request.files[f"skill_image_{i}"].filename else None
            cursor.execute("INSERT INTO character_skill (character_id,skill_key,name,description,image) VALUES (%s,%s,%s,%s,%s)",
                           (cid, f.get(f"skill_key_{i}","").strip() or None, sname.strip(), f.get(f"skill_desc_{i}","").strip() or None, simg))
            count += 1
    db.commit(); db.close()
    return redirect("/admin?tab=characters")

@admin_bp.route("/admin/edit_character_skill/<int:id>", methods=["POST"])
def edit_character_skill(id):
    if not require_admin(): return "Access Denied", 403
    db = get_db(); cursor = db.cursor(); f = request.form
    img, has_img = None, False
    if "image" in request.files and request.files["image"].filename:
        img = compress_image(request.files["image"].read()); has_img = True
    if has_img:
        cursor.execute("UPDATE character_skill SET skill_key=%s,name=%s,description=%s,image=%s WHERE skill_id=%s",
                       (f.get("skill_key","").strip() or None, f.get("name","").strip(), f.get("description","").strip() or None, img, id))
    else:
        cursor.execute("UPDATE character_skill SET skill_key=%s,name=%s,description=%s WHERE skill_id=%s",
                       (f.get("skill_key","").strip() or None, f.get("name","").strip(), f.get("description","").strip() or None, id))
    db.commit(); db.close()
    return redirect("/admin?tab=characters")

@admin_bp.route("/admin/delete_character_skill/<int:id>", methods=["POST"])
def delete_character_skill(id):
    if not require_admin(): return "Access Denied", 403
    db = get_db(); cursor = db.cursor()
    cursor.execute("DELETE FROM character_skill WHERE skill_id=%s", (id,)); db.commit(); db.close()
    return redirect("/admin?tab=characters")

@admin_bp.route("/admin/save_skills_batch", methods=["POST"])
def save_skills_batch():
    if not require_admin(): return jsonify({"ok": False, "error": "unauthorized"}), 403
    try:
        skills = (request.get_json(silent=True) or {}).get("skills") or []
        if not skills: return jsonify({"ok": False, "error": "no skills"}), 400
        db = get_db(); cursor = db.cursor()
        for s in skills:
            cursor.execute("UPDATE character_skill SET skill_key=%s,name=%s,description=%s WHERE skill_id=%s",
                           ((s.get("skill_key") or "").strip() or None, (s.get("name") or "").strip(), (s.get("description") or "").strip() or None, int(s.get("skill_id"))))
        db.commit(); db.close()
        return jsonify({"ok": True, "count": len(skills)})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500

# ================= PLAYER CHARACTERS =================
@admin_bp.route("/admin/add_player_character", methods=["POST"])
def add_player_character():
    if not require_admin(): return "Access Denied", 403
    db = get_db(); cursor = db.cursor()
    pid, cid = request.form.get("player_id"), request.form.get("character_id")
    if pid and cid:
        try:
            cursor.execute("INSERT INTO player_character (player_id,character_id) VALUES (%s,%s) ON CONFLICT DO NOTHING", (pid, cid))
            db.commit()
        except Exception: db.rollback()
    db.close()
    return redirect("/admin?tab=players")

@admin_bp.route("/admin/remove_player_character", methods=["POST"])
def remove_player_character():
    if not require_admin(): return "Access Denied", 403
    db = get_db(); cursor = db.cursor()
    pid, cid = request.form.get("player_id"), request.form.get("character_id")
    if pid and cid:
        cursor.execute("DELETE FROM player_character WHERE player_id=%s AND character_id=%s", (pid, cid))
        db.commit()
    db.close()
    return redirect("/admin?tab=players")
