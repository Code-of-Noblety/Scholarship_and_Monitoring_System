"""Recording scholarship payments (disbursements)."""

from decimal import Decimal

from ..constants import PAYMENT_STATUSES
from ..extensions import db
from ..models import Application, Disbursement, PaymentMethod
from ..utils import validation as v
from ..utils.errors import ApiError
from ..utils.queries import get_or_404
from . import audit


def list_for(user):
    query = Disbursement.query.order_by(Disbursement.id.desc())

    if not user.is_admin:
        query = query.join(Application).filter(Application.student_id == user.student.id)

    return query.all()


def totals(disbursements):
    released = sum((d.amount for d in disbursements if d.status == "Released"), Decimal(0))
    return {
        "total_released": float(released),
        "records": len(disbursements),
        "pending": sum(d.status == "Pending" for d in disbursements),
        "released": sum(d.status == "Released" for d in disbursements),
    }


def save(disbursement, data, admin):
    application = get_or_404(Application, v.integer(data, "application_id", "Application"), "Application")
    if application.status != "Approved":
        raise ApiError("Only approved applications can be paid.")

    method = get_or_404(PaymentMethod, v.integer(data, "payment_method_id", "Payment method"), "Payment method")
    amount = v.decimal(data, "amount", "Amount", 0.01, 10_000_000)
    reference = v.text(data, "reference_number", "Reference number", 50)
    status = v.choice(data, "status", "Status", PAYMENT_STATUSES)
    release_date = v.iso_date(data, "release_date", "Release date", required=False)

    if status == "Released" and release_date is None:
        raise ApiError("Enter the release date for a released payment.")

    duplicate = Disbursement.query.filter(Disbursement.reference_number == reference)
    if disbursement is not None:
        duplicate = duplicate.filter(Disbursement.id != disbursement.id)
    if duplicate.first():
        raise ApiError("That reference number is already used.", 409)

    creating = disbursement is None
    if creating:
        disbursement = Disbursement()
        db.session.add(disbursement)

    disbursement.application_id = application.id
    disbursement.payment_method_id = method.id
    disbursement.amount = amount
    disbursement.reference_number = reference
    disbursement.release_date = release_date
    disbursement.status = status
    disbursement.processed_by = admin.id
    db.session.flush()

    audit.log("Payment created" if creating else "Payment edited",
              f"APP-{application.id}, PHP {amount}, {status}, ref {reference}",
              "disbursement", disbursement.id, user=admin)
    db.session.commit()
    return disbursement
