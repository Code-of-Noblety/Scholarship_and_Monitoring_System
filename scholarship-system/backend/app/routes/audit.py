from flask import Blueprint, jsonify

from ..models import AuditLog
from ..utils.auth import admin_required

bp = Blueprint("audit", __name__, url_prefix="/api/audit")


@bp.get("")
@admin_required
def list_audit():
    items = AuditLog.query.order_by(AuditLog.id.desc()).limit(200).all()
    return jsonify({"items": [a.to_dict() for a in items]})
