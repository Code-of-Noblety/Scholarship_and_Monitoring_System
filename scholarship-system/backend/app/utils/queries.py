from ..extensions import db
from .errors import ApiError


def get_or_404(model, primary_key, label="Record"):
    item = db.session.get(model, primary_key)
    if item is None:
        raise ApiError(f"{label} not found.", 404)
    return item
