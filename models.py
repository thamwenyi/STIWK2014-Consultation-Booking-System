"""Database models (see the ER diagram in D2)."""
from datetime import datetime

from extensions import db

# Roles
STUDENT = "STUDENT"
LECTURER = "LECTURER"
ADMIN = "ADMIN"

# Consultation types (Modification 3)
FACE_TO_FACE = "FACE_TO_FACE"
ONLINE = "ONLINE"

# Request statuses
PENDING = "PENDING"
APPROVED = "APPROVED"
REJECTED = "REJECTED"
CANCELLED = "CANCELLED"
COMPLETED = "COMPLETED"

# Modification 1 - the only status changes the system allows (SCBS_05_05).
# Key = current status, value = statuses it may move to.
ALLOWED_TRANSITIONS = {
    PENDING: {APPROVED, REJECTED, CANCELLED},
    APPROVED: {COMPLETED, CANCELLED},
    REJECTED: set(),
    CANCELLED: set(),
    COMPLETED: set(),
}


# Statuses that hold a slot (Modification 2)
ACTIVE_STATUSES = (PENDING, APPROVED)


class User(db.Model):
    __tablename__ = "users"
    user_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    matric_no = db.Column(db.String(20), unique=True)   # students only
    staff_no = db.Column(db.String(20), unique=True)    # lecturers only
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.now)

    @property
    def login_id(self):
        return self.matric_no or self.staff_no or self.email


class ConsultationSlot(db.Model):
    __tablename__ = "consultation_slots"
    slot_id = db.Column(db.Integer, primary_key=True)
    lecturer_id = db.Column(db.Integer, db.ForeignKey("users.user_id"), nullable=False)
    slot_date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    consultation_type = db.Column(db.String(20), nullable=False, default=FACE_TO_FACE)
    location = db.Column(db.String(120))          # required for Face-to-Face
    meeting_link = db.Column(db.String(255))      # optional, Online only
    is_booked = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.now)

    lecturer = db.relationship("User", foreign_keys=[lecturer_id])

    @property
    def start_dt(self):
        return datetime.combine(self.slot_date, self.start_time)

    @property
    def end_dt(self):
        return datetime.combine(self.slot_date, self.end_time)

    @property
    def type_label(self):
        return "Face-to-Face" if self.consultation_type == FACE_TO_FACE else "Online"


class ConsultationRequest(db.Model):
    __tablename__ = "consultation_requests"
    request_id = db.Column(db.Integer, primary_key=True)
    slot_id = db.Column(db.Integer, db.ForeignKey("consultation_slots.slot_id"), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey("users.user_id"), nullable=False)
    purpose = db.Column(db.String(255), nullable=False)
    status = db.Column(db.String(20), nullable=False, default=PENDING)
    # Modification 2: equals slot_id while the request is Pending/Approved and
    # NULL otherwise. UNIQUE means MySQL itself refuses a second active booking
    # of the same slot (several NULLs are allowed in a UNIQUE column).
    active_slot_id = db.Column(db.Integer, unique=True)
    reject_reason = db.Column(db.String(255))
    lecturer_notes = db.Column(db.String(500))    # SCBS_06_03: private notes after Completed
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.now)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.now, onupdate=datetime.now)

    slot = db.relationship("ConsultationSlot", backref="requests")
    student = db.relationship("User", foreign_keys=[student_id])


class Notification(db.Model):
    """In-app notification (SCBS_06_04)."""
    __tablename__ = "notifications"
    notification_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.user_id"), nullable=False)
    request_id = db.Column(db.Integer, db.ForeignKey("consultation_requests.request_id"))
    message = db.Column(db.String(255), nullable=False)
    is_read = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.now)

    request = db.relationship("ConsultationRequest")
