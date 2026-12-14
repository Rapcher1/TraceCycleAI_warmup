import re

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user
from psycopg2.errors import UniqueViolation
from psycopg2.extras import RealDictCursor
from werkzeug.security import check_password_hash, generate_password_hash

from db import get_db
from models import User

auth_bp = Blueprint("auth", __name__)
EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@auth_bp.route("/", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("lists.dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        action = request.form.get("action", "login").strip().lower()

        if not email or not password:
            flash("Please enter both an email and a password.", "error")
            return render_template("login.html")

        if not EMAIL_REGEX.match(email):
            flash("Please enter a valid email address.", "error")
            return render_template("login.html")

        if action == "register":
            if len(password) < 6:
                flash("Password must be at least 6 characters long.", "error")
                return render_template("login.html")

            conn = get_db()
            try:
                with conn:
                    with conn.cursor(cursor_factory=RealDictCursor) as cur:
                        cur.execute(
                            "INSERT INTO users (email, password_hash) "
                            "VALUES (%s, %s) RETURNING id, email",
                            (email, generate_password_hash(password)),
                        )
                        row = cur.fetchone()
            except UniqueViolation:
                flash("An account with that email already exists.", "error")
                return render_template("login.html")

            login_user(User(row["id"], row["email"]), remember=True)
            return redirect(url_for("lists.dashboard"))

        if action == "login":
            conn = get_db()
            with conn:
                with conn.cursor(cursor_factory=RealDictCursor) as cur:
                    cur.execute(
                        "SELECT id, email, password_hash FROM users WHERE email = %s",
                        (email,),
                    )
                    row = cur.fetchone()

            if row and check_password_hash(row["password_hash"], password):
                login_user(User(row["id"], row["email"]), remember=True)
                return redirect(url_for("lists.dashboard"))

            flash("Invalid email or password.", "error")
            return render_template("login.html")

        flash("Invalid action.", "error")
        return render_template("login.html")

    return render_template("login.html")


@auth_bp.post("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))
