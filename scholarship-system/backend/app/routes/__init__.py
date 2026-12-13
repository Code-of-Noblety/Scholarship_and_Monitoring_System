"""One blueprint per feature. This file plugs them all into the app."""

from . import (
    academics, applications, audit, auth, change_requests, dashboard,
    documents, lookups, payments, programs, students, users,
)

ALL_BLUEPRINTS = (
    auth, lookups, dashboard, programs, students, change_requests,
    academics, applications, documents, payments, users, audit,
)


def register_routes(app):
    for module in ALL_BLUEPRINTS:
        app.register_blueprint(module.bp)
