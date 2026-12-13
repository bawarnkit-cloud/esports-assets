"""routes/images.py — All /img/* image-serving routes."""

from flask import Blueprint, request, session
from helpers import get_db, _serve_blob

images_bp = Blueprint("images", __name__)


@images_bp.route("/img/team_logo/<int:id>")
def img_team_logo(id):
    db = get_db(); c = db.cursor()
    c.execute("SELECT logo FROM team WHERE team_id=%s", (id,))
    r = c.fetchone(); db.close()
    return _serve_blob(r and r.get("logo"), "image/png")


@images_bp.route("/img/player/<int:id>")
def img_player(id):
    db = get_db(); c = db.cursor()
    c.execute("SELECT image FROM player WHERE player_id=%s", (id,))
    r = c.fetchone(); db.close()
    return _serve_blob(r and r.get("image"))


@images_bp.route("/img/player_cover/<int:id>")
def img_player_cover(id):
    db = get_db(); c = db.cursor()
    c.execute("SELECT cover_image FROM player WHERE player_id=%s", (id,))
    r = c.fetchone(); db.close()
    return _serve_blob(r and r.get("cover_image"))


@images_bp.route("/img/player_eq/<int:id>/<col>")
def img_player_eq(id, col):
    allowed = {"mouse_img", "keyboard_img", "headset_img", "mousepad_img", "monitor_img"}
    if col not in allowed:
        return "", 404
    db = get_db(); c = db.cursor()
    c.execute(f"SELECT {col} FROM player WHERE player_id=%s", (id,))
    r = c.fetchone(); db.close()
    return _serve_blob(r and r.get(col), "image/png")


@images_bp.route("/img/game_logo/<int:id>")
def img_game_logo(id):
    db = get_db(); c = db.cursor()
    c.execute("SELECT game_logo FROM game WHERE game_id=%s", (id,))
    r = c.fetchone(); db.close()
    return _serve_blob(r and r.get("game_logo"), "image/png")


@images_bp.route("/img/tournament_bg/<int:id>")
def img_tournament_bg(id):
    db = get_db(); c = db.cursor()
    c.execute("SELECT background_image FROM tournament WHERE tournament_id=%s", (id,))
    r = c.fetchone(); db.close()
    return _serve_blob(r and r.get("background_image"))


@images_bp.route("/img/character/<int:id>")
def img_character(id):
    db = get_db(); c = db.cursor()
    c.execute("SELECT image FROM game_character WHERE character_id=%s", (id,))
    r = c.fetchone(); db.close()
    return _serve_blob(r and r.get("image"), "image/png")


@images_bp.route("/img/skill/<int:id>")
def img_skill(id):
    db = get_db(); c = db.cursor()
    c.execute("SELECT image FROM character_skill WHERE skill_id=%s", (id,))
    r = c.fetchone(); db.close()
    return _serve_blob(r and r.get("image"), "image/png")


@images_bp.route("/img/avatar/<int:id>")
def img_avatar(id):
    db = get_db(); c = db.cursor()
    c.execute("SELECT avatar FROM users WHERE user_id=%s", (id,))
    r = c.fetchone(); db.close()
    return _serve_blob(r and r.get("avatar"), "image/png")


@images_bp.route("/img/my_avatar")
def img_my_avatar():
    if "user" not in session:
        return "", 404
    db = get_db(); c = db.cursor()
    c.execute("SELECT avatar FROM users WHERE username=%s", (session["user"],))
    r = c.fetchone(); db.close()
    return _serve_blob(r and r.get("avatar"), "image/png")
