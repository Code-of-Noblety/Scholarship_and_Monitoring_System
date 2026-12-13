"""Shared objects that other modules import (avoids circular imports)."""

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
