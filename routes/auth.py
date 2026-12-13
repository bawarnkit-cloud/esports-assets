"""routes/auth.py — Login, Register, Logout."""

from flask import Blueprint, render_template, request, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash
from helpers import get_db

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT * FROM users WHERE username=%s", (username,))
        user = cursor.fetchone()

        if user:
            stored = user["password"] or ""
            # Support both hashed (pbkdf2/scrypt) and legacy plaintext passwords
            if stored.startswith(("pbkdf2:", "scrypt:")):
                authenticated = check_password_hash(stored, password)
            else:
                # Legacy plaintext — compare directly, then upgrade hash
                authenticated = (stored == password)
                if authenticated:
                    new_hash = generate_password_hash(password)
                    cursor.execute(
                        "UPDATE users SET password=%s WHERE username=%s",
                        (new_hash, username)
                    )
                    db.commit()
        else:
            authenticated = False

        db.close()
        if authenticated:
            session["user"] = user["username"]
            session["role"] = user["role"]
            return redirect("/admin" if user["role"] == "admin" else "/")
        else:
            return render_template("login.html", error="Invalid username or password.")
    return render_template("login.html")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        password_confirm = request.form.get("password_confirm", "")

        if not username or not password or not password_confirm:
            return render_template("register.html", error="Please fill out all fields.")

        if password != password_confirm:
            return render_template("register.html", error="Passwords do not match!")

        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT * FROM users WHERE username=%s", (username,))
        if cursor.fetchone():
            db.close()
            return render_template("register.html", error="Username already exists!")

        try:
            hashed_password = generate_password_hash(password)
            cursor.execute(
                "INSERT INTO users (username, password, role) VALUES (%s, %s, 'user')",
                (username, hashed_password)
            )
            db.commit()
            db.close()
            return render_template("login.html", success="Account created successfully! Please log in.")
        except Exception:
            db.rollback()
            db.close()
            return render_template("register.html", error="An error occurred during registration.")

    return render_template("register.html")


@auth_bp.route("/logout")
def logout():
    session.clear()
    return redirect("/login")
