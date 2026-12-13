"""helpers.py — Shared utilities used across all routes."""

import os
import base64
import hashlib
import re
from datetime import date

import psycopg2          # type: ignore
import psycopg2.extras   # type: ignore
from flask import request, redirect, Response, session
from dotenv import load_dotenv  # type: ignore

load_dotenv()


# ================= DATABASE =================

def get_db():
    db = psycopg2.connect(
        os.environ["DATABASE_URL"],
        cursor_factory=psycopg2.extras.RealDictCursor,
    )
    db.autocommit = False
    return db


# ================= IMAGE UTILITIES =================

def compress_image(file_bytes, max_size=(800, 800), quality=75):
    """Resize and compress image to keep it small for DB storage."""
    try:
        from PIL import Image  # type: ignore
        import io
        img = Image.open(io.BytesIO(file_bytes))

        buf = io.BytesIO()
        if img.mode in ('RGBA', 'LA') or (img.mode == 'P' and 'transparency' in img.info):
            img = img.convert("RGBA")
            img.thumbnail(max_size, Image.LANCZOS)
            img.save(buf, format="PNG", optimize=True)
        else:
            img = img.convert("RGB")
            img.thumbnail(max_size, Image.LANCZOS)
            img.save(buf, format="JPEG", quality=quality, optimize=True)

        return buf.getvalue()
    except Exception:
        return file_bytes  # fallback: use original if PIL fails


def blob_to_src(data):
    """Convert BLOB to full data URI (or pass through URL strings)."""
    if not data:
        return None
    if isinstance(data, memoryview):
        data = bytes(data)
    if isinstance(data, (bytes, bytearray)):
        mime = "image/png" if data[:4] == b'\x89PNG' else "image/jpeg"
        return f"data:{mime};base64,{base64.b64encode(data).decode('utf-8')}"
    if isinstance(data, str):
        return data
    return None


def _serve_blob(data, default_mime="image/jpeg"):
    """Return an HTTP response serving the image blob with ETag caching.
    If `data` is a URL string (or bytes holding one), redirect. If falsy, 404."""
    if not data:
        return "", 404
    if isinstance(data, str):
        return redirect(data)
    if isinstance(data, memoryview):
        data = bytes(data)
    if isinstance(data, (bytes, bytearray)):
        if len(data) < 2048 and data[:4] in (b'http', b'HTTP'):
            try:
                return redirect(bytes(data).decode("utf-8").strip())
            except UnicodeDecodeError:
                pass

        mime = "image/png" if data[:4] == b'\x89PNG' else default_mime
        etag = hashlib.md5(data).hexdigest()

        if request.headers.get('If-None-Match') == etag:
            return Response(status=304)

        return Response(bytes(data), mimetype=mime, headers={
            "Cache-Control": "public, max-age=604800, stale-while-revalidate=86400",
            "ETag": etag
        })
    return "", 404


# ================= VIDEO UTILITIES =================

def make_embed_url(url):
    """Convert YouTube / youtu.be watch URLs to embed URLs. Other URLs pass through."""
    if not url:
        return url
    yt = re.search(r'(?:youtube\.com/watch\?.*v=|youtu\.be/)([A-Za-z0-9_-]{11})', url)
    if yt:
        return f"https://www.youtube.com/embed/{yt.group(1)}"
    return url


# ================= USER HELPERS =================

def get_user_id(cursor, username):
    cursor.execute("SELECT user_id FROM users WHERE username=%s", (username,))
    u = cursor.fetchone()
    return u["user_id"] if u else None


def get_user_favorites(cursor, user_id):
    cursor.execute("SELECT item_type, item_id FROM favorite WHERE user_id=%s", (user_id,))
    favs = {"team": set(), "player": set(), "game": set()}
    for f in cursor.fetchall():
        if f["item_type"] in favs:
            favs[f["item_type"]].add(f["item_id"])
    return favs


# ================= STAT LABELS =================

def get_stat_labels(genre, type="player"):
    if type == "player":
        if genre == "FPS":
            return ['Aim', 'Game Sense', 'Teamwork', 'Clutch', 'Mechanics', 'Utility']
        elif genre in ("MOBA", "Action RPG"):
            return ['Farming', 'Teamfight', 'Objectives', 'Laning', 'Vision', 'Mechanics']
        elif genre == "Battle Royale":
            return ['Survival', 'Aim', 'Positioning', 'Rotation', 'Teamwork', 'Looting']
    else:  # team
        if genre == "FPS":
            return ['Offense', 'Defense', 'Teamwork', 'Strategy', 'Consistency', 'Clutch']
        elif genre in ("MOBA", "Action RPG"):
            return ['Drafting', 'Early Game', 'Late Game', 'Teamfight', 'Macro', 'Execution']
        elif genre == "Battle Royale":
            return ['Placement', 'Kills', 'Rotation', 'Adaptability', 'Consistency', 'Aggression']

    return ['Stat 1', 'Stat 2', 'Stat 3', 'Stat 4', 'Stat 5', 'Stat 6']
