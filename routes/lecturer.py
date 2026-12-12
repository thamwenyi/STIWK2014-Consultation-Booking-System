"""Lecturer pages."""
from flask import Blueprint, render_template

from auth_utils import role_required
from models import LECTURER

lecturer_bp = Blueprint("lecturer", __name__)


@lecturer_bp.route("/dashboard")
@role_required(LECTURER)
def dashboard():
    return render_template("lecturer/dashboard.html")
