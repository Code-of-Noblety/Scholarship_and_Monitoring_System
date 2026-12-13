from flask import Blueprint, g, jsonify, session

from ..services import auth
from ..utils.auth import login_required
from ..utils.validation import json_body

bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@bp.post("/register")
def register():
    user = auth.register_student(json_body())
    return jsonify({"user": auth.describe(user)}), 201


@bp.post("/login")
def login():
    data = json_body()
    user = auth.authenticate(data.get("username"), data.get("password"))

    session.clear()                      # start a fresh session on every login
    session["user_id"] = user.id
    return jsonify({"user": auth.describe(user)})


@bp.post("/logout")
def logout():
    session.clear()
    return jsonify({"ok": True})


@bp.get("/me")
@login_required
def me():
    return jsonify({"user": auth.describe(g.user)})
