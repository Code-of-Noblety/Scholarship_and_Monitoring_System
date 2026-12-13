from flask import Blueprint, g, jsonify

from ..services import dashboard
from ..utils.auth import login_required

bp = Blueprint("dashboard", __name__, url_prefix="/api/dashboard")


@bp.get("")
@login_required
def home():
    return jsonify(dashboard.build(g.user))
