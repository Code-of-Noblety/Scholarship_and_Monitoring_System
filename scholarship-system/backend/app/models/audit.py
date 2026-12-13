from ..extensions import db
from ..utils.clock import iso, utc_now


class AuditLog(db.Model):
    __tablename__ = "audit_logs"

    id = db.Column("audit_id", db.BigInteger().with_variant(db.Integer, "sqlite"),
                   primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.user_id"))
    action = db.Column(db.String(100), nullable=False)
    entity_type = db.Column(db.String(50))
    entity_id = db.Column(db.Integer)
    details = db.Column(db.String(1000), nullable=False, default="")
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    user = db.relationship("User")

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.user.username if self.user else "system",
            "action": self.action,
            "entity_type": self.entity_type,
            "entity_id": self.entity_id,
            "details": self.details,
            "created_at": iso(self.created_at),
        }
