# Compulsory Code Modifications (D4)

Each modification is one separate commit/patch on its owner's branch. Use this file to answer
"which files did you change and how does it work?" in the demonstration.

| # | Modification | Owner | Main code location |
|---|---|---|---|
| 1 | Consultation status workflow | Tham Wen Yi | `models.py` (`ALLOWED_TRANSITIONS`), `services.py` (`change_status`, `complete_request`) |
| 2 | Prevent double booking | Loo Lok Yi | `services.py` (`book_slot`), `models.py` (`active_slot_id`) |
| 3 | Consultation type | Ow Zi Tong | `models.py`, `services.py` (`parse_slot_form`, `update_meeting_link`), `slot_form.html`, `_where.html` |
| 4 | Improve cancellation | All three | `services.py` (`cancel_request`, `can_cancel`), `student/requests.html` |

## Modification 1 - Consultation status (`Pending → Approved → Completed`, `Pending → Rejected`)
- **Before:** `approve_request` / `reject_request` / `cancel_request` each set `req.status` directly, so any status could be set from any other (e.g. a Rejected request could be approved). There was no Completed status.
- **Database/model:** `COMPLETED` constant and `ALLOWED_TRANSITIONS` dictionary in `models.py`.
- **Business logic:** new `change_status(req, new_status)` is now the only place status is changed. It refuses transitions not in the dictionary and frees the slot on Rejected/Cancelled. New `complete_request` (only after the start time) and `upcoming_for_lecturer`.
- **UI:** "Mark completed" button (disabled before the start time) in `lecturer/requests.html`, Upcoming page, Completed badge/filter.
- **How to explain:** "`ALLOWED_TRANSITIONS` lists what each status may become. `change_status` looks the new status up and raises `ServiceError` if it is not allowed."

## Modification 2 - Prevent double booking
- **Before:** `book_slot` never checked `is_booked`; two students with the same page open could both book the slot.
- **Code:** `book_slot` now (1) locks the slot row with `SELECT … FOR UPDATE`, (2) re-checks `is_booked` and the start time and shows *"This consultation slot is no longer available."*, (3) relies on a `UNIQUE` column `active_slot_id` (= slot id while Pending/Approved, NULL otherwise) so the database itself rejects a second active booking, (4) rolls back on any error (SCBS_09_02). `student_has_conflict` stops one student holding two overlapping consultations (SCBS_03_06).
- **Why `active_slot_id`:** a slot may legitimately have several requests over time (cancelled/rejected ones), so `slot_id` itself cannot be unique. MySQL allows many NULLs in a UNIQUE column.
- **Tests:** TC-04, TC-04b, TC-04c, TC-04d.

## Modification 3 - Consultation type (Face-to-Face / Online)
- **Database/model:** `slot.consultation_type`, `slot.meeting_link`; `location` now optional.
- **Logic:** Face-to-Face requires a location; Online has an optional meeting link that must start with `http://` or `https://` (blocks `javascript:` links). The irrelevant field is cleared. `update_meeting_link` lets the lecturer add/change the link of an Approved online consultation (SCBS_05_06).
- **UI:** type selector with show/hide JavaScript in `slot_form.html`; `_where.html` shows the location or the link wherever a consultation is listed; students see it once the request is Approved (SCBS_04_02).
- **Tests:** TC-09, TC-10.

## Modification 4 - Improve an existing function: booking cancellation and slot release
| Item | Description |
|---|---|
| **Original function** | `cancel_request(request_id, student_id)` in `services.py` - set the request to Cancelled and `slot.is_booked = False`. |
| **Problem / weakness** | (a) a consultation that had already started could still be cancelled; (b) one generic error message for every refusal; (c) no confirmation prompt in the UI, so one mis-click cancelled a booking; (d) request and slot were updated without an explicit rollback, so an error could leave them inconsistent. |
| **Code modified** | `services.py`: `can_cancel()` added; `cancel_request()` rewritten with specific messages, start-time check (SCBS_04_05), slot-row lock and `try/except` with `rollback`. `templates/student/requests.html`: JavaScript `confirm()` prompt (SCBS_04_03); the Cancel button is hidden once the consultation has started. |
| **Improvement** | Safer (no cancelling a started consultation, no partial updates), clearer feedback, accidental clicks prevented, slot released atomically for the next student. |
| **Testing** | TC-05 (cancel + slot released), TC-05b (refused after start / when already completed), TC-04c (slot can be re-booked after cancellation), `test_student_cannot_cancel_another_students_request`. |
