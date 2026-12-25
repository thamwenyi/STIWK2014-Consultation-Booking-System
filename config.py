"""Application configuration. Values come from environment variables."""
import os
from datetime import timedelta


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-me")
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", "mysql+pymysql://root:Twy_050324@localhost/mentormeet"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # SCBS_07_03: a session expires after 30 minutes of inactivity.
    # The session is permanent and refreshed on every request, so the
    # 30 minutes are counted from the user's last request.
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=30)
    SESSION_REFRESH_EACH_REQUEST = True
