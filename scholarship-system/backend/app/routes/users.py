from flask import Blueprint, g, jsonify

from ..models import User
from ..services import users
from ..utils.auth import admin_required
from ..utils.queries import get_or_404
from ..utils.validation import json_body

bp = Blueprint("users", __name__, url_prefix="/api/users")


@bp.get("")
@admin_required
def list_users():
    return jsonify({"items": [u.to_dict() for u in User.query.order_by(User.id)]})


@bp.post("")
@admin_required
def create_admin():
    return jsonify(users.create_admin(json_body(), g.user).to_dict()), 201


@bp.post("/<int:user_id>/reset-password")
@admin_required
def reset_password(user_id):
    users.reset_password(get_or_404(User, user_id, "User"), json_body(), g.user)
    return jsonify({"ok": True})


@bp.patch("/<int:user_id>")
@admin_required
def set_active(user_id):
    user = get_or_404(User, user_id, "User")
    users.set_active(user, json_body(), g.user)
    return jsonify(user.to_dict())
