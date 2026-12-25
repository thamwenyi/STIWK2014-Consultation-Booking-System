import pymysql
pymysql.install_as_MySQLdb()
"""MentorMeet - Student Consultation Booking System (application factory)."""
from datetime import datetime

from flask import Flask, g, redirect, render_template, session, url_for

import services
from auth_utils import home_endpoint
from config import Config
from extensions import db
from models import User


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)
    db.init_app(app)

    from routes.admin import admin_bp
    from routes.auth import auth_bp
    from routes.lecturer import lecturer_bp
    from routes.notifications import notifications_bp
    from routes.student import student_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(notifications_bp)
    app.register_blueprint(student_bp, url_prefix="/student")
    app.register_blueprint(lecturer_bp, url_prefix="/lecturer")
    app.register_blueprint(admin_bp, url_prefix="/admin")

    @app.before_request
    def load_user():
        g.user = None
        user_id = session.get("user_id")
        if user_id:
            user = db.session.get(User, user_id)
            if user and user.is_active:
                g.user = user
            else:
                session.clear()

    @app.context_processor
    def inject_globals():
        unread = services.unread_count(g.user.user_id) if g.user and g.user.role != "ADMIN" else 0
        return {"current_user": g.user, "now": datetime.now(), "unread_count": unread}

    @app.route("/")
    def index():
        if g.user:
            return redirect(url_for(home_endpoint(g.user)))
        return redirect(url_for("auth.login"))

    @app.errorhandler(403)
    def forbidden(_e):
        return render_template("403.html"), 403

    @app.errorhandler(404)
    def not_found(_e):
        return render_template("404.html"), 404

    return app


if __name__ == "__main__":
    create_app().run(debug=True)

