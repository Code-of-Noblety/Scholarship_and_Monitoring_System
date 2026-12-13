"""Scholarship programs and their required documents."""

from ..constants import PROGRAM_STATUSES
from ..extensions import db
from ..models import Application, DocumentType, ScholarshipProgram
from ..utils import validation as v
from ..utils.errors import ApiError
from . import audit, eligibility


def list_for(user):
    query = ScholarshipProgram.query.order_by(ScholarshipProgram.id)

    if user.is_admin:
        return [p.to_dict() for p in query]

    items = []
    for program in query.filter_by(status="Active"):
        data = program.to_dict()
        data["fit"] = eligibility.fit(user.student, program)

        application = Application.query.filter(
            Application.student_id == user.student.id,
            Application.program_id == program.id,
            Application.status != "Rejected",
        ).first()
        data["application"] = (
            {"id": application.id, "status": application.status} if application else None
        )
        items.append(data)

    return items


def save(program, data, admin):
    name = v.text(data, "name", "Program name", 100)
    description = v.text(data, "description", "Description", 500)
    min_gpa = v.decimal(data, "min_gpa", "GPA requirement", 1, 5)
    status = v.choice(data, "status", "Status", PROGRAM_STATUSES)

    ids = data.get("requirement_ids")
    if not isinstance(ids, list) or not ids:
        raise ApiError("Select at least one required document.")

    types = DocumentType.query.filter(DocumentType.id.in_(ids)).all()
    if len(types) != len(set(ids)):
        raise ApiError("One of the selected documents does not exist.")

    duplicate = ScholarshipProgram.query.filter(ScholarshipProgram.name == name)
    if program is not None:
        duplicate = duplicate.filter(ScholarshipProgram.id != program.id)
    if duplicate.first():
        raise ApiError("A program with this name already exists.", 409)

    creating = program is None
    if creating:
        program = ScholarshipProgram()
        db.session.add(program)

    program.name, program.description = name, description
    program.min_gpa, program.status = min_gpa, status
    program.requirements = types
    db.session.flush()

    audit.log("Program created" if creating else "Program edited",
              f"{name}, GPA {min_gpa}, {status}", "program", program.id, user=admin)
    db.session.commit()
    return program
