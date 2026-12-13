from ..extensions import db
from ..utils.clock import iso, utc_now


class AcademicTerm(db.Model):
    __tablename__ = "academic_terms"

    id = db.Column("term_id", db.Integer, primary_key=True)
    school_year = db.Column(db.String(9), nullable=False)
    semester = db.Column(db.String(20), nullable=False)

    __table_args__ = (
        db.UniqueConstraint("school_year", "semester", name="uq_terms_year_semester"),
    )


class AcademicRecord(db.Model):
    __tablename__ = "academic_records"

    id = db.Column("record_id", db.Integer, primary_key=True)
    student_id = db.Column(
        db.Integer, db.ForeignKey("students.student_id"), nullable=False
    )
    term_id = db.Column(
        db.Integer, db.ForeignKey("academic_terms.term_id"), nullable=False
    )
    gpa = db.Column(db.Numeric(3, 2), nullable=False)
    remarks = db.Column(db.String(255))
    recorded_by = db.Column(db.Integer, db.ForeignKey("users.user_id"))
    recorded_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    student = db.relationship("Student")
    term = db.relationship("AcademicTerm")

    __table_args__ = (
        db.UniqueConstraint("student_id", "term_id", name="uq_records_student_term"),
    )

    def to_dict(self):
        return {
            "id": self.id,
            "student": {"id": self.student.id, "full_name": self.student.full_name},
            "school_year": self.term.school_year,
            "semester": self.term.semester,
            "gpa": float(self.gpa),
            "remarks": self.remarks,
            "recorded_at": iso(self.recorded_at),
        }
