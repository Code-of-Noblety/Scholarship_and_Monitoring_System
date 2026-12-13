from flask import Blueprint, g, jsonify, request

from ..models import ProfileChangeRequest
from ..services import students
from ..utils.auth import admin_required, login_required, student_required
from ..utils.queries import get_or_404
from ..utils.validation import json_body

bp = Blueprint("change_requests", __name__, url_prefix="/api/change-requests")


@bp.get("")
@login_required
def list_requests():
    query = ProfileChangeRequest.query.order_by(ProfileChangeRequest.id.desc())

    if not g.user.is_admin:
        query = query.filter_by(student_id=g.student.id)
    if request.args.get("status"):
        query = query.filter_by(status=request.args["status"])

    return jsonify({"items": [r.to_dict(students.value_label) for r in query]})


@bp.post("")
@student_required
def create_request():
    created = students.create_change_request(g.student, json_body())
    return jsonify(created.to_dict(students.value_label)), 201


@bp.patch("/<int:request_id>")
@admin_required
def decide_request(request_id):
    item = get_or_404(ProfileChangeRequest, request_id, "Request")
    decided = students.decide_change_request(item, json_body(), g.user)
    return jsonify(decided.to_dict(students.value_label))
