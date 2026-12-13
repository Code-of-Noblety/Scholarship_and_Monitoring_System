from flask import Blueprint, g, jsonify

from ..models import ScholarshipProgram
from ..services import programs
from ..utils.auth import admin_required, login_required
from ..utils.queries import get_or_404
from ..utils.validation import json_body

bp = Blueprint("programs", __name__, url_prefix="/api/programs")


@bp.get("")
@login_required
def list_programs():
    return jsonify({"items": programs.list_for(g.user)})


@bp.post("")
@admin_required
def create_program():
    program = programs.save(None, json_body(), g.user)
    return jsonify(program.to_dict()), 201


@bp.put("/<int:program_id>")
@admin_required
def update_program(program_id):
    program = get_or_404(ScholarshipProgram, program_id, "Program")
    return jsonify(programs.save(program, json_body(), g.user).to_dict())
