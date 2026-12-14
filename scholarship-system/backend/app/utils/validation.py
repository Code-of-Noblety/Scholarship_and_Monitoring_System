"""Small input checkers. Each returns a clean value or raises ApiError."""

import re
from datetime import date
from decimal import Decimal, InvalidOperation

from flask import request

from .errors import ApiError

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_RE = re.compile(r"^[0-9+\-\s()]{7,20}$")
USERNAME_RE = re.compile(r"^[A-Za-z0-9_.]{3,50}$")


def json_body():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ApiError("Send the data as a JSON object.")
    return data


def text(data, key, label, max_len=255, required=True):
    value = data.get(key)
    value = "" if value is None else str(value).strip()
    if not value:
        if required:
            raise ApiError(f"{label} is required.")
        return None
    if len(value) > max_len:
        raise ApiError(f"{label} must be {max_len} characters or fewer.")
    return value


def integer(data, key, label, minimum=None, maximum=None):
    try:
        value = int(data.get(key))
    except (TypeError, ValueError):
        raise ApiError(f"{label} must be a whole number.")
    if minimum is not None and value < minimum:
        raise ApiError(f"{label} must be at least {minimum}.")
    if maximum is not None and value > maximum:
        raise ApiError(f"{label} must be at most {maximum}.")
    return value


def decimal(data, key, label, minimum=None, maximum=None, places=2):
    try:
        value = Decimal(str(data.get(key))).quantize(Decimal(10) ** -places)
    except (InvalidOperation, TypeError, ValueError):
        raise ApiError(f"{label} must be a number.")
    if minimum is not None and value < Decimal(str(minimum)):
        raise ApiError(f"{label} must be at least {minimum}.")
    if maximum is not None and value > Decimal(str(maximum)):
        raise ApiError(f"{label} must be at most {maximum}.")
    return value


def choice(data, key, label, options):
    value = data.get(key)
    if value not in options:
        raise ApiError(f"{label} must be one of: {', '.join(map(str, options))}.")
    return value


def email(data, key="email"):
    value = text(data, key, "Email", 120)
    if not EMAIL_RE.match(value):
        raise ApiError("Enter a valid email address.")
    return value


def phone(data, key="contact_number"):
    value = text(data, key, "Contact number", 20)
    if not PHONE_RE.match(value):
        raise ApiError("Enter a valid contact number.")
    return value


def username(data, key="username"):
    value = text(data, key, "Username", 50)
    if not USERNAME_RE.match(value):
        raise ApiError(
            "Username must be 3-50 characters: letters, numbers, dot or underscore."
        )
    return value


def password(data, key="password"):
    value = data.get(key)
    if not isinstance(value, str) or len(value) < 8:
        raise ApiError("Password must be at least 8 characters.")
    if len(value) > 128:
        raise ApiError("Password is too long.")
    return value


def iso_date(data, key, label, required=True):
    value = data.get(key)
    if not value:
        if required:
            raise ApiError(f"{label} is required.")
        return None
    try:
        return date.fromisoformat(str(value))
    except ValueError:
        raise ApiError(f"{label} must be a date like 2026-12-31.")

def person_name(data):
    """(first, middle or None, last) from a request body."""
    return (
        text(data, "first_name", "First name", 50),
        text(data, "middle_name", "Middle name", 50, required=False),
        text(data, "last_name", "Last name", 50),
    )
