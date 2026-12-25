"""Notification centre shared by students and lecturers (SCBS_06_04)."""
from flask import Blueprint, g, redirect, render_template, url_for

import services
from auth_utils import login_required

notifications_bp = Blueprint("notifications", __name__)


@notifications_bp.route("/notifications")
@login_required
def index():
    return render_template("notifications.html", items=services.notifications_for(g.user.user_id))


@notifications_bp.route("/notifications/read-all", methods=["POST"])
@login_required
def read_all():
    services.mark_all_read(g.user.user_id)
    return redirect(url_for("notifications.index"))
