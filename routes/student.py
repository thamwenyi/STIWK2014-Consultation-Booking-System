"""Student pages."""
from flask import Blueprint, render_template

from auth_utils import role_required
from models import STUDENT

student_bp = Blueprint("student", __name__)


@student_bp.route("/dashboard")
@role_required(STUDENT)
def dashboard():
    return render_template("student/dashboard.html")
