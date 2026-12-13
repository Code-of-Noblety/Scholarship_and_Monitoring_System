from ..extensions import db
from ..utils.clock import utc_now
from .document import DocumentType

# Many-to-many link: which document types a program requires.
program_requirements = db.Table(
    "program_requirements",
    db.Column(
        "program_id",
        db.Integer,
        db.ForeignKey("scholarship_programs.program_id"),
        primary_key=True,
    ),
    db.Column(
        "document_type_id",
        db.Integer,
        db.ForeignKey("document_types.document_type_id"),
        primary_key=True,
    ),
)


class ScholarshipProgram(db.Model):
    __tablename__ = "scholarship_programs"

    id = db.Column("program_id", db.Integer, primary_key=True)
    name = db.Column("program_name", db.String(100), nullable=False, unique=True)
    description = db.Column(db.String(500), nullable=False)
    min_gpa = db.Column(db.Numeric(3, 2), nullable=False)
    status = db.Column(db.String(10), nullable=False, default="Active")
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    requirements = db.relationship(
        DocumentType, secondary=program_requirements, order_by=DocumentType.id
    )

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "min_gpa": float(self.min_gpa),
            "status": self.status,
            "requirements": [t.to_dict() for t in self.requirements],
        }
