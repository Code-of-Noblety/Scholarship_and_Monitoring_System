from flask import Blueprint, g, jsonify

from ..models import Student
from ..services import students
from ..utils.auth import admin_required, student_required
from ..utils.queries import get_or_404
from ..utils.validation import json_body

bp = Blueprint("students", __name__, url_prefix="/api/students")


@bp.get("")
@admin_required
def list_students():
    items = Student.query.order_by(Student.id).all()
    return jsonify({"items": [students.serialize(s) for s in items]})


@bp.get("/me")
@student_required
def my_profile():
    return jsonify(students.serialize(g.student))


@bp.patch("/me")
@student_required
def update_my_profile():
    student = students.update_own_profile(g.student, json_body())
    return jsonify(students.serialize(student))


@bp.patch("/<int:student_id>")
@admin_required
def update_student(student_id):
    student = get_or_404(Student, student_id, "Student")
    return jsonify(students.serialize(students.admin_update(student, json_body(), g.user)))
