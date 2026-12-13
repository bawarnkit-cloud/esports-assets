"""routes/profile.py — User profile, avatar upload, favorites."""

from flask import Blueprint, render_template, request, redirect, session, flash
from helpers import get_db, get_user_id, compress_image

profile_bp = Blueprint("profile", __name__)


# ================= PROFILE =================

@profile_bp.route("/profile")
def profile():
    if "user" not in session:
        return redirect("/login")

    db = get_db()
    cursor = db.cursor()

    cursor.execute("SELECT * FROM users WHERE username=%s", (session["user"],))
    user = cursor.fetchone()
    user_id = user["user_id"] if user else None
    if user:
        user["avatar"] = bool(user.get("avatar"))

    fav_teams, fav_players, fav_games = [], [], []

    if user_id:
        cursor.execute("""
            SELECT t.team_id, t.team_name, t.logo
            FROM favorite f JOIN team t ON f.item_id = t.team_id
            WHERE f.user_id=%s AND f.item_type='team'
        """, (user_id,))
        fav_teams = cursor.fetchall()
        for t in fav_teams:
            t["logo"] = bool(t.get("logo"))

        cursor.execute("""
            SELECT p.player_id, p.nickname, p.role, p.image, t.team_name
            FROM favorite f
            JOIN player p ON f.item_id = p.player_id
            LEFT JOIN team t ON p.team_id = t.team_id
            WHERE f.user_id=%s AND f.item_type='player'
        """, (user_id,))
        fav_players = cursor.fetchall()
        for p in fav_players:
            p["image"] = bool(p.get("image"))

        cursor.execute("""
            SELECT g.game_id, g.game_name, g.game_logo
            FROM favorite f JOIN game g ON f.item_id = g.game_id
            WHERE f.user_id=%s AND f.item_type='game'
        """, (user_id,))
        fav_games = cursor.fetchall()
        for g in fav_games:
            g["game_logo"] = bool(g.get("game_logo"))

    db.close()

    return render_template("profile.html",
        user=user,
        fav_teams=fav_teams,
        fav_players=fav_players,
        fav_games=fav_games,
    )


@profile_bp.route("/profile/upload_avatar", methods=["POST"])
def upload_avatar():
    if "user" not in session:
        return redirect("/login")
    file = request.files.get("avatar")
    if not file or file.filename == "":
        flash("กรุณาเลือกรูปภาพ", "error")
        return redirect("/profile")
    img_data = file.read()
    if len(img_data) > 5 * 1024 * 1024:
        flash("รูปภาพใหญ่เกินไป (สูงสุด 5MB)", "error")
        return redirect("/profile")
    db = get_db()
    cursor = db.cursor()
    cursor.execute("UPDATE users SET avatar=%s WHERE username=%s", (img_data, session["user"]))
    db.commit()
    db.close()
    flash("เปลี่ยนรูปโปรไฟล์สำเร็จ ✓", "success")
    return redirect("/profile")


@profile_bp.route("/profile/edit", methods=["POST"])
def edit_profile():
    if "user" not in session:
        return redirect("/login")

    display_name = request.form.get("display_name", "").strip()
    bio          = request.form.get("bio", "").strip()
    new_password = request.form.get("new_password", "").strip()

    avatar_data = None
    avatar_file = request.files.get("avatar")
    if avatar_file and avatar_file.filename:
        avatar_data = compress_image(avatar_file.read())

    db = get_db()
    cursor = db.cursor()

    if avatar_data and new_password:
        cursor.execute(
            "UPDATE users SET display_name=%s, bio=%s, password=%s, avatar=%s WHERE username=%s",
            (display_name or None, bio or None, new_password, avatar_data, session["user"])
        )
    elif avatar_data:
        cursor.execute(
            "UPDATE users SET display_name=%s, bio=%s, avatar=%s WHERE username=%s",
            (display_name or None, bio or None, avatar_data, session["user"])
        )
    elif new_password:
        cursor.execute(
            "UPDATE users SET display_name=%s, bio=%s, password=%s WHERE username=%s",
            (display_name or None, bio or None, new_password, session["user"])
        )
    else:
        cursor.execute(
            "UPDATE users SET display_name=%s, bio=%s WHERE username=%s",
            (display_name or None, bio or None, session["user"])
        )

    db.commit()
    db.close()
    flash("อัพเดทโปรไฟล์สำเร็จ ✓", "success")
    return redirect("/profile")


# ================= FAVORITES =================

@profile_bp.route("/favorite/<item_type>/<int:item_id>", methods=["POST"])
def toggle_favorite(item_type, item_id):
    if "user" not in session:
        return redirect("/login")
    if item_type not in ("team", "player", "game"):
        return redirect("/")

    db = get_db()
    cursor = db.cursor()
    user_id = get_user_id(cursor, session["user"])

    if user_id:
        cursor.execute(
            "SELECT favorite_id FROM favorite WHERE user_id=%s AND item_type=%s AND item_id=%s",
            (user_id, item_type, item_id)
        )
        existing = cursor.fetchone()
        if existing:
            cursor.execute("DELETE FROM favorite WHERE favorite_id=%s", (existing["favorite_id"],))
        else:
            cursor.execute(
                "INSERT INTO favorite (user_id, item_type, item_id) VALUES (%s, %s, %s)",
                (user_id, item_type, item_id)
            )
        db.commit()
    db.close()

    next_url = request.form.get("next", "/")
    return redirect(next_url)
