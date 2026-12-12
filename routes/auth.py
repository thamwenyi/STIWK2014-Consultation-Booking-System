"""Login, logout and change password (SCBS_01_01 - SCBS_01_07)."""
from flask import (Blueprint, flash, g, redirect, render_template, request,
                   session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

from auth_utils import home_endpoint, login_required
from extensions import db
from models import User

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if g.user:
        return redirect(url_for(home_endpoint(g.user)))
    if request.method == "POST":
        login_id = request.form.get("login_id", "").strip()
        password = request.form.get("password", "")
        # SCBS_01_04: reject empty fields
        if not login_id or not password:
            flash("Please enter both your user ID/email and password.", "error")
            return render_template("login.html", login_id=login_id)
        user = User.query.filter(
            (User.email == login_id) | (User.matric_no == login_id) | (User.staff_no == login_id)
        ).first()
        # SCBS_01_03: one generic message so we do not reveal which part was wrong
        if user is None or not user.is_active or not check_password_hash(user.password_hash, password):
            flash("Invalid user ID/email or password.", "error")
            return render_template("login.html", login_id=login_id)
        session.clear()
        session.permanent = True          # enables the 30-minute inactivity timeout
        session["user_id"] = user.user_id
        return redirect(url_for(home_endpoint(user)))
    return render_template("login.html", login_id="")


@auth_bp.route("/logout", methods=["POST", "GET"])
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("auth.login"))


@auth_bp.route("/change-password", methods=["GET", "POST"])
@login_required
def change_password():
    if request.method == "POST":
        old = request.form.get("old_password", "")
        new = request.form.get("new_password", "")
        confirm = request.form.get("confirm_password", "")
        if not check_password_hash(g.user.password_hash, old):
            flash("Your current password is incorrect.", "error")
        elif len(new) < 8:
            flash("The new password must be at least 8 characters.", "error")
        elif new != confirm:
            flash("The new passwords do not match.", "error")
        else:
            g.user.password_hash = generate_password_hash(new)
            db.session.commit()
            flash("Password changed successfully.", "success")
            return redirect(url_for(home_endpoint(g.user)))
    return render_template("change_password.html")
