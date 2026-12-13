from flask import Blueprint, jsonify

from ..constants import SEMESTERS, YEAR_LEVELS
from ..models import Course, DocumentType, PaymentMethod

bp = Blueprint("lookups", __name__, url_prefix="/api/lookups")


@bp.get("")
def lookups():
    """Dropdown lists. Public, because the register page needs the courses."""
    return jsonify({
        "courses": [c.to_dict() for c in Course.query.filter_by(is_active=True).order_by(Course.name)],
        "document_types": [t.to_dict() for t in DocumentType.query.order_by(DocumentType.id)],
        "payment_methods": [m.to_dict() for m in PaymentMethod.query.order_by(PaymentMethod.id)],
        "semesters": list(SEMESTERS),
        "year_levels": list(YEAR_LEVELS),
    })
