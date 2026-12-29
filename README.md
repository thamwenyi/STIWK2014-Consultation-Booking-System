# MentorMeet - Student Consultation Booking System

**Course:** STIWK2014 Software Engineering (A) · **Group:** Ctrl + S

| Member | Matric No. |
|---|---|
| Tham Wen Yi | 310608 |
| Loo Lok Yi | 311358 |
| Ow Zi Tong | 310965 |

MentorMeet is a web system that replaces WhatsApp/e-mail/face-to-face consultation requests.
Students see free slots from lecturers and request a consultation; lecturers publish slots,
approve or reject requests and mark consultations as completed; an administrator manages accounts.

## Features
- Login / logout, role-based access (Student, Lecturer, Administrator), change password, 30-minute inactivity timeout
- Administrator: create, edit, deactivate accounts
- Lecturer: create / edit / delete slots (Face-to-Face with location, or Online with meeting link), approve / reject (with reason) / complete requests, upcoming list, history, notes, calendar
- Student: browse and filter slots, request in 3 steps, view requests, cancel (with confirmation), history, calendar
- Status workflow `Pending → Approved → Completed` or `Pending → Rejected` (and `Cancelled`)
- Double-booking prevention ("This consultation slot is no longer available.")
- In-app notifications and an e-mail **stub** (printed to the console and `email_outbox.log`)

## Tech stack
Python 3.10+ · Flask · Flask-SQLAlchemy · MySQL 8 (PyMySQL) · HTML/CSS (Jinja2 templates)

## Project structure
```
app.py            application factory, error pages
config.py         settings (SECRET_KEY, DATABASE_URL, 30-minute session)
models.py         database tables and status rules
services.py       ALL business rules (booking, status changes, validation, dashboards)
notifications.py  in-app notifications + e-mail stub
routes/           auth, admin, student, lecturer, notifications (thin: call services)
templates/        Jinja2 pages          static/css/style.css   styling
seed.py           creates tables + demo data      schema.sql   MySQL table definitions
tests/            automated tests (pytest)        docs/        design/test/process documents
```

## Run it locally
1. Install Python 3.10+ and MySQL 8 (with MySQL Workbench).
2. In Workbench run: `CREATE DATABASE mentormeet CHARACTER SET utf8mb4;`
3. In a terminal:
```bash
python -m venv venv
venv\Scripts\activate          # Windows   (macOS/Linux: source venv/bin/activate)
pip install -r requirements.txt
# set your own database password (Windows PowerShell shown; use export on macOS/Linux)
$env:DATABASE_URL="mysql+pymysql://root:YOURPASSWORD@localhost/mentormeet"
$env:SECRET_KEY="any-long-random-text"
python seed.py            # creates the tables and demo data
python app.py             # open http://127.0.0.1:5000
```
After pulling a change that alters the database, run `python seed.py --reset` (this **drops all data**).
`schema.sql` holds the same tables if you prefer to run SQL in Workbench.

## Demo accounts (password for all: `password123`)
| Role | Login ID | Name |
|---|---|---|
| Administrator | `admin@mentormeet.com` | System Admin |
| Student | `S1001` | Aina Sofea |
| Student | `S1002` | Daniel Tan |
| Lecturer | `L2001` | Dr. Lim Wei |
| Lecturer | `L2002` | Ms. Siti Aminah (online consultations) |
| Lecturer | `L2003` | Mr. Raj Kumar |

You can log in with the matric/staff number or the e-mail address.

## Tests
```bash
python -m pytest -v        # 31 automated tests (use an in-memory SQLite database)
```
Test cases and results: `docs/TEST_CASES.md`.

## Documentation
`docs/COMMIT_GUIDE.md` (team Git workflow) · `docs/MODIFICATIONS.md` (compulsory modifications) ·
`docs/TEST_CASES.md` · `docs/CONTRIBUTIONS.md` (D5) · `docs/DEPLOYMENT.md`
