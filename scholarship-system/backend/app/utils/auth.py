"""Login checks used as decorators on the routes."""

from functools import wraps

from flask import g, session

from ..extensions import db
from ..models import User
from .errors import ApiError


def _load_user():
    user_id = session.get("user_id")
    user = db.session.get(User, user_id) if user_id else None

    if user is None or not user.is_active:
        session.clear()
        raise ApiError("Please sign in.", 401)

    if user.student and user.student.status == "Inactive":
        session.clear()
        raise ApiError("Your student account is inactive. Contact the administrator.", 403)

    g.user = user
    g.student = user.student          # None for administrators


def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        _load_user()
        return view(*args, **kwargs)
    return wrapper


def admin_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        _load_user()
        if not g.user.is_admin:
            raise ApiError("Only administrators can do this.", 403)
        return view(*args, **kwargs)
    return wrapper


def student_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        _load_user()
        if g.student is None:
            raise ApiError("Only applicants can do this.", 403)
        return view(*args, **kwargs)
    return wrapper
