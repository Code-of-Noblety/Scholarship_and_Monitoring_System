"""GPA eligibility. Lower GPA is better (1.00 is the highest grade)."""

from decimal import Decimal

from ..models import AcademicRecord, ScholarshipProgram


def meets(gpa, program):
    return Decimal(str(gpa)) <= Decimal(str(program.min_gpa))


def latest_record(student_id):
    return (
        AcademicRecord.query.filter_by(student_id=student_id)
        .order_by(AcademicRecord.recorded_at.desc(), AcademicRecord.id.desc())
        .first()
    )


def programs_for_gpa(gpa):
    """Active programs whose GPA requirement this GPA satisfies."""
    return [
        p for p in ScholarshipProgram.query.filter_by(status="Active")
        .order_by(ScholarshipProgram.id)
        if meets(gpa, p)
    ]


def fit(student, program):
    """How a student's latest GPA compares with a program."""
    record = latest_record(student.id)

    if record is None:
        return {"state": "none", "gpa": None}

    return {
        "state": "ok" if meets(record.gpa, program) else "bad",
        "gpa": float(record.gpa),
    }
