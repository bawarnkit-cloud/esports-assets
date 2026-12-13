from flask import Flask, session
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__, static_folder=os.path.join(os.path.dirname(__file__), 'static'))

_secret_key = os.environ.get("SECRET_KEY")
if not _secret_key:
    raise RuntimeError(
        "SECRET_KEY environment variable is not set! "
        "Add SECRET_KEY=<random-string> to your .env file."
    )
app.secret_key = _secret_key
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024   # 10 MB limit
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 31536000

# ================= CONTEXT PROCESSOR =================
from helpers import get_db

@app.context_processor
def inject_user_avatar():
    if "user" in session:
        # Cache avatar flag in session so we don't hit DB on every request
        if "user_avatar" not in session:
            try:
                db = get_db(); cursor = db.cursor()
                cursor.execute("SELECT (avatar IS NOT NULL) AS has_avatar FROM users WHERE username=%s", (session["user"],))
                row = cursor.fetchone(); db.close()
                session["user_avatar"] = bool(row and row.get("has_avatar"))
            except Exception:
                session["user_avatar"] = False
        return dict(user_avatar=session.get("user_avatar", False))
    return dict()

# ================= BLUEPRINTS =================
from routes.images      import images_bp
from routes.auth        import auth_bp
from routes.api         import api_bp
from routes.public      import public_bp
from routes.tournaments import tournaments_bp
from routes.profile     import profile_bp
from routes.admin       import admin_bp

app.register_blueprint(images_bp)
app.register_blueprint(auth_bp)
app.register_blueprint(api_bp)
app.register_blueprint(public_bp)
app.register_blueprint(tournaments_bp)
app.register_blueprint(profile_bp)
app.register_blueprint(admin_bp)

# ================= RUN =================
if __name__ == '__main__':
    _debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    app.run(host='0.0.0.0', port=5000, debug=_debug)