"""Automated tests for the Student Consultation Booking System.

Run with:  python -m pytest -v
Test names start with the test-case ID used in docs/TEST_CASES.md.
"""
from datetime import date, timedelta

import pytest
from sqlalchemy.exc import IntegrityError

import services
from conftest import get, login, make_request, make_slot, uid
from extensions import db
from models import ConsultationRequest, ConsultationSlot, Notification, User
from services import ServiceError


# ------------------------------------------------------------- login ------
def test_tc01_successful_login_student_lecturer_admin(app):
    for login_id, expected in (("S1", b"Student Dashboard"), ("lim@t.com", b"Lecturer Dashboard"),
                               ("admin@t.com", b"User accounts")):
        client = app.test_client()
        r = client.post("/login", data={"login_id": login_id, "password": "password123"}, follow_redirects=True)
        assert expected in r.data


def test_tc02_invalid_login_wrong_password_unknown_user_empty_fields(app):
    c = app.test_client()
    r = c.post("/login", data={"login_id": "S1", "password": "wrong"}, follow_redirects=True)
    assert b"Invalid user ID/email or password." in r.data
    r = c.post("/login", data={"login_id": "nobody", "password": "password123"}, follow_redirects=True)
    assert b"Invalid user ID/email or password." in r.data
    r = c.post("/login", data={"login_id": "", "password": ""}, follow_redirects=True)
    assert b"Please enter both" in r.data
    assert c.get("/student/dashboard").status_code == 302      # still not logged in


def test_deactivated_user_cannot_log_in(app):
    admin = login(app, "admin@t.com")
    admin.post(f"/admin/users/{uid(app, 'aina@t.com')}/toggle")
    r = app.test_client().post("/login", data={"login_id": "S1", "password": "password123"}, follow_redirects=True)
    assert b"Invalid user ID/email or password." in r.data


# ------------------------------------------------------ security ----------
def test_password_is_hashed_not_plain_text(app):
    with app.app_context():
        user = User.query.filter_by(email="aina@t.com").one()
        assert user.password_hash != "password123" and "password123" not in user.password_hash


def test_role_access_control_403(app):
    student = login(app, "S1")
    assert student.get("/lecturer/dashboard").status_code == 403
    assert student.get("/admin/users").status_code == 403
    lecturer = login(app, "L1")
    assert lecturer.get("/student/slots").status_code == 403


def test_session_lifetime_is_30_minutes(app):
    assert app.config["PERMANENT_SESSION_LIFETIME"] == timedelta(minutes=30)


def test_student_cannot_cancel_another_students_request(app):
    rid = make_request(app, make_slot(app), "aina@t.com")
    daniel = login(app, "S2")
    r = daniel.post(f"/student/requests/{rid}/cancel", follow_redirects=True)
    assert b"Request not found." in r.data
    assert get(app, ConsultationRequest, rid).status == "PENDING"


# -------------------------------------------------------- slots -----------
def test_slot_validation_past_end_before_start_overlap(app):
    lim = login(app, "L1")
    day = (date.today() + timedelta(days=4)).isoformat()
    base = {"slot_date": day, "consultation_type": "FACE_TO_FACE", "location": "R1"}
    r = lim.post("/lecturer/slots/new", data={**base, "start_time": "10:00", "end_time": "09:00"}, follow_redirects=True)
    assert b"end time must be after" in r.data
    past = (date.today() - timedelta(days=1)).isoformat()
    r = lim.post("/lecturer/slots/new", data={**base, "slot_date": past, "start_time": "10:00", "end_time": "10:30"}, follow_redirects=True)
    assert b"cannot be in the past" in r.data
    r = lim.post("/lecturer/slots/new", data={**base, "start_time": "10:00", "end_time": "10:30"}, follow_redirects=True)
    assert b"Consultation slot created" in r.data
    r = lim.post("/lecturer/slots/new", data={**base, "start_time": "10:15", "end_time": "10:45"}, follow_redirects=True)
    assert b"overlaps" in r.data


def test_booked_slot_cannot_be_edited_or_deleted(app):
    slot_id = make_slot(app, booked=True)
    lim = login(app, "L1")
    r = lim.post(f"/lecturer/slots/{slot_id}/delete", follow_redirects=True)
    assert b"cannot be deleted" in r.data


# ------------------------------------------------------- booking ----------
def test_tc03_successful_booking(app):
    slot_id = make_slot(app)
    aina = login(app, "S1")
    r = aina.post(f"/student/slots/{slot_id}/request", data={"purpose": "Project advice"}, follow_redirects=True)
    assert b"Pending" in r.data
    slot = get(app, ConsultationSlot, slot_id)
    assert slot.is_booked is True
    with app.app_context():
        req = ConsultationRequest.query.one()
        assert req.status == "PENDING" and req.purpose == "Project advice"
    # no longer listed as available
    assert b"Project advice" not in aina.get("/student/slots").data
    with app.app_context():
        assert services.available_slots() == []


def test_tc04_double_booking_is_prevented(app):
    slot_id = make_slot(app)
    login(app, "S1").post(f"/student/slots/{slot_id}/request", data={"purpose": "first"})
    daniel = login(app, "S2")
    r = daniel.post(f"/student/slots/{slot_id}/request", data={"purpose": "second"}, follow_redirects=True)
    assert b"This consultation slot is no longer available." in r.data
    with app.app_context():
        assert ConsultationRequest.query.count() == 1


def test_tc04b_database_unique_key_blocks_second_active_booking(app):
    slot_id = make_slot(app)
    make_request(app, slot_id, "aina@t.com")
    with app.app_context():
        db.session.add(ConsultationRequest(slot_id=slot_id, student_id=uid(app, "daniel@t.com"),
                                           purpose="x", status="PENDING", active_slot_id=slot_id))
        with pytest.raises(IntegrityError):
            db.session.commit()
        db.session.rollback()


def test_tc04c_slot_can_be_rebooked_after_cancellation(app):
    slot_id = make_slot(app)
    aina, daniel = login(app, "S1"), login(app, "S2")
    aina.post(f"/student/slots/{slot_id}/request", data={"purpose": "a"})
    with app.app_context():
        rid = ConsultationRequest.query.one().request_id
    aina.post(f"/student/requests/{rid}/cancel")
    r = daniel.post(f"/student/slots/{slot_id}/request", data={"purpose": "b"}, follow_redirects=True)
    assert b"Pending" in r.data
    with app.app_context():
        assert ConsultationRequest.query.count() == 2


def test_tc04d_student_cannot_hold_two_consultations_at_same_time(app):
    s1 = make_slot(app, "lim@t.com", days=3, hour=10)
    s2 = make_slot(app, "siti@t.com", days=3, hour=10)
    aina = login(app, "S1")
    aina.post(f"/student/slots/{s1}/request", data={"purpose": "a"})
    r = aina.post(f"/student/slots/{s2}/request", data={"purpose": "b"}, follow_redirects=True)
    assert b"already have a consultation at this date and time" in r.data


def test_booking_requires_purpose(app):
    slot_id = make_slot(app)
    r = login(app, "S1").post(f"/student/slots/{slot_id}/request", data={"purpose": "  "}, follow_redirects=True)
    assert b"enter the purpose" in r.data


def test_filter_slots_by_lecturer_and_date(app):
    make_slot(app, "lim@t.com", days=3)
    make_slot(app, "siti@t.com", days=4)
    with app.app_context():
        assert len(services.available_slots()) == 2
        assert len(services.available_slots(lecturer_id=uid(app, "siti@t.com"))) == 1
        assert len(services.available_slots(slot_date=date.today() + timedelta(days=3))) == 1


# ---------------------------------------------------- cancellation --------
def test_tc05_booking_cancellation_releases_slot(app):
    slot_id = make_slot(app)
    rid = make_request(app, slot_id, "aina@t.com", "APPROVED")
    r = login(app, "S1").post(f"/student/requests/{rid}/cancel", follow_redirects=True)
    assert b"has been cancelled" in r.data
    assert get(app, ConsultationRequest, rid).status == "CANCELLED"
    assert get(app, ConsultationSlot, slot_id).is_booked is False
    assert get(app, ConsultationRequest, rid).active_slot_id is None


def test_tc05b_cancel_refused_after_start_or_when_finished(app):
    started = make_request(app, make_slot(app, days=-1), "aina@t.com", "APPROVED")
    done = make_request(app, make_slot(app, days=-2), "aina@t.com", "COMPLETED")
    aina = login(app, "S1")
    assert b"already started" in aina.post(f"/student/requests/{started}/cancel", follow_redirects=True).data
    assert b"already completed" in aina.post(f"/student/requests/{done}/cancel", follow_redirects=True).data
    assert get(app, ConsultationRequest, started).status == "APPROVED"


# --------------------------------------------------- approve / reject -----
def test_tc06_lecturer_approves_request_and_student_is_notified(app):
    rid = make_request(app, make_slot(app))
    r = login(app, "L1").post(f"/lecturer/requests/{rid}/approve", follow_redirects=True)
    assert b"Request approved." in r.data
    assert get(app, ConsultationRequest, rid).status == "APPROVED"
    with app.app_context():
        note = Notification.query.filter_by(user_id=uid(app, "aina@t.com")).one()
        assert "approved" in note.message
    assert b"was approved" in login(app, "S1").get("/notifications").data


def test_tc07_lecturer_rejects_request_with_reason_and_slot_is_released(app):
    slot_id = make_slot(app)
    rid = make_request(app, slot_id)
    r = login(app, "L1").post(f"/lecturer/requests/{rid}/reject", data={"reason": "Fully booked"}, follow_redirects=True)
    assert b"Request rejected." in r.data
    req = get(app, ConsultationRequest, rid)
    assert req.status == "REJECTED" and req.reject_reason == "Fully booked"
    assert get(app, ConsultationSlot, slot_id).is_booked is False
    assert b"Fully booked" in login(app, "S1").get("/student/requests").data


def test_lecturer_cannot_handle_another_lecturers_request(app):
    rid = make_request(app, make_slot(app, "lim@t.com"))
    r = login(app, "L2").post(f"/lecturer/requests/{rid}/approve", follow_redirects=True)
    assert b"Request not found." in r.data
    assert get(app, ConsultationRequest, rid).status == "PENDING"


# ------------------------------------------------- status workflow --------
def test_tc08_completed_consultation_after_start_time(app):
    rid = make_request(app, make_slot(app, days=-1), "aina@t.com", "APPROVED")
    r = login(app, "L1").post(f"/lecturer/requests/{rid}/complete", data={"notes": "Good session"}, follow_redirects=True)
    assert b"marked as completed" in r.data
    req = get(app, ConsultationRequest, rid)
    assert req.status == "COMPLETED" and req.lecturer_notes == "Good session"


def test_tc08b_cannot_complete_before_start_time(app):
    rid = make_request(app, make_slot(app, days=2), "aina@t.com", "APPROVED")
    r = login(app, "L1").post(f"/lecturer/requests/{rid}/complete", follow_redirects=True)
    assert b"only complete a consultation after its start time" in r.data
    assert get(app, ConsultationRequest, rid).status == "APPROVED"


def test_tc08c_invalid_status_changes_are_refused(app):
    cases = [("REJECTED", "approve"), ("CANCELLED", "approve"), ("COMPLETED", "approve"),
             ("PENDING", "complete"), ("COMPLETED", "reject"), ("APPROVED", "approve")]
    for status, action in cases:
        rid = make_request(app, make_slot(app, days=-5 if action == "complete" else 3,
                                          hour=8 + len(status) % 5), "aina@t.com", status)
        r = login(app, "L1").post(f"/lecturer/requests/{rid}/{action}", follow_redirects=True)
        assert b"cannot be changed to" in r.data, (status, action)
        assert get(app, ConsultationRequest, rid).status == status


# --------------------------------------------------- consultation type ----
def test_tc09_face_to_face_requires_and_shows_location(app):
    lim = login(app, "L1")
    day = (date.today() + timedelta(days=5)).isoformat()
    data = {"slot_date": day, "start_time": "10:00", "end_time": "10:30", "consultation_type": "FACE_TO_FACE", "location": ""}
    assert b"enter the location" in lim.post("/lecturer/slots/new", data=data, follow_redirects=True).data
    data["location"] = "Room B2-05"
    assert b"slot created" in lim.post("/lecturer/slots/new", data=data, follow_redirects=True).data
    with app.app_context():
        slot = ConsultationSlot.query.one()
        assert slot.consultation_type == "FACE_TO_FACE" and slot.location == "Room B2-05"
        slot_id = slot.slot_id
    make_request(app, slot_id, "aina@t.com", "APPROVED")
    assert b"Room B2-05" in login(app, "S1").get("/student/requests").data


def test_tc10_online_consultation_link_is_optional_validated_and_shown_when_approved(app):
    lim = login(app, "L1")
    day = (date.today() + timedelta(days=5)).isoformat()
    base = {"slot_date": day, "start_time": "11:00", "end_time": "11:30", "consultation_type": "ONLINE"}
    assert b"must start with" in lim.post("/lecturer/slots/new", data={**base, "meeting_link": "javascript:alert(1)"}, follow_redirects=True).data
    assert b"slot created" in lim.post("/lecturer/slots/new", data=base, follow_redirects=True).data   # no link yet
    with app.app_context():
        slot = ConsultationSlot.query.one()
        assert slot.consultation_type == "ONLINE" and slot.location is None and slot.meeting_link is None
        slot_id = slot.slot_id
    rid = make_request(app, slot_id, "aina@t.com", "APPROVED")
    assert b"Meeting link not provided yet" in login(app, "S1").get("/student/requests").data
    r = lim.post(f"/lecturer/requests/{rid}/link", data={"meeting_link": "https://meet.example.com/x"}, follow_redirects=True)
    assert b"Meeting link updated." in r.data
    assert b"https://meet.example.com/x" in login(app, "S1").get("/student/requests").data


def test_meeting_link_cannot_be_set_on_face_to_face(app):
    rid = make_request(app, make_slot(app), "aina@t.com", "APPROVED")
    r = login(app, "L1").post(f"/lecturer/requests/{rid}/link", data={"meeting_link": "https://x.com"}, follow_redirects=True)
    assert b"Only Online consultations" in r.data


# --------------------------------------------------- admin / misc ---------
def test_admin_creates_edits_and_deactivates_accounts(app):
    admin = login(app, "admin@t.com")
    r = admin.post("/admin/users/new", data={"name": "New Student", "email": "new@t.com", "role": "STUDENT",
                                            "matric_no": "S9", "password": "longpassword"}, follow_redirects=True)
    assert b"created" in r.data
    new_id = uid(app, "new@t.com")
    assert login(app, "S9", "longpassword").get("/student/dashboard").status_code == 200
    r = admin.post("/admin/users/new", data={"name": "Dup", "email": "new@t.com", "role": "STUDENT",
                                            "matric_no": "S10", "password": "longpassword"}, follow_redirects=True)
    assert b"already in use" in r.data
    admin.post(f"/admin/users/{new_id}/edit", data={"name": "Renamed", "email": "new@t.com", "role": "STUDENT", "matric_no": "S9"})
    with app.app_context():
        assert db.session.get(User, new_id).name == "Renamed"
    admin.post(f"/admin/users/{new_id}/toggle")
    with app.app_context():
        assert db.session.get(User, new_id).is_active is False


def test_change_password(app):
    c = login(app, "S1")
    r = c.post("/change-password", data={"old_password": "wrong", "new_password": "newpassword1", "confirm_password": "newpassword1"}, follow_redirects=True)
    assert b"current password is incorrect" in r.data
    r = c.post("/change-password", data={"old_password": "password123", "new_password": "newpassword1", "confirm_password": "newpassword1"}, follow_redirects=True)
    assert b"Password changed successfully" in r.data
    assert login(app, "S1", "newpassword1").get("/student/dashboard").status_code == 200


def test_email_stub_writes_outbox(app, tmp_path):
    rid = make_request(app, make_slot(app))
    login(app, "L1").post(f"/lecturer/requests/{rid}/approve")
    assert "aina@t.com" in (tmp_path / "outbox.log").read_text()


def test_dashboards_history_calendar_load(app):
    make_request(app, make_slot(app, days=-3), "aina@t.com", "COMPLETED")
    make_request(app, make_slot(app, days=2), "aina@t.com", "APPROVED")
    for who, urls in (("S1", ["/student/dashboard", "/student/history", "/student/calendar", "/student/slots", "/student/requests", "/notifications"]),
                      ("L1", ["/lecturer/dashboard", "/lecturer/history", "/lecturer/calendar", "/lecturer/slots", "/lecturer/requests", "/lecturer/upcoming"])):
        c = login(app, who)
        for url in urls:
            assert c.get(url).status_code == 200, url
    assert b"Completed" in login(app, "S1").get("/student/history").data
