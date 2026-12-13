"""routes/api.py — JSON / redirect API endpoints."""

from flask import Blueprint, redirect, Response
from helpers import get_db, make_embed_url

api_bp = Blueprint("api", __name__)


@api_bp.route("/api/character_video/<int:id>")
def character_video(id):
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT video, video_url FROM game_character WHERE character_id=%s", (id,))
    row = cursor.fetchone()
    db.close()
    if not row:
        return "", 404

    video_url = row.get("video_url")
    if isinstance(video_url, memoryview):
        video_url = bytes(video_url)
    if isinstance(video_url, (bytes, bytearray)):
        try:
            video_url = video_url.decode("utf-8").strip() or None
        except Exception:
            video_url = None
    if video_url:
        return redirect(make_embed_url(video_url))

    video = row.get("video")
    if not video:
        return "", 404
    if isinstance(video, memoryview):
        video = bytes(video)
    return Response(video, mimetype="video/mp4",
                    headers={"Cache-Control": "public, max-age=86400", "Accept-Ranges": "bytes"})


@api_bp.route("/api/game_video/<int:id>")
def game_video(id):
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT video_url FROM game WHERE game_id=%s", (id,))
    row = cursor.fetchone()
    db.close()
    if not row:
        return "", 404
    if row.get("video_url"):
        return redirect(make_embed_url(row["video_url"]))
    return "", 404
