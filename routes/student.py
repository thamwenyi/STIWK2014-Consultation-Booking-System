"""Student pages."""
from datetime import datetime

from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from auth_utils import role_required
from extensions import db
from models import LECTURER, STUDENT, ConsultationSlot, User
import services
from services import ServiceError

student_bp = Blueprint("student", __name__)


@student_bp.route("/dashboard")
@role_required(STUDENT)
def dashboard():
    return render_template("student/dashboard.html", d=services.student_dashboard(g.user.user_id))


@student_bp.route("/slots")
@role_required(STUDENT)
def slots():
    """Step 1 of 3: browse and filter available slots."""
    lecturer_id = request.args.get("lecturer_id", type=int)
    date_text = request.args.get("slot_date", "")
    slot_date = None
    if date_text:
        try:
            slot_date = datetime.strptime(date_text, "%Y-%m-%d").date()
        except ValueError:
            flash("Please enter a valid date.", "error")
    lecturers = User.query.filter_by(role=LECTURER, is_active=True).order_by(User.name).all()
    return render_template("student/slots.html", slots=services.available_slots(lecturer_id, slot_date),
                           lecturers=lecturers, lecturer_id=lecturer_id, slot_date=date_text)


@student_bp.route("/slots/<int:slot_id>/request", methods=["GET", "POST"])
@role_required(STUDENT)
def request_slot(slot_id):
    """Step 2 of 3: enter the purpose. Step 3: confirm (submit)."""
    slot = db.session.get(ConsultationSlot, slot_id)
    if slot is None:
        flash("Slot not found.", "error")
        return redirect(url_for("student.slots"))
    if request.method == "GET" and slot.is_booked:
        flash(services.SLOT_TAKEN, "error")
        return redirect(url_for("student.slots"))
    if request.method == "POST":
        try:
            services.book_slot(slot_id, g.user.user_id, request.form.get("purpose"))
            flash("Your consultation request has been submitted and is Pending.", "success")
            return redirect(url_for("student.my_requests"))
        except ServiceError as e:
            flash(str(e), "error")
            if str(e) == services.SLOT_TAKEN:
                return redirect(url_for("student.slots"))
    return render_template("student/request_form.html", slot=slot)


@student_bp.route("/requests")
@role_required(STUDENT)
def my_requests():
    return render_template("student/requests.html", requests=services.student_requests(g.user.user_id))


@student_bp.route("/requests/<int:request_id>/cancel", methods=["POST"])
@role_required(STUDENT)
def cancel(request_id):
    try:
        services.cancel_request(request_id, g.user.user_id)
        flash("Your request has been cancelled.", "success")
    except ServiceError as e:
        flash(str(e), "error")
    return redirect(url_for("student.my_requests"))


@student_bp.route("/history")
@role_required(STUDENT)
def history():
    return render_template("student/history.html", requests=services.history_for_student(g.user.user_id))


@student_bp.route("/calendar")
@role_required(STUDENT)
def calendar():
    week = services.week_start_of(request.args.get("week"))
    return render_template("calendar.html", cal=services.student_calendar(g.user.user_id, week),
                           endpoint="student.calendar")
