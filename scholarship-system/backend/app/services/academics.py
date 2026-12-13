"""GPA records per term. Eligibility is calculated, never stored."""

import re

from ..constants import SEMESTERS
from ..extensions import db
from ..models import AcademicRecord, AcademicTerm, Student
from ..utils import validation as v
from ..utils.errors import ApiError
from ..utils.queries import get_or_404
from . import audit, eligibility

SCHOOL_YEAR_RE = re.compile(r"^(\d{4})-(\d{4})$")


def serialize(record):
    data = record.to_dict()
    names = [p.name for p in eligibility.programs_for_gpa(record.gpa)]
    data["qualifies_for"] = names
    data["eligibility"] = "Qualified" if names else "Not Qualified"
    return data


def list_for(user):
    query = AcademicRecord.query.order_by(AcademicRecord.id.desc())
    if not user.is_admin:
        query = query.filter_by(student_id=user.student.id)
    return [serialize(r) for r in query]


def summary_for(student):
    record = eligibility.latest_record(student.id)
    if record is None:
        return None
    data = serialize(record)
    return {"gpa": data["gpa"], "school_year": data["school_year"],
            "semester": data["semester"], "qualifies_for": data["qualifies_for"]}


def preview(gpa):
    return [p.name for p in eligibility.programs_for_gpa(gpa)]


def add_record(data, admin):
    student = get_or_404(Student, v.integer(data, "student_id", "Student"), "Student")

    school_year = v.text(data, "school_year", "School year", 9)
    match = SCHOOL_YEAR_RE.match(school_year)
    if not match or int(match.group(2)) != int(match.group(1)) + 1:
        raise ApiError("School year must look like 2026-2027.")

    semester = v.choice(data, "semester", "Semester", SEMESTERS)
    gpa = v.decimal(data, "gpa", "GPA", 1, 5)
    remarks = v.text(data, "remarks", "Remarks", 255, required=False)

    term = AcademicTerm.query.filter_by(school_year=school_year, semester=semester).first()
    if term is None:
        term = AcademicTerm(school_year=school_year, semester=semester)
        db.session.add(term)
        db.session.flush()

    if AcademicRecord.query.filter_by(student_id=student.id, term_id=term.id).first():
        raise ApiError("This student already has a record for that term.", 409)

    record = AcademicRecord(student_id=student.id, term_id=term.id, gpa=gpa,
                            remarks=remarks, recorded_by=admin.id)
    db.session.add(record)
    db.session.flush()

    audit.log("Academic record added",
              f"{student.full_name}, {semester} {school_year}, GPA {gpa}",
              "academic_record", record.id, user=admin)
    db.session.commit()
    return record
