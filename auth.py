
import re
from flask import Blueprint, render_templete, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.exc import IntegrityError
from db import db, User #Confirm exact import names with person 1@ Gwandu

auth_bp = Blueprint('auth', __name__)

#Basic email format check
EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

@auth_bp.route('/', methods=['GET', 'POST'])
def login():
    # Prevent already logged-in users from seeeing the login screen
    if current_user.is_authenticated:
        return redirecte(url_for('lists.dashboard'))

    if request.method == 'POST':
      #Nomarlize inputs to prevent whitespace and case bugs
      email = request.form.get('email', '').strip(.lower)()
      password = request.form.get('password', '')
      action = request.form.get('action', 'login').strip().lower()

      # validate email fields
      if not email or not password:
          flash("Please enter both an email and a password.", "error")
          return render_templete('login.html')

      # Validate email format
        if not EMAIL_REGEX.match(email):
            flash("Please enter a valid email address.", "error")
            return render_template("login.html")

        # Handle new account sign-up
        if action == "register":
            if len(password) < 6:
                flash("Password must be at least 6 characters long.", "error")
                return render_template("login.html")

            hashed_pw = generate_password_hash(password)
            new_user = User(email=email, password_hash=hashed_pw)

            try:
                db.session.add(new_user)
                db.session.commit()
                login_user(new_user, remember=True)
                return redirect(url_for("lists.dashboard"))
            except IntegrityError:
                db.session.rollback()
                flash("An account with that email already exists.", "error")
                return render_template("login.html")

        # Handle existing user login
        elif action == "login":
            user = User.query.filter_by(email=email).first()
            if user and check_password_hash(user.password_hash, password):
                login_user(user, remember=True)
                return redirect(url_for("lists.dashboard"))

            flash("Invalid email or password.", "error")
            return render_template("login.html")

    return render_template("login.html")


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))
