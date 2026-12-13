from ..extensions import db
from ..utils.clock import iso, utc_now


class PaymentMethod(db.Model):
    __tablename__ = "payment_methods"

    id = db.Column("payment_method_id", db.Integer, primary_key=True)
    name = db.Column("method_name", db.String(40), nullable=False, unique=True)

    def to_dict(self):
        return {"id": self.id, "name": self.name}


class Disbursement(db.Model):
    __tablename__ = "disbursements"

    id = db.Column("disbursement_id", db.Integer, primary_key=True)
    application_id = db.Column(
        db.Integer, db.ForeignKey("applications.application_id"), nullable=False
    )
    payment_method_id = db.Column(
        db.Integer, db.ForeignKey("payment_methods.payment_method_id"), nullable=False
    )
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    reference_number = db.Column(db.String(50), nullable=False, unique=True)
    release_date = db.Column(db.Date)
    status = db.Column(db.String(10), nullable=False, default="Pending")
    processed_by = db.Column(db.Integer, db.ForeignKey("users.user_id"))
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    application = db.relationship("Application")
    method = db.relationship("PaymentMethod")
    processor = db.relationship("User")

    def to_dict(self):
        return {
            "id": self.id,
            "application": {
                "id": self.application.id,
                "program_name": self.application.program.name,
                "student_name": self.application.student.full_name,
            },
            "amount": float(self.amount),
            "payment_method": self.method.to_dict(),
            "reference_number": self.reference_number,
            "release_date": iso(self.release_date),
            "status": self.status,
            "processed_by": self.processor.username if self.processor else None,
        }
