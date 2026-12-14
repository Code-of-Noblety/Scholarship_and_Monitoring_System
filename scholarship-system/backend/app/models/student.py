from ..extensions import db
from ..utils.clock import iso, utc_now


class Course(db.Model):
    __tablename__ = "courses"

    id = db.Column("course_id", db.Integer, primary_key=True)
    name = db.Column("course_name", db.String(100), nullable=False, unique=True)
    is_active = db.Column(db.Boolean, nullable=False, default=True)

    def to_dict(self):
        return {"id": self.id, "name": self.name}


class Student(db.Model):
    __tablename__ = "students"

    id = db.Column("student_id", db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.user_id"), nullable=False, unique=True
    )
    student_number = db.Column(db.String(20), nullable=False, unique=True)
    # full_name = db.Column(db.String(100), nullable=False)
    first_name = db.Column(db.String(50), nullable=False)
    middle_name = db.Column(db.String(50), nullable=True)
    last_name = db.Column(db.String(50), nullable=False)
    course_id = db.Column(
        db.Integer, db.ForeignKey("courses.course_id"), nullable=False
    )
    year_level = db.Column(db.Integer, nullable=False)
    email = db.Column(db.String(120), nullable=False, unique=True)
    contact_number = db.Column(db.String(20), nullable=False)
    status = db.Column(db.String(10), nullable=False, default="Active")
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    user = db.relationship("User", back_populates="student")
    course = db.relationship("Course")

    @property
    def full_name(self):
        """Built from the three name columns. Never stored twice."""
        parts = (self.first_name, self.middle_name, self.last_name)
        return " ".join(p for p in parts if p)

    def to_dict(self):
        return {
            "id": self.id,
            "student_number": self.student_number,
            "first_name": self.first_name,
            "middle_name": self.middle_name,
            "last_name": self.last_name,
            "full_name": self.full_name,
            "course": self.course.to_dict(),
            "year_level": self.year_level,
            "email": self.email,
            "contact_number": self.contact_number,
            "status": self.status,
        }

    # def to_dict(self):
    #     return {
    #         "id": self.id,
    #         "student_number": self.student_number,
    #         "full_name": self.full_name,
    #         "course": self.course.to_dict(),
    #         "year_level": self.year_level,
    #         "email": self.email,
    #         "contact_number": self.contact_number,
    #         "status": self.status,
    #     }


class ProfileChangeRequest(db.Model):
    __tablename__ = "profile_change_requests"

    id = db.Column("request_id", db.Integer, primary_key=True)
    student_id = db.Column(
        db.Integer, db.ForeignKey("students.student_id"), nullable=False
    )
    field_name = db.Column(db.String(20), nullable=False)
    old_value = db.Column(db.String(150), nullable=False)
    new_value = db.Column(db.String(150), nullable=False)
    reason = db.Column(db.String(500), nullable=False)
    status = db.Column(db.String(10), nullable=False, default="Pending")
    admin_note = db.Column(db.String(500))
    reviewed_by = db.Column(db.Integer, db.ForeignKey("users.user_id"))
    requested_at = db.Column(db.DateTime, nullable=False, default=utc_now)
    reviewed_at = db.Column(db.DateTime)

    student = db.relationship("Student")

    def to_dict(self, label):
        """label(field, raw_value) -> readable text (e.g. course_id -> name)."""
        return {
            "id": self.id,
            "student": {"id": self.student.id, "full_name": self.student.full_name},
            "field_name": self.field_name,
            "old_value": label(self.field_name, self.old_value),
            "new_value": label(self.field_name, self.new_value),
            "reason": self.reason,
            "status": self.status,
            "admin_note": self.admin_note,
            "requested_at": iso(self.requested_at),
            "reviewed_at": iso(self.reviewed_at),
        }
