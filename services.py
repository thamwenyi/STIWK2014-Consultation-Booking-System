"""Business logic. Routes call these functions; they hold the rules."""
from datetime import datetime

from extensions import db
from models import (ALLOWED_TRANSITIONS, APPROVED, CANCELLED, COMPLETED, PENDING,
                    REJECTED, ConsultationRequest, ConsultationSlot, User)


class ServiceError(Exception):
    """A rule was broken. The message is safe to show to the user."""


# ---------------------------------------------------------------- slots ----
def parse_slot_form(form):
    """Turn the HTML form values into Python objects, or raise ServiceError."""
    try:
        slot_date = datetime.strptime(form.get("slot_date", ""), "%Y-%m-%d").date()
        start = datetime.strptime(form.get("start_time", ""), "%H:%M").time()
        end = datetime.strptime(form.get("end_time", ""), "%H:%M").time()
    except ValueError:
        raise ServiceError("Please enter a valid date, start time and end time.")
    location = form.get("location", "").strip()
    return {"slot_date": slot_date, "start_time": start, "end_time": end, "location": location}


def validate_slot(lecturer_id, data, exclude_slot_id=None):
    """SCBS_02_02, 02_04, 02_05."""
    if not data["location"]:
        raise ServiceError("Please enter the location (room or office).")
    if data["end_time"] <= data["start_time"]:
        raise ServiceError("The end time must be after the start time.")
    if datetime.combine(data["slot_date"], data["start_time"]) <= datetime.now():
        raise ServiceError("A slot cannot be in the past.")
    others = ConsultationSlot.query.filter_by(lecturer_id=lecturer_id, slot_date=data["slot_date"])
    if exclude_slot_id:
        others = others.filter(ConsultationSlot.slot_id != exclude_slot_id)
    for other in others:
        if data["start_time"] < other.end_time and data["end_time"] > other.start_time:
            raise ServiceError("This slot overlaps with another one of your slots.")


def create_slot(lecturer_id, form):
    data = parse_slot_form(form)
    validate_slot(lecturer_id, data)
    slot = ConsultationSlot(lecturer_id=lecturer_id, **data)
    db.session.add(slot)
    db.session.commit()
    return slot


def get_own_slot(slot_id, lecturer_id):
    slot = db.session.get(ConsultationSlot, slot_id)
    if slot is None or slot.lecturer_id != lecturer_id:
        raise ServiceError("Slot not found.")
    return slot


def update_slot(slot_id, lecturer_id, form):
    slot = get_own_slot(slot_id, lecturer_id)
    if slot.is_booked:
        raise ServiceError("A booked slot cannot be edited.")
    data = parse_slot_form(form)
    validate_slot(lecturer_id, data, exclude_slot_id=slot.slot_id)
    for key, value in data.items():
        setattr(slot, key, value)
    db.session.commit()
    return slot


def delete_slot(slot_id, lecturer_id):
    slot = get_own_slot(slot_id, lecturer_id)
    if slot.is_booked:
        raise ServiceError("A booked slot cannot be deleted.")
    db.session.delete(slot)
    db.session.commit()


# ------------------------------------------------------------- booking ----
def available_slots(lecturer_id=None, slot_date=None):
    """SCBS_03_01 / 03_02: unbooked, future slots, optionally filtered."""
    query = ConsultationSlot.query.filter_by(is_booked=False)
    if lecturer_id:
        query = query.filter_by(lecturer_id=lecturer_id)
    if slot_date:
        query = query.filter_by(slot_date=slot_date)
    slots = query.order_by(ConsultationSlot.slot_date, ConsultationSlot.start_time).all()
    return [s for s in slots if s.start_dt > datetime.now()]


def book_slot(slot_id, student_id, purpose):
    """SCBS_03_03 / 03_04: save a Pending request and mark the slot as booked."""
    purpose = (purpose or "").strip()
    if not purpose:
        raise ServiceError("Please enter the purpose of your consultation.")
    slot = db.session.get(ConsultationSlot, slot_id)
    if slot is None:
        raise ServiceError("Slot not found.")
    request_row = ConsultationRequest(slot_id=slot.slot_id, student_id=student_id,
                                      purpose=purpose, status=PENDING)
    slot.is_booked = True
    db.session.add(request_row)
    db.session.commit()
    return request_row


def change_status(req, new_status):
    """Modification 1: the ONE place where a request's status is changed.

    It refuses any change that is not in ALLOWED_TRANSITIONS and frees the
    slot when a request is Rejected or Cancelled. Callers commit afterwards.
    """
    if new_status not in ALLOWED_TRANSITIONS.get(req.status, set()):
        raise ServiceError(
            f"A {req.status.capitalize()} request cannot be changed to {new_status.capitalize()}.")
    req.status = new_status
    if new_status in (REJECTED, CANCELLED):
        req.slot.is_booked = False


def student_requests(student_id):
    return (ConsultationRequest.query.filter_by(student_id=student_id)
            .order_by(ConsultationRequest.created_at.desc()).all())


def cancel_request(request_id, student_id):
    """SCBS_04_03 / 04_04: cancel a request and release the slot."""
    req = db.session.get(ConsultationRequest, request_id)
    if req is None or req.student_id != student_id:
        raise ServiceError("Request not found.")
    change_status(req, CANCELLED)
    db.session.commit()
    return req


# ---------------------------------------------------- lecturer requests ----
def lecturer_requests(lecturer_id, status=None):
    """SCBS_05_01: requests for my slots, optionally filtered by status."""
    query = (ConsultationRequest.query.join(ConsultationSlot)
             .filter(ConsultationSlot.lecturer_id == lecturer_id))
    if status:
        query = query.filter(ConsultationRequest.status == status)
    return query.order_by(ConsultationSlot.slot_date, ConsultationSlot.start_time).all()


def _own_request(request_id, lecturer_id):
    req = db.session.get(ConsultationRequest, request_id)
    if req is None or req.slot.lecturer_id != lecturer_id:
        raise ServiceError("Request not found.")
    return req


def approve_request(request_id, lecturer_id):
    """SCBS_05_02"""
    req = _own_request(request_id, lecturer_id)
    change_status(req, APPROVED)
    db.session.commit()
    return req


def reject_request(request_id, lecturer_id, reason=None):
    """SCBS_05_03: reject (optional reason) and make the slot available again."""
    req = _own_request(request_id, lecturer_id)
    change_status(req, REJECTED)
    req.reject_reason = (reason or "").strip() or None
    db.session.commit()
    return req


def complete_request(request_id, lecturer_id):
    """SCBS_05_04: Approved -> Completed, only after the start time has passed."""
    req = _own_request(request_id, lecturer_id)
    if req.status == APPROVED and req.slot.start_dt > datetime.now():
        raise ServiceError("You can only complete a consultation after its start time.")
    change_status(req, COMPLETED)
    db.session.commit()
    return req


def upcoming_for_lecturer(lecturer_id):
    """SCBS_05_07: approved consultations that have not started, in date/time order."""
    rows = lecturer_requests(lecturer_id, APPROVED)
    return [r for r in rows if r.slot.start_dt > datetime.now()]
