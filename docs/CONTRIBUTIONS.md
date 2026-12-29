# Individual Contribution Summary (D5)

Group **Ctrl + S** · Repository: https://github.com/thamwenyi/STIW2014-Consultation-Booking-System

> Fill the blank cells (commit counts, links, your own words) from your real GitHub history
> (`git log --author="<name>" --oneline`). Do not copy someone else's description: every member is
> asked to explain their own commits and code in the demonstration.

## 1. Responsibilities

| Member | Baseline (D3) | Compulsory modification | Enhancement | Also |
|---|---|---|---|---|
| Tham Wen Yi (310608) | Project setup, models, login/roles, admin accounts | **Mod 1** Consultation status workflow | Dashboards, history, notifications, e-mail stub | Mod 4 (part) |
| Loo Lok Yi (311358) | Student side: slots, filters, booking, My Requests, cancel | **Mod 2** Prevent double booking | Weekly calendar | Mod 4 (part) |
| Ow Zi Tong (310965) | Lecturer side: slot management, approve/reject | **Mod 3** Consultation type | Post-consultation notes | Mod 4 (part) |

Modification 4 (improve cancellation): discussed and implemented together - see `docs/MODIFICATIONS.md`.

## 2. Evidence (complete from GitHub)

| Member | Branches / PRs | Number of commits | Key commit links | Main files you can explain |
|---|---|---|---|---|
| Tham Wen Yi | | | | `models.py`, `auth_utils.py`, `routes/auth.py`, `routes/admin.py`, `services.change_status` |
| Loo Lok Yi | | | | `routes/student.py`, `services.book_slot`, `services.student_calendar` |
| Ow Zi Tong | | | | `routes/lecturer.py`, `services.validate_slot`, `services.update_meeting_link` |

## 3. Use of Generative AI
The system code was generated with Claude (Anthropic) from the D1 and D2 documents and then reviewed by
the group. Process followed: Generate → Understand → Modify → Test → Commit → Explain.
List below what each member changed or fixed after generation (keep it truthful):

- Wen Yi: 
- Lok Yi: 
- Zi Tong: 

## 4. Personal reflection (3-5 sentences each, in your own words)
- Wen Yi: 
- Lok Yi: 
- Zi Tong: 
