from werkzeug.security import check_password_hash, generate_password_hash

from ..constants import ROLE_ADMIN
from ..extensions import db
from ..utils.clock import iso, utc_now


class Role(db.Model):
    __tablename__ = "roles"

    id = db.Column("role_id", db.Integer, primary_key=True)
    name = db.Column("role_name", db.String(30), nullable=False, unique=True)


class User(db.Model):
    __tablename__ = "users"

    id = db.Column("user_id", db.Integer, primary_key=True)
    role_id = db.Column(db.Integer, db.ForeignKey("roles.role_id"), nullable=False)
    username = db.Column(db.String(50), nullable=False, unique=True)
    password_hash = db.Column(db.String(255), nullable=False)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)
    last_login_at = db.Column(db.DateTime)

    role = db.relationship("Role")
    student = db.relationship("Student", back_populates="user", uselist=False)

    @property
    def is_admin(self):
        return self.role.name == ROLE_ADMIN

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "role": self.role.name,
            "is_active": self.is_active,
            "created_at": iso(self.created_at),
        }
