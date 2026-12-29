# Deploying to a free cloud host

The app is a standard WSGI Flask app (`app:create_app()`), so any Python host works. The easiest free option
for a Flask + MySQL student project is **PythonAnywhere** (free account includes one web app and a MySQL
database). Free-tier limits change - check https://help.pythonanywhere.com/pages/FreeAccountsFeatures/
before relying on it (one web app, web apps must be re-activated periodically, restricted outbound internet).
This file was not tested on a live host from here.

## PythonAnywhere outline
1. Create a free account → **Databases** tab → set a MySQL password → create a database. Its name looks like
   `youruser$mentormeet`; the host is shown on the same page (e.g. `youruser.mysql.pythonanywhere-services.com`).
2. **Consoles → Bash**: `git clone <your repo>`, then
   ```bash
   cd STIW2014-Consultation-Booking-System
   python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt
   ```
3. **Web** tab → *Add a new web app* → Flask (manual configuration) → set the virtualenv path.
   Edit the WSGI file:
   ```python
   import os, sys
   path = "/home/youruser/STIW2014-Consultation-Booking-System"
   if path not in sys.path: sys.path.insert(0, path)
   os.environ["SECRET_KEY"] = "put-a-long-random-string-here"
   os.environ["DATABASE_URL"] = "mysql+pymysql://youruser:DBPASSWORD@youruser.mysql.pythonanywhere-services.com/youruser$mentormeet"
   from app import create_app
   application = create_app()
   ```
4. In the Bash console (with the same two environment variables exported) run `python seed.py`.
5. Reload the web app. Do not commit passwords - keep them only in the WSGI file / environment.

## Before the demo
- Change the demo passwords (admin → Edit account) or deactivate demo accounts if the site is public.
- Real e-mail is NOT sent: `notifications.send_email_stub` only logs. Free hosts usually restrict SMTP anyway.
