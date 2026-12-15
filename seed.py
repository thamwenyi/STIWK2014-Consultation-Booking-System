"""Create the tables and load demo data.

    python seed.py            # create tables (if missing) and add demo data
    python seed.py --reset    # DROP everything first, then recreate (use after pulling a schema change)

Demo password for every account: password123
"""
import sys
from datetime import date, time, timedelta

from werkzeug.security import generate_password_hash

from app import create_app
from extensions import db
from models import ConsultationSlot, User

PASSWORD = "password123"


def _user(name, email, role, matric=None, staff=None):
    return User(name=name, email=email, role=role, matric_no=matric, staff_no=staff,
                password_hash=generate_password_hash(PASSWORD))


def seed():
    admin = _user("System Admin", "admin@mentormeet.com", "ADMIN")
    aina = _user("Aina Sofea", "aina@student.mentormeet.com", "STUDENT", matric="S1001")
    daniel = _user("Daniel Tan", "daniel@student.mentormeet.com", "STUDENT", matric="S1002")
    lim = _user("Dr. Lim Wei", "lim@mentormeet.com", "LECTURER", staff="L2001")
    siti = _user("Ms. Siti Aminah", "siti@mentormeet.com", "LECTURER", staff="L2002")
    raj = _user("Mr. Raj Kumar", "raj@mentormeet.com", "LECTURER", staff="L2003")
    db.session.add_all([admin, aina, daniel, lim, siti, raj])
    db.session.flush()

    today = date.today()
    rows = [
        (lim, 1, time(10, 0), time(10, 30), "Room B2-05"),
        (lim, 2, time(9, 0), time(9, 30), "Room B2-05"),
        (lim, 3, time(14, 0), time(14, 30), "Room B2-05"),
        (siti, 1, time(14, 0), time(14, 30), "Room A1-12"),
        (siti, 2, time(11, 0), time(11, 30), "Room A1-12"),
        (raj, 3, time(15, 0), time(15, 30), "Room C3-01"),
        (raj, 4, time(10, 0), time(10, 30), "Room C3-01"),
    ]
    for lecturer, offset, start, end, location in rows:
        online = lecturer is siti   # Ms. Siti Aminah teaches online in the demo data
        db.session.add(ConsultationSlot(lecturer_id=lecturer.user_id, slot_date=today + timedelta(days=offset),
                                        start_time=start, end_time=end,
                                        consultation_type="ONLINE" if online else "FACE_TO_FACE",
                                        location=None if online else location,
                                        meeting_link="https://meet.example.com/siti-office-hours" if online else None))
    db.session.commit()


if __name__ == "__main__":
    app = create_app()
    with app.app_context():
        if "--reset" in sys.argv:
            db.drop_all()
        db.create_all()
        if User.query.count() == 0:
            seed()
            print("Demo data loaded. Password for all accounts:", PASSWORD)
        else:
            print("Database already has users - nothing seeded (use --reset to start over).")
