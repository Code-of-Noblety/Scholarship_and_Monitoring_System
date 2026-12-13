from ..extensions import db
from ..utils.clock import iso, utc_now


class DocumentType(db.Model):
    __tablename__ = "document_types"

    id = db.Column("document_type_id", db.Integer, primary_key=True)
    name = db.Column("type_name", db.String(60), nullable=False, unique=True)

    def to_dict(self):
        return {"id": self.id, "name": self.name}


class StudentDocument(db.Model):
    """One current file per student per document type."""

    __tablename__ = "student_documents"

    id = db.Column("document_id", db.Integer, primary_key=True)
    student_id = db.Column(
        db.Integer, db.ForeignKey("students.student_id"), nullable=False
    )
    document_type_id = db.Column(
        db.Integer, db.ForeignKey("document_types.document_type_id"), nullable=False
    )
    original_filename = db.Column(db.String(255), nullable=False)
    stored_filename = db.Column(db.String(100), nullable=False, unique=True)
    mime_type = db.Column(db.String(100), nullable=False)
    file_size = db.Column(db.Integer, nullable=False)
    uploaded_at = db.Column(db.DateTime, nullable=False, default=utc_now)
    verification_status = db.Column(db.String(10), nullable=False, default="Pending")
    remarks = db.Column(db.String(255))
    verified_by = db.Column(db.Integer, db.ForeignKey("users.user_id"))
    verified_at = db.Column(db.DateTime)

    student = db.relationship("Student")
    document_type = db.relationship("DocumentType")

    __table_args__ = (
        db.UniqueConstraint(
            "student_id", "document_type_id", name="uq_documents_student_type"
        ),
    )

    def to_dict(self):
        return {
            "id": self.id,
            "document_type": self.document_type.to_dict(),
            "file_name": self.original_filename,
            "uploaded_at": iso(self.uploaded_at),
            "verification_status": self.verification_status,
            "remarks": self.remarks,
        }
