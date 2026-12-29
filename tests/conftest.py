import os
import sys
from datetime import date, datetime, time, timedelta

import pytest
from werkzeug.security import generate_password_hash

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import notifications  # noqa: E402
from app import create_app  # noqa: E402
from extensions import db  # noqa: E402
from models import ConsultationRequest, ConsultationSlot, User  # noqa: E402

PW = "password123"


@pytest.fixture()
def app(tmp_path, monkeypatch):
    monkeypatch.setattr(notifications, "OUTBOX", str(tmp_path / "outbox.log"))
    app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"})
    with app.app_context():
        db.create_all()
        def mk(name, email, role, **kw):
            db.session.add(User(name=name, email=email, role=role, password_hash=generate_password_hash(PW), **kw))
        mk("Admin", "admin@t.com", "ADMIN")
        mk("Aina", "aina@t.com", "STUDENT", matric_no="S1")
        mk("Daniel", "daniel@t.com", "STUDENT", matric_no="S2")
        mk("Dr Lim", "lim@t.com", "LECTURER", staff_no="L1")
        mk("Ms Siti", "siti@t.com", "LECTURER", staff_no="L2")
        db.session.commit()
        yield app


def uid(app, email):
    with app.app_context():
        return User.query.filter_by(email=email).one().user_id


def login(app, login_id, password=PW):
    client = app.test_client()
    client.post("/login", data={"login_id": login_id, "password": password})
    return client


def make_slot(app, lecturer_email="lim@t.com", days=3, hour=10, ctype="FACE_TO_FACE",
              location="Room 1", link=None, booked=False):
    """Insert a slot directly (days may be negative to make a past slot)."""
    with app.app_context():
        slot = ConsultationSlot(lecturer_id=User.query.filter_by(email=lecturer_email).one().user_id,
                                slot_date=date.today() + timedelta(days=days),
                                start_time=time(hour, 0), end_time=time(hour, 30),
                                consultation_type=ctype, location=location if ctype == "FACE_TO_FACE" else None,
                                meeting_link=link, is_booked=booked)
        db.session.add(slot)
        db.session.commit()
        return slot.slot_id


def make_request(app, slot_id, student_email="aina@t.com", status="PENDING"):
    with app.app_context():
        slot = db.session.get(ConsultationSlot, slot_id)
        slot.is_booked = status in ("PENDING", "APPROVED", "COMPLETED")
        req = ConsultationRequest(slot_id=slot_id, student_id=User.query.filter_by(email=student_email).one().user_id,
                                  purpose="Test", status=status,
                                  active_slot_id=slot_id if status in ("PENDING", "APPROVED") else None)
        db.session.add(req)
        db.session.commit()
        return req.request_id


def get(app, model, pk):
    with app.app_context():
        return db.session.get(model, pk)
