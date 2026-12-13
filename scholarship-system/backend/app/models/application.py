from ..extensions import db
from ..utils.clock import iso, utc_now


class Application(db.Model):
    __tablename__ = "applications"

    id = db.Column("application_id", db.Integer, primary_key=True)
    student_id = db.Column(
        db.Integer, db.ForeignKey("students.student_id"), nullable=False
    )
    program_id = db.Column(
        db.Integer, db.ForeignKey("scholarship_programs.program_id"), nullable=False
    )
    status = db.Column(db.String(15), nullable=False, default="Submitted")
    applied_at = db.Column(db.DateTime, nullable=False, default=utc_now)
    admin_remarks = db.Column(db.String(500))
    reviewed_by = db.Column(db.Integer, db.ForeignKey("users.user_id"))
    reviewed_at = db.Column(db.DateTime)

    student = db.relationship("Student")
    program = db.relationship("ScholarshipProgram")
    reviewer = db.relationship("User")

    def to_dict(self):
        return {
            "id": self.id,
            "student": {
                "id": self.student.id,
                "full_name": self.student.full_name,
                "student_number": self.student.student_number,
            },
            "program": {"id": self.program.id, "name": self.program.name},
            "status": self.status,
            "applied_at": iso(self.applied_at),
            "admin_remarks": self.admin_remarks,
            "reviewed_by": self.reviewer.username if self.reviewer else None,
        }
