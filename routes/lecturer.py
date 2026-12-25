"""Lecturer pages."""
from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from auth_utils import role_required
from models import LECTURER, ConsultationSlot
import services
from services import ServiceError

lecturer_bp = Blueprint("lecturer", __name__)


@lecturer_bp.route("/dashboard")
@role_required(LECTURER)
def dashboard():
    return render_template("lecturer/dashboard.html", d=services.lecturer_dashboard(g.user.user_id))


# --------------------------------------------------------------- slots ----
@lecturer_bp.route("/slots")
@role_required(LECTURER)
def slots():
    """SCBS_02_06: all of my slots with Available / Booked."""
    my_slots = (ConsultationSlot.query.filter_by(lecturer_id=g.user.user_id)
                .order_by(ConsultationSlot.slot_date, ConsultationSlot.start_time).all())
    return render_template("lecturer/slots.html", slots=my_slots)


@lecturer_bp.route("/slots/new", methods=["GET", "POST"])
@role_required(LECTURER)
def create_slot():
    form = {}
    if request.method == "POST":
        form = request.form
        try:
            services.create_slot(g.user.user_id, request.form)
            flash("Consultation slot created.", "success")
            return redirect(url_for("lecturer.slots"))
        except ServiceError as e:
            flash(str(e), "error")
    return render_template("lecturer/slot_form.html", slot=None, form=form)


@lecturer_bp.route("/slots/<int:slot_id>/edit", methods=["GET", "POST"])
@role_required(LECTURER)
def edit_slot(slot_id):
    try:
        slot = services.get_own_slot(slot_id, g.user.user_id)
    except ServiceError as e:
        flash(str(e), "error")
        return redirect(url_for("lecturer.slots"))
    form = {}
    if request.method == "POST":
        form = request.form
        try:
            services.update_slot(slot_id, g.user.user_id, request.form)
            flash("Slot updated.", "success")
            return redirect(url_for("lecturer.slots"))
        except ServiceError as e:
            flash(str(e), "error")
    return render_template("lecturer/slot_form.html", slot=slot, form=form)


@lecturer_bp.route("/slots/<int:slot_id>/delete", methods=["POST"])
@role_required(LECTURER)
def delete_slot(slot_id):
    try:
        services.delete_slot(slot_id, g.user.user_id)
        flash("Slot deleted.", "success")
    except ServiceError as e:
        flash(str(e), "error")
    return redirect(url_for("lecturer.slots"))


# ------------------------------------------------------------ requests ----
@lecturer_bp.route("/requests")
@role_required(LECTURER)
def requests():
    status = request.args.get("status", "")
    rows = services.lecturer_requests(g.user.user_id, status or None)
    return render_template("lecturer/requests.html", requests=rows, status=status)


@lecturer_bp.route("/requests/<int:request_id>/approve", methods=["POST"])
@role_required(LECTURER)
def approve(request_id):
    try:
        services.approve_request(request_id, g.user.user_id)
        flash("Request approved.", "success")
    except ServiceError as e:
        flash(str(e), "error")
    return redirect(url_for("lecturer.requests"))


@lecturer_bp.route("/requests/<int:request_id>/reject", methods=["POST"])
@role_required(LECTURER)
def reject(request_id):
    try:
        services.reject_request(request_id, g.user.user_id, request.form.get("reason"))
        flash("Request rejected.", "success")
    except ServiceError as e:
        flash(str(e), "error")
    return redirect(url_for("lecturer.requests"))


@lecturer_bp.route("/requests/<int:request_id>/complete", methods=["POST"])
@role_required(LECTURER)
def complete(request_id):
    try:
        services.complete_request(request_id, g.user.user_id, request.form.get("notes"))
        flash("Consultation marked as completed.", "success")
    except ServiceError as e:
        flash(str(e), "error")
    return redirect(url_for("lecturer.requests"))


@lecturer_bp.route("/upcoming")
@role_required(LECTURER)
def upcoming():
    return render_template("lecturer/upcoming.html", requests=services.upcoming_for_lecturer(g.user.user_id))


@lecturer_bp.route("/requests/<int:request_id>/link", methods=["POST"])
@role_required(LECTURER)
def update_link(request_id):
    try:
        services.update_meeting_link(request_id, g.user.user_id, request.form.get("meeting_link"))
        flash("Meeting link updated.", "success")
    except ServiceError as e:
        flash(str(e), "error")
    return redirect(url_for("lecturer.requests"))


@lecturer_bp.route("/history")
@role_required(LECTURER)
def history():
    return render_template("lecturer/history.html", requests=services.history_for_lecturer(g.user.user_id))


@lecturer_bp.route("/requests/<int:request_id>/notes", methods=["POST"])
@role_required(LECTURER)
def save_notes(request_id):
    try:
        services.update_notes(request_id, g.user.user_id, request.form.get("notes"))
        flash("Notes saved.", "success")
    except ServiceError as e:
        flash(str(e), "error")
    return redirect(url_for("lecturer.history"))


@lecturer_bp.route("/calendar")
@role_required(LECTURER)
def calendar():
    week = services.week_start_of(request.args.get("week"))
    return render_template("calendar.html", cal=services.lecturer_calendar(g.user.user_id, week),
                           endpoint="lecturer.calendar")
