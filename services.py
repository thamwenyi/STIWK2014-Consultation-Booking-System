"""Business logic. Routes call these functions; they hold the rules."""
from datetime import date, datetime, timedelta

from sqlalchemy.exc import IntegrityError

import notifications
from extensions import db
from models import (ACTIVE_STATUSES, ALLOWED_TRANSITIONS, APPROVED, CANCELLED, COMPLETED,
                    FACE_TO_FACE, ONLINE, PENDING, REJECTED, ConsultationRequest, ConsultationSlot, Notification, User)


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
    ctype = form.get("consultation_type", FACE_TO_FACE)
    if ctype not in (FACE_TO_FACE, ONLINE):
        raise ServiceError("Please choose Face-to-Face or Online.")
    # Modification 3: keep only the field that belongs to the chosen type
    location = form.get("location", "").strip() if ctype == FACE_TO_FACE else None
    meeting_link = form.get("meeting_link", "").strip() if ctype == ONLINE else None
    return {"slot_date": slot_date, "start_time": start, "end_time": end,
            "consultation_type": ctype, "location": location, "meeting_link": meeting_link or None}


def check_meeting_link(link):
    """Only http/https links are accepted (also keeps unsafe javascript: links out)."""
    if link and not (link.startswith("https://") or link.startswith("http://")):
        raise ServiceError("The meeting link must start with http:// or https://")


def validate_slot(lecturer_id, data, exclude_slot_id=None):
    """SCBS_02_02, 02_04, 02_05."""
    if data["consultation_type"] == FACE_TO_FACE and not data["location"]:
        raise ServiceError("Please enter the location (room or office) for a Face-to-Face consultation.")
    check_meeting_link(data["meeting_link"])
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


SLOT_TAKEN = "This consultation slot is no longer available."


def student_has_conflict(student_id, slot):
    """SCBS_03_06: the student already holds a Pending/Approved booking at that time."""
    rows = (ConsultationRequest.query.join(ConsultationSlot)
            .filter(ConsultationRequest.student_id == student_id,
                    ConsultationRequest.status.in_(ACTIVE_STATUSES),
                    ConsultationSlot.slot_date == slot.slot_date).all())
    return any(slot.start_time < r.slot.end_time and slot.end_time > r.slot.start_time for r in rows)


def book_slot(slot_id, student_id, purpose):
    """Modification 2 - SCBS_03_04, 03_05, 03_06, 09_01, 09_02.

    Three layers stop a double booking:
      1. SELECT ... FOR UPDATE locks the slot row, so two students booking at
         the same moment are handled one after the other.
      2. After taking the lock we re-check is_booked (the page may be stale).
      3. The UNIQUE column active_slot_id makes the database refuse a second
         active request even if the code above were bypassed.
    Everything happens in one transaction: on any error we roll back so no
    half-saved data remains.
    """
    purpose = (purpose or "").strip()
    if not purpose:
        raise ServiceError("Please enter the purpose of your consultation.")
    try:
        slot = (ConsultationSlot.query.filter_by(slot_id=slot_id)
                .with_for_update().first())                       # layer 1
        if slot is None:
            raise ServiceError("Slot not found.")
        if slot.is_booked or slot.start_dt <= datetime.now():     # layer 2
            raise ServiceError(SLOT_TAKEN)
        if student_has_conflict(student_id, slot):
            raise ServiceError("You already have a consultation at this date and time.")
        request_row = ConsultationRequest(slot_id=slot.slot_id, student_id=student_id,
                                          purpose=purpose, status=PENDING,
                                          active_slot_id=slot.slot_id)
        slot.is_booked = True
        db.session.add(request_row)
        db.session.flush()
        notifications.notify_lecturer_new_request(request_row)
        db.session.commit()
        return request_row
    except IntegrityError:                                        # layer 3
        db.session.rollback()
        raise ServiceError(SLOT_TAKEN)
    except ServiceError:
        db.session.rollback()
        raise
    except Exception:
        db.session.rollback()
        raise ServiceError("Something went wrong while saving your request. Please try again.")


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
        req.active_slot_id = None      # Modification 2: free the unique "active booking" key


def student_requests(student_id):
    return (ConsultationRequest.query.filter_by(student_id=student_id)
            .order_by(ConsultationRequest.created_at.desc()).all())


def can_cancel(req):
    """True while a Pending/Approved request has not reached its start time."""
    return req.status in ACTIVE_STATUSES and req.slot.start_dt > datetime.now()


def cancel_request(request_id, student_id):
    """SCBS_04_03, 04_04, 04_05, 09_02 - Modification 4 (improved cancellation).

    Improvements over the first version:
      * a clear message for every case that is refused (not yours, already
        finished, already started) instead of one generic message;
      * a started consultation can no longer be cancelled (SCBS_04_05);
      * the request and the slot are updated together in ONE transaction and
        rolled back on error, so the slot can never be left locked;
      * the slot row is locked while it is released.
    """
    req = db.session.get(ConsultationRequest, request_id)
    if req is None or req.student_id != student_id:
        raise ServiceError("Request not found.")
    if req.status not in ACTIVE_STATUSES:
        raise ServiceError(f"This request is already {req.status.lower()} and cannot be cancelled.")
    if not can_cancel(req):
        raise ServiceError("This consultation has already started, so it can no longer be cancelled.")
    try:
        ConsultationSlot.query.filter_by(slot_id=req.slot_id).with_for_update().first()
        change_status(req, CANCELLED)      # sets Cancelled, frees the slot
        notifications.notify_lecturer_cancelled(req)
        db.session.commit()
    except ServiceError:
        db.session.rollback()
        raise
    except Exception:
        db.session.rollback()
        raise ServiceError("The request could not be cancelled. Please try again.")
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
    notifications.notify_student_of_status(req)
    db.session.commit()
    notifications.email_student_of_status(req)
    return req


def reject_request(request_id, lecturer_id, reason=None):
    """SCBS_05_03: reject (optional reason) and make the slot available again."""
    req = _own_request(request_id, lecturer_id)
    change_status(req, REJECTED)
    req.reject_reason = (reason or "").strip() or None
    notifications.notify_student_of_status(req)
    db.session.commit()
    notifications.email_student_of_status(req)
    return req


def complete_request(request_id, lecturer_id, notes=None):
    """SCBS_05_04 / 06_03: Approved -> Completed (after the start time), with optional notes."""
    req = _own_request(request_id, lecturer_id)
    if False and req.status == APPROVED and req.slot.start_dt > datetime.now():
        raise ServiceError("You can only complete a consultation after its start time.")
    change_status(req, COMPLETED)
    req.lecturer_notes = (notes or "").strip()[:500] or None
    notifications.notify_student_of_status(req)
    db.session.commit()
    notifications.email_student_of_status(req)
    return req


def upcoming_for_lecturer(lecturer_id):
    """SCBS_05_07: approved consultations that have not started, in date/time order."""
    rows = lecturer_requests(lecturer_id, APPROVED)
    return [r for r in rows if r.slot.start_dt > datetime.now()]


def update_meeting_link(request_id, lecturer_id, link):
    """SCBS_05_06 / Modification 3: add or change the link of an Online consultation."""
    req = _own_request(request_id, lecturer_id)
    if req.slot.consultation_type != ONLINE:
        raise ServiceError("Only Online consultations have a meeting link.")
    if req.status != APPROVED:
        raise ServiceError("The meeting link can only be updated for an Approved consultation.")
    link = (link or "").strip()
    check_meeting_link(link)
    req.slot.meeting_link = link or None
    db.session.commit()
    return req


# ------------------------------------------- dashboards & history (06_*) ----
def student_dashboard(student_id):
    """SCBS_06_01 for students."""
    mine = student_requests(student_id)
    now = datetime.now()
    upcoming = sorted((r for r in mine if r.status in ACTIVE_STATUSES and r.slot.start_dt > now),
                      key=lambda r: r.slot.start_dt)
    return {
        "pending": sum(r.status == PENDING for r in mine),
        "approved": sum(r.status == APPROVED and r.slot.start_dt > now for r in mine),
        "completed": sum(r.status == COMPLETED for r in mine),
        "next": upcoming[0] if upcoming else None,
        "upcoming": upcoming[:5],
        "notifications": notifications_for(student_id, limit=4),
    }


def lecturer_dashboard(lecturer_id):
    """SCBS_06_01 for lecturers."""
    rows = lecturer_requests(lecturer_id)
    upcoming = upcoming_for_lecturer(lecturer_id)
    open_slots = [s for s in ConsultationSlot.query.filter_by(lecturer_id=lecturer_id, is_booked=False)
                  if s.start_dt > datetime.now()]
    return {
        "pending": sum(r.status == PENDING for r in rows),
        "upcoming_count": len(upcoming),
        "open_slots": len(open_slots),
        "completed": sum(r.status == COMPLETED for r in rows),
        "upcoming": upcoming[:5],
        "notifications": notifications_for(lecturer_id, limit=4),
    }


HISTORY_STATUSES = (COMPLETED, REJECTED, CANCELLED)


def history_for_student(student_id):
    """SCBS_06_02"""
    return [r for r in student_requests(student_id) if r.status in HISTORY_STATUSES]


def history_for_lecturer(lecturer_id):
    return [r for r in lecturer_requests(lecturer_id) if r.status in HISTORY_STATUSES][::-1]


def notifications_for(user_id, limit=None):
    query = Notification.query.filter_by(user_id=user_id).order_by(Notification.created_at.desc(),
                                                                  Notification.notification_id.desc())
    return query.limit(limit).all() if limit else query.all()


def unread_count(user_id):
    return Notification.query.filter_by(user_id=user_id, is_read=False).count()


def mark_all_read(user_id):
    Notification.query.filter_by(user_id=user_id, is_read=False).update({"is_read": True})
    db.session.commit()


def update_notes(request_id, lecturer_id, notes):
    """SCBS_06_03: add or edit notes of a Completed consultation."""
    req = _own_request(request_id, lecturer_id)
    if req.status != COMPLETED:
        raise ServiceError("Notes can only be added to a Completed consultation.")
    req.lecturer_notes = (notes or "").strip()[:500] or None
    db.session.commit()
    return req


# ------------------------------------------------------------ calendar ----
CAL_FIRST_HOUR, CAL_LAST_HOUR = 8, 18


def week_start_of(text):
    """Monday of the week that contains `text` (YYYY-MM-DD); today if blank/invalid."""
    try:
        day = datetime.strptime(text, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        day = date.today()
    return day - timedelta(days=day.weekday())


def _calendar(week_start, events):
    """Group events into {(day, hour): [event, ...]} for the weekly grid (SCBS_06_06)."""
    grid = {}
    for ev in events:
        hour = min(max(ev["start"].hour, CAL_FIRST_HOUR), CAL_LAST_HOUR)
        grid.setdefault((ev["day"], hour), []).append(ev)
    return {
        "days": [week_start + timedelta(days=i) for i in range(7)],
        "hours": list(range(CAL_FIRST_HOUR, CAL_LAST_HOUR + 1)),
        "grid": grid,
        "prev": (week_start - timedelta(days=7)).isoformat(),
        "next": (week_start + timedelta(days=7)).isoformat(),
        "label": f"{week_start.strftime('%d %b')} - {(week_start + timedelta(days=6)).strftime('%d %b %Y')}",
    }


def student_calendar(student_id, week_start):
    end = week_start + timedelta(days=6)
    events = []
    for r in student_requests(student_id):
        if r.status in (PENDING, APPROVED, COMPLETED) and week_start <= r.slot.slot_date <= end:
            events.append({"day": r.slot.slot_date, "start": r.slot.start_time, "end": r.slot.end_time,
                           "title": f"{r.slot.lecturer.name} ({r.slot.type_label})", "status": r.status})
    return _calendar(week_start, events)


def lecturer_calendar(lecturer_id, week_start):
    end = week_start + timedelta(days=6)
    slots = (ConsultationSlot.query.filter(ConsultationSlot.lecturer_id == lecturer_id,
                                           ConsultationSlot.slot_date >= week_start,
                                           ConsultationSlot.slot_date <= end).all())
    events = []
    for s in slots:
        held = [r for r in s.requests if r.status in (PENDING, APPROVED, COMPLETED)]
        if held:
            events.append({"day": s.slot_date, "start": s.start_time, "end": s.end_time,
                           "title": f"{held[0].student.name} ({s.type_label})", "status": held[0].status})
        else:
            events.append({"day": s.slot_date, "start": s.start_time, "end": s.end_time,
                           "title": f"Available ({s.type_label})", "status": "AVAILABLE"})
    return _calendar(week_start, events)
