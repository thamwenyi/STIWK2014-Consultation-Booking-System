"""Login / role guards (SCBS_01_06, SCBS_07_02)."""
from functools import wraps

from flask import abort, flash, g, redirect, url_for


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.user is None:
            flash("Please log in to continue.", "error")
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)
    return wrapped


def role_required(*roles):
    """Allow only users whose role is in `roles`; everyone else gets 403."""
    def decorator(view):
        @wraps(view)
        @login_required
        def wrapped(*args, **kwargs):
            if g.user.role not in roles:
                abort(403)
            return view(*args, **kwargs)
        return wrapped
    return decorator


def home_endpoint(user):
    """Endpoint of the dashboard that belongs to the user's role."""
    return {
        "STUDENT": "student.dashboard",
        "LECTURER": "lecturer.dashboard",
        "ADMIN": "admin.users",
    }[user.role]
