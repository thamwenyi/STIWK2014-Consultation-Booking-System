# Test Cases and Results (D4 / D5)

**Environment of the recorded run:** 12 Dec 2026, Python 3.13, Flask 3.1, automated tests (`python -m pytest -v`)
using an in-memory SQLite database - **31 passed, 0 failed**.

> **Before you submit:** repeat the "Manual check" column once in the browser on your own MySQL database
> (see `README.md` for demo accounts) and add a screenshot per row as evidence. The automated run does not
> replace the lecturer's live demonstration, and it has not been run against MySQL by the author of this file.
> The MySQL-only parts are `SELECT … FOR UPDATE` and the UNIQUE index - run TC-04 manually on MySQL.

## A. Required test cases

| ID | Test case | Input | Expected result | Actual result | Pass/Fail | Automated test | Manual check (browser) |
|---|---|---|---|---|---|---|---|
| TC-01 | Successful login | `S1001` / `password123`; `L2001`; `admin@mentormeet.com` | Redirected to the Student / Lecturer / Admin dashboard | Redirected to the correct dashboard for each role | Pass | `test_tc01_…` | Log in with each role |
| TC-02 | Invalid login | Wrong password; unknown ID; both fields empty | "Invalid user ID/email or password." / "Please enter both…" ; no access to protected pages | Messages shown; protected page still redirects to login | Pass | `test_tc02_…` | Try the three inputs |
| TC-03 | Successful booking | Student requests an available slot with purpose "Project advice" | Request saved as Pending; slot marked booked and removed from Available Slots | Request Pending; slot booked; slot no longer listed | Pass | `test_tc03_…` | Book as Aina, check My Requests |
| TC-04 | Double booking | Student A books a slot, then Student B books the same slot | B sees "This consultation slot is no longer available."; only 1 request stored | Message shown; 1 request stored | Pass | `test_tc04_…` | Open the same slot in two browsers (normal + private window), submit both |
| TC-04b | Double booking at database level | Insert a second active request for the same slot directly | Database refuses (UNIQUE `active_slot_id`) | `IntegrityError` raised | Pass | `test_tc04b_…` | Not needed |
| TC-04c | Re-booking after cancellation | A books, A cancels, B books | B's booking succeeds | B's request Pending | Pass | `test_tc04c_…` | As described |
| TC-04d | Student overlap | One student books two slots at the same date/time (different lecturers) | "You already have a consultation at this date and time." | Message shown | Pass | `test_tc04d_…` | Needs two slots at one time |
| TC-05 | Booking cancellation | Student cancels an Approved future request | Status Cancelled; slot available again | Cancelled; slot `is_booked = False` | Pass | `test_tc05_…` | Cancel, confirm the pop-up, check Available Slots |
| TC-05b | Cancellation refused | Cancel a started consultation; cancel a Completed one | "…already started…" / "…already completed…"; status unchanged | Both refused with those messages | Pass | `test_tc05b_…` | Use the seeded past request of Aina |
| TC-06 | Approval | Lecturer approves a Pending request | Status Approved; student gets notification (and e-mail stub) | Approved; notification and outbox entry created | Pass | `test_tc06_…` | Approve then log in as the student |
| TC-07 | Rejection | Lecturer rejects with reason "Fully booked" | Status Rejected; reason visible to student; slot available again | Rejected; reason shown; slot released | Pass | `test_tc07_…` | Reject then check student's My Requests |
| TC-08 | Completed consultation | Lecturer marks an Approved consultation (start time passed) Completed with a note | Status Completed; note saved | Completed; note saved | Pass | `test_tc08_…` | Use the seeded past approved request |
| TC-08b | Completed too early | Complete a future consultation | Refused with message; stays Approved | Refused; status unchanged | Pass | `test_tc08b_…` | Button is disabled in the UI |
| TC-08c | Invalid status changes | Approve Rejected/Cancelled/Completed/Approved; Complete Pending; Reject Completed | "A … request cannot be changed to …"; status unchanged | All six refused | Pass | `test_tc08c_…` | Not reachable from the UI |
| TC-09 | Face-to-face consultation | Create F2F slot without / with location "Room B2-05" | Error without location; with location the student sees it once Approved | Error shown; location shown on Approved request | Pass | `test_tc09_…` | Create slot, book, approve, view as student |
| TC-10 | Online consultation | Online slot with `javascript:` link; with no link; add `https://meet.example.com/x` after approval | Unsafe link refused; slot created without link; student sees "Meeting link not provided yet" and later the link | All as expected | Pass | `test_tc10_…` | Use Ms. Siti Aminah's online slots |

## B. Additional test cases

| ID | Test case | Expected | Actual | Pass/Fail | Automated test |
|---|---|---|---|---|---|
| TC-11 | Deactivated account cannot log in | Login refused | Refused | Pass | `test_deactivated_user_cannot_log_in` |
| TC-12 | Passwords stored hashed | Stored value is not the plain password | Hash stored | Pass | `test_password_is_hashed_not_plain_text` |
| TC-13 | Role access control | Student opening lecturer/admin pages gets 403 | 403 | Pass | `test_role_access_control_403` |
| TC-14 | Session timeout setting | 30 minutes | 30 minutes (manual idle test still recommended, SCBS_07_03) | Pass | `test_session_lifetime_is_30_minutes` |
| TC-15 | Another student's request | Cannot cancel it | "Request not found." | Pass | `test_student_cannot_cancel_another_students_request` |
| TC-16 | Another lecturer's request | Cannot approve it | "Request not found." | Pass | `test_lecturer_cannot_handle_another_lecturers_request` |
| TC-17 | Slot validation | Past date, end before start, overlap refused | All refused | Pass | `test_slot_validation_past_end_before_start_overlap` |
| TC-18 | Booked slot locked | Cannot delete a booked slot | Refused | Pass | `test_booked_slot_cannot_be_edited_or_deleted` |
| TC-19 | Purpose required | Empty purpose refused | Refused | Pass | `test_booking_requires_purpose` |
| TC-20 | Filter slots | By lecturer and by date | Correct counts | Pass | `test_filter_slots_by_lecturer_and_date` |
| TC-21 | Meeting link only for Online | Setting link on F2F refused | Refused | Pass | `test_meeting_link_cannot_be_set_on_face_to_face` |
| TC-22 | Admin account management | Create, duplicate refused, edit, deactivate | All work | Pass | `test_admin_creates_edits_and_deactivates_accounts` |
| TC-23 | Change password | Wrong old password refused; new password works | As expected | Pass | `test_change_password` |
| TC-24 | E-mail stub | Entry written to outbox | Written | Pass | `test_email_stub_writes_outbox` |
| TC-25 | Pages load | Dashboards, history, calendar, lists return 200 | 200 | Pass | `test_dashboards_history_calendar_load` |

## C. Non-functional checks still to do manually
- **SCBS_07_03** leave a session idle 30 minutes, then open a protected page (login must be required).
- **SCBS_08_01** page load under 3 seconds (browser DevTools → Network).
- **SCBS_08_02** 50 concurrent users (e.g. Apache JMeter or `locust`) - not run here.
- **SCBS_09_01 on MySQL** submit two requests for one slot at the same moment from two browsers.
