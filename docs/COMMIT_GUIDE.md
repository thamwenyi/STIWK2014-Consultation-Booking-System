# Team Git Workflow and Patch Guide

The code is delivered as **12 patch files** in the order below. Applying a patch and committing it under
**your own Git identity** is what makes the commit history show who did what (the rubric reviews this).
Do not squash everything into one commit; commit the way the table suggests, in 2-4 commits per patch.

## 0. One-time setup (each member)
```bash
git clone https://github.com/thamwenyi/STIW2014-Consultation-Booking-System.git
cd STIW2014-Consultation-Booking-System
git config user.name  "Your Name"            # must match your GitHub account
git config user.email "you@example.com"
```
Wen Yi puts the `patches/` folder **outside** the repo (or does not commit it).

## 1. For every patch
```bash
git checkout main && git pull
git checkout -b feature/<short-name>            # e.g. feature/lecturer-slots
git apply --ignore-whitespace ../patches/<NN-patch-name>.patch
python -m pytest                                 # after patch 12 only
# check it runs, then commit in small steps:
git add <files for one idea> && git commit -m "<message from the table>"
git push -u origin feature/<short-name>
```
Open a Pull Request into `main`, another member reviews it, **merge**, then the next patch owner pulls.
Patches must be merged **in numeric order** because each builds on the previous one.

## 2. Order, owners and suggested commit messages
| # | Patch file | Owner | Branch | Suggested commits |
|---|---|---|---|---|
| 1 | `01-wenyi-setup-auth-admin.patch` | Wen Yi | `feature/setup-auth-admin` | "Add Flask project structure and config" · "Add database models" · "Add login, logout and role guards" · "Add admin account management" |
| 2 | `02-zitong-lecturer-slots.patch` | Zi Tong | `feature/lecturer-slots` | "Add slot validation rules" · "Add lecturer slot create/edit/delete pages" |
| 3 | `03-lokyi-student-booking.patch` | Lok Yi | `feature/student-booking` | "Add available slots list with filters" · "Add booking request form" · "Add My Requests and cancel" |
| 4 | `04-zitong-lecturer-requests.patch` | Zi Tong | `feature/lecturer-requests` | "Add lecturer request list" · "Add approve and reject" |
| 5 | `05-wenyi-mod1-consultation-status.patch` | Wen Yi | `mod1/consultation-status` | "Add Completed status and allowed transitions" · "Route status changes through change_status" · "Add Mark completed and Upcoming page" |
| 6 | `06-lokyi-mod2-prevent-double-booking.patch` | Lok Yi | `mod2/double-booking` | "Add active_slot_id unique key" · "Fix double booking validation with row lock" · "Add student time-conflict check" |
| 7 | `07-zitong-mod3-consultation-type.patch` | Zi Tong | `mod3/consultation-type` | "Add consultation type and meeting link fields" · "Show location or link on consultation lists" · "Add meeting link update for lecturers" |
| 8 | `08-all-mod4-improve-cancellation.patch` | Each member commits part (see below) | `mod4/cancellation` | "Add start-time check to cancellation" · "Add cancel confirmation prompt" · "Add rollback to cancellation" |
| 9 | `09-wenyi-enh-dashboards-notifications.patch` | Wen Yi | `feature/dashboards-notifications` | "Add dashboards and history" · "Add in-app notifications" · "Add email notification stub" |
| 10 | `10-zitong-enh-notes.patch` | Zi Tong | `feature/consultation-notes` | "Add post-consultation notes" |
| 11 | `11-lokyi-enh-calendar.patch` | Lok Yi | `feature/weekly-calendar` | "Add weekly calendar view" |
| 12 | `12-all-tests-schema-docs.patch` | Everyone | `docs/tests-and-docs` | "Add automated tests" · "Add MySQL schema" · "Add README and project documents" |

**Patch 8 (Modification 4) is collaborative:** one member applies it, but split the commits so each member
authors at least one: e.g. Wen Yi `can_cancel` + start-time rule; Lok Yi row lock + rollback; Zi Tong the
confirmation prompt and button hiding. Use `git add -p` to stage parts of a file.
After patch 12 `README.md` may overwrite your D1 README - keep your own repo link/members if they differ.

## 3. Timeline suggestion (you are in Week 12; D3 was Week 10, D4 Week 11)
You are past the D3/D4 dates, so tell your lecturer if you need the late-submission approval the rubric
mentions. Apply patches **in order, a few per day**, and do not push all of them in one hour: the rubric
checks for progressive, meaningful commits from all members. Commits must truthfully reflect work each
member did and understands.

## 4. Before the demonstration (D5)
- Each member re-reads their own patch (`git show`) and can explain every line (this is graded).
- Practise live changes: change the "no longer available" message, add a validation rule, change a status label.
- Fill in `docs/CONTRIBUTIONS.md` with your real commit counts and links.
