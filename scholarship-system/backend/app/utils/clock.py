"""Time helpers. The database stores naive UTC datetimes."""

from datetime import datetime, timezone


def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def iso(value):
    """datetime/date -> ISO text for JSON (UTC datetimes end with Z)."""
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.isoformat(timespec="seconds") + "Z"
    return value.isoformat()
