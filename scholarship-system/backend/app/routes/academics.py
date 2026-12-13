from flask import Blueprint, g, jsonify, request

from ..services import academics
from ..utils.auth import admin_required, login_required
from ..utils.validation import decimal, json_body

bp = Blueprint("academics", __name__, url_prefix="/api/academic-records")


@bp.get("")
@login_required
def list_records():
    body = {"items": academics.list_for(g.user)}
    if g.student:
        body["summary"] = academics.summary_for(g.student)
    return jsonify(body)


@bp.post("")
@admin_required
def add_record():
    record = academics.add_record(json_body(), g.user)
    return jsonify(academics.serialize(record)), 201


@bp.get("/preview")
@admin_required
def preview():
    """Live 'which programs does this GPA qualify for?' for the form."""
    gpa = decimal(request.args, "gpa", "GPA", 1, 5)
    return jsonify({"qualifies_for": academics.preview(gpa)})
