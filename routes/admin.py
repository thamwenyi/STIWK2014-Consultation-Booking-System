"""Administrator: create / edit / deactivate accounts (SCBS_01_08)."""
from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash

from auth_utils import role_required
from extensions import db
from models import ADMIN, LECTURER, STUDENT, User

admin_bp = Blueprint("admin", __name__)
ROLES = [STUDENT, LECTURER, ADMIN]


@admin_bp.route("/users")
@role_required(ADMIN)
def users():
    role = request.args.get("role", "")
    query = User.query.order_by(User.role, User.name)
    if role in ROLES:
        query = query.filter_by(role=role)
    return render_template("admin/users.html", users=query.all(), role=role, roles=ROLES)


def _read_form(user=None):
    """Read and validate the account form. Returns (data, error)."""
    f = request.form
    data = {
        "name": f.get("name", "").strip(),
        "email": f.get("email", "").strip().lower(),
        "role": f.get("role", ""),
        "matric_no": f.get("matric_no", "").strip() or None,
        "staff_no": f.get("staff_no", "").strip() or None,
        "password": f.get("password", ""),
    }
    if not data["name"] or not data["email"]:
        return data, "Name and email are required."
    if data["role"] not in ROLES:
        return data, "Please choose a valid role."
    if data["role"] == STUDENT and not data["matric_no"]:
        return data, "A student needs a matric number."
    if data["role"] == LECTURER and not data["staff_no"]:
        return data, "A lecturer needs a staff number."
    if user is None and len(data["password"]) < 8:
        return data, "The password must be at least 8 characters."
    if user is not None and data["password"] and len(data["password"]) < 8:
        return data, "The new password must be at least 8 characters."
    # keep only the ID that matches the role
    if data["role"] != STUDENT:
        data["matric_no"] = None
    if data["role"] != LECTURER:
        data["staff_no"] = None
    return data, None


@admin_bp.route("/users/new", methods=["GET", "POST"])
@role_required(ADMIN)
def create_user():
    form = {}
    if request.method == "POST":
        data, error = _read_form()
        form = data
        if error:
            flash(error, "error")
        else:
            user = User(name=data["name"], email=data["email"], role=data["role"],
                        matric_no=data["matric_no"], staff_no=data["staff_no"],
                        password_hash=generate_password_hash(data["password"]))
            db.session.add(user)
            try:
                db.session.commit()
                flash(f"Account for {user.name} created.", "success")
                return redirect(url_for("admin.users"))
            except IntegrityError:
                db.session.rollback()
                flash("That email, matric number or staff number is already in use.", "error")
    return render_template("admin/user_form.html", user=None, form=form, roles=ROLES)


@admin_bp.route("/users/<int:user_id>/edit", methods=["GET", "POST"])
@role_required(ADMIN)
def edit_user(user_id):
    user = db.session.get(User, user_id) or abort(404)
    form = {}
    if request.method == "POST":
        data, error = _read_form(user)
        form = data
        if error:
            flash(error, "error")
        else:
            user.name, user.email, user.role = data["name"], data["email"], data["role"]
            user.matric_no, user.staff_no = data["matric_no"], data["staff_no"]
            if data["password"]:
                user.password_hash = generate_password_hash(data["password"])
            try:
                db.session.commit()
                flash("Account updated.", "success")
                return redirect(url_for("admin.users"))
            except IntegrityError:
                db.session.rollback()
                flash("That email, matric number or staff number is already in use.", "error")
    return render_template("admin/user_form.html", user=user, form=form, roles=ROLES)


@admin_bp.route("/users/<int:user_id>/toggle", methods=["POST"])
@role_required(ADMIN)
def toggle_user(user_id):
    user = db.session.get(User, user_id) or abort(404)
    if user.user_id == g.user.user_id:
        flash("You cannot deactivate your own account.", "error")
    else:
        user.is_active = not user.is_active
        db.session.commit()
        flash(f"{user.name} is now {'active' if user.is_active else 'deactivated'}.", "success")
    return redirect(url_for("admin.users"))
