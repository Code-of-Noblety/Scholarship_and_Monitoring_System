from flask import Blueprint, g, jsonify

from ..models import Disbursement
from ..services import payments
from ..utils.auth import admin_required, login_required
from ..utils.queries import get_or_404
from ..utils.validation import json_body

bp = Blueprint("payments", __name__, url_prefix="/api/disbursements")


@bp.get("")
@login_required
def list_disbursements():
    items = payments.list_for(g.user)
    return jsonify({"items": [d.to_dict() for d in items], "totals": payments.totals(items)})


@bp.post("")
@admin_required
def create_disbursement():
    return jsonify(payments.save(None, json_body(), g.user).to_dict()), 201


@bp.put("/<int:disbursement_id>")
@admin_required
def update_disbursement(disbursement_id):
    item = get_or_404(Disbursement, disbursement_id, "Payment")
    return jsonify(payments.save(item, json_body(), g.user).to_dict())
