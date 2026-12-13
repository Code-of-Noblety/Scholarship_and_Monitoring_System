"""Writes the audit trail. Callers commit the session themselves."""

from flask import g

from ..extensions import db
from ..models import AuditLog


def log(action, details="", entity_type=None, entity_id=None, user=None):
    user = user or g.get("user")

    db.session.add(AuditLog(
        user_id=user.id if user else None,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        details=details[:1000],
    ))


def changes(labels, before, after):
    """['Email: a -> b', ...] for every key whose value differs."""
    return [
        f"{labels.get(key, key)}: {before.get(key) or 'empty'} -> {after[key] or 'empty'}"
        for key in after
        if str(before.get(key) or "") != str(after[key] or "")
    ]
