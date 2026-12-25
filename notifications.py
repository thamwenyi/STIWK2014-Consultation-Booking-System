"""In-app notifications (SCBS_06_04) and the e-mail stub (SCBS_06_05)."""
import logging
from datetime import datetime

from extensions import db
from models import Notification

log = logging.getLogger("mentormeet.email")
OUTBOX = "email_outbox.log"


def add_notification(user_id, message, req=None):
    """Queue a notification in the current transaction (the caller commits)."""
    db.session.add(Notification(user_id=user_id, message=message, request=req))


def _when(req):
    return f"{req.slot.slot_date.strftime('%d %b')} {req.slot.start_time.strftime('%H:%M')}"


def notify_student_of_status(req):
    """Tell the student when a request is approved, rejected or completed."""
    verb = {"APPROVED": "approved", "REJECTED": "rejected", "COMPLETED": "marked as completed"}.get(req.status)
    if verb:
        add_notification(req.student_id,
                         f"Your request with {req.slot.lecturer.name} on {_when(req)} was {verb}.", req)


def notify_lecturer_new_request(req):
    add_notification(req.slot.lecturer_id,
                     f"{req.student.name} requested your slot on {_when(req)}.", req)


def notify_lecturer_cancelled(req):
    add_notification(req.slot.lecturer_id,
                     f"{req.student.name} cancelled the consultation on {_when(req)}.", req)


def send_email_stub(to, subject, body):
    """SCBS_06_05 - no real SMTP server: the 'email' is printed to the console
    and appended to email_outbox.log. Replace the body of this function with
    smtplib code to send real e-mail."""
    line = f"[{datetime.now():%Y-%m-%d %H:%M:%S}] To: {to} | Subject: {subject} | {body}"
    log.warning("EMAIL STUB -> %s", line)
    try:
        with open(OUTBOX, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except OSError:
        pass


def email_student_of_status(req):
    if req.status in ("APPROVED", "REJECTED", "COMPLETED"):
        send_email_stub(req.student.email, f"Consultation {req.status.lower()}",
                        f"Your consultation with {req.slot.lecturer.name} on {_when(req)} is now {req.status.lower()}.")
