from flask import Blueprint, g, jsonify, request

from ..models import Application
from ..services import applications
from ..utils.auth import admin_required, login_required, student_required
from ..utils.queries import get_or_404
from ..utils.validation import integer, json_body

bp = Blueprint("applications", __name__, url_prefix="/api/applications")


@bp.get("")
@login_required
def list_applications():
    return jsonify({"items": applications.list_for(g.user, request.args.get("status"))})


@bp.post("")
@student_required
def apply():
    program_id = integer(json_body(), "program_id", "Program")
    application = applications.submit(g.student, program_id)
    return jsonify(applications.serialize(application)), 201


@bp.get("/<int:application_id>")
@admin_required
def get_application(application_id):
    application = get_or_404(Application, application_id, "Application")
    return jsonify(applications.detail(application))


@bp.patch("/<int:application_id>/review")
@admin_required
def review_application(application_id):
    application = get_or_404(Application, application_id, "Application")
    applications.review(application, json_body(), g.user)
    return jsonify(applications.detail(application))
