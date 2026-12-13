"""Administrator-side account management."""

from ..constants import ROLE_ADMIN
from ..extensions import db
from ..models import Role, User
from ..utils import validation as v
from ..utils.errors import ApiError
from . import audit


def create_admin(data, admin):
    username = v.username(data)
    password = v.password(data)

    if User.query.filter_by(username=username).first():
        raise ApiError("That username already exists.", 409)

    user = User(username=username, role=Role.query.filter_by(name=ROLE_ADMIN).one())
    user.set_password(password)
    db.session.add(user)
    db.session.flush()

    audit.log("Administrator created", f"Username: {username}", "user", user.id, user=admin)
    db.session.commit()
    return user


def reset_password(user, data, admin):
    user.set_password(v.password(data))
    audit.log("Password reset", f"Account: {user.username}", "user", user.id, user=admin)
    db.session.commit()


def set_active(user, data, admin):
    active = bool(data.get("is_active"))

    if user.id == admin.id and not active:
        raise ApiError("You cannot deactivate your own account.")

    user.is_active = active
    audit.log("Account activated" if active else "Account deactivated",
              f"Account: {user.username}", "user", user.id, user=admin)
    db.session.commit()
