"""Numbers and 'what to do next' items for the home page."""

from sqlalchemy import func

from ..constants import OPEN_STATUSES
from ..extensions import db
from ..models import Application, Disbursement, ProfileChangeRequest, Student, StudentDocument
from . import applications

ACTIONS = {
    "documents": "Go to documents",
    "billing": "View payment",
    "applications": "View applications",
    "programs": "Browse programs",
    "students": "Review requests",
}


def _item(text, page, action=None):
    return {"text": text, "page": page, "action": action or ACTIONS[page]}


def _admin_attention():
    items = []

    pending_docs = StudentDocument.query.filter_by(verification_status="Pending").count()
    if pending_docs:
        items.append(_item(f"{pending_docs} document(s) waiting for verification",
                           "documents", "Verify documents"))

    ready = 0
    for application in Application.query.filter(Application.status.in_(OPEN_STATUSES)):
        prog = applications.progress(application)
        if not (prog["missing"] or prog["pending"] or prog["rejected"]):
            ready += 1
    if ready:
        items.append(_item(f"{ready} application(s) fully documented and ready for a decision",
                           "applications", "Review"))

    unpaid = sum(
        1 for a in Application.query.filter_by(status="Approved")
        if not Disbursement.query.filter(
            Disbursement.application_id == a.id, Disbursement.status != "Cancelled").first()
    )
    if unpaid:
        items.append(_item(f"{unpaid} approved application(s) have no payment record yet",
                           "billing", "Process payment"))

    requests = ProfileChangeRequest.query.filter_by(status="Pending").count()
    if requests:
        items.append(_item(f"{requests} student profile change request(s) to review", "students"))

    return items


def _student_attention(student):
    items = []
    apps = Application.query.filter_by(student_id=student.id).order_by(Application.id.desc()).all()

    if not apps:
        return [_item("You have not applied yet. Browse the programs and pick one you qualify for.",
                      "programs")]

    needed, needers, steps = set(), [], []
    for application in apps:
        prog = applications.progress(application)
        step = applications.next_step(application, prog)
        steps.append((application, step))

        if step["gap"] and application.status in OPEN_STATUSES:
            needed.update(prog["missing"] + prog["rejected"])
            needers.append(f"APP-{application.id}")

    if needed:
        items.append(_item(
            "Upload or fix: " + ", ".join(sorted(needed)) + " (needed for "
            + ", ".join(needers) + "). Upload each one once and it is used for every application.",
            "documents", "Upload documents"))

    for application, step in steps:
        if step["gap"] and application.status in OPEN_STATUSES:
            continue
        items.append(_item(f"APP-{application.id} · {application.program.name}: {step['text']}",
                           step["page"]))

    return items


def build(user):
    query = Application.query
    if not user.is_admin:
        query = query.filter_by(student_id=user.student.id)

    apps = query.all()
    released = db.session.query(func.coalesce(func.sum(Disbursement.amount), 0)).filter(
        Disbursement.status == "Released")
    if not user.is_admin:
        released = released.join(Application).filter(Application.student_id == user.student.id)

    return {
        "stats": {
            "students": Student.query.count() if user.is_admin else None,
            "applications": len(apps),
            "approved": sum(a.status == "Approved" for a in apps),
            "pending": sum(a.status in OPEN_STATUSES for a in apps),
            "rejected": sum(a.status == "Rejected" for a in apps),
            "released_amount": float(released.scalar()),
        },
        "attention": _admin_attention() if user.is_admin else _student_attention(user.student),
        "recent_applications": [
            applications.serialize(a)
            for a in query.order_by(Application.id.desc()).limit(5)
        ],
    }
