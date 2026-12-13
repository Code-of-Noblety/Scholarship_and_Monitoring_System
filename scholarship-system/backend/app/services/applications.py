"""Applying for a scholarship and reviewing applications."""

from ..constants import APPLICATION_STATUSES, OPEN_STATUSES
from ..extensions import db
from ..models import (
    Application, Disbursement, ScholarshipProgram, StudentDocument,
)
from ..utils import validation as v
from ..utils.clock import utc_now
from ..utils.errors import ApiError
from ..utils.queries import get_or_404
from . import audit, documents, eligibility


def progress(application):
    return documents.document_progress(application.student_id, application.program)


def next_step(application, prog):
    """Plain-language 'what happens next' plus the page that helps."""
    if application.status == "Approved":
        paid = Disbursement.query.filter_by(
            application_id=application.id, status="Released"
        ).first()
        text = ("Approved. Your allowance has been released."
                if paid else "Approved. Waiting for your allowance to be released.")
        return {"text": text, "page": "billing", "gap": False}

    if application.status == "Rejected":
        return {"text": "Not approved. Read the remarks for the reason.",
                "page": "applications", "gap": False}

    if prog["rejected"] or prog["missing"]:
        parts = []
        if prog["missing"]:
            parts.append("Upload " + ", ".join(prog["missing"]))
        if prog["rejected"]:
            parts.append("Re-upload " + ", ".join(prog["rejected"]))
        return {"text": ". ".join(parts), "page": "documents", "gap": True}

    if prog["pending"]:
        return {"text": "Waiting for the administrator to verify your documents.",
                "page": "documents", "gap": False}

    return {"text": "All documents verified. Waiting for the administrator's decision.",
            "page": "applications", "gap": False}


def serialize(application):
    data = application.to_dict()
    prog = progress(application)
    data["documents"] = prog
    data["next_step"] = next_step(application, prog)
    return data


def list_for(user, status=None):
    query = Application.query.order_by(Application.id.desc())

    if not user.is_admin:
        query = query.filter_by(student_id=user.student.id)
    if status:
        query = query.filter_by(status=status)

    return [serialize(a) for a in query]


def detail(application):
    """Everything the administrator needs in the review window."""
    data = serialize(application)
    record = eligibility.latest_record(application.student_id)

    data["gpa"] = {
        "latest": float(record.gpa) if record else None,
        "required": float(application.program.min_gpa),
        "state": eligibility.fit(application.student, application.program)["state"],
    }

    data["requirements"] = []
    for doc_type in application.program.requirements:
        document = StudentDocument.query.filter_by(
            student_id=application.student_id, document_type_id=doc_type.id
        ).first()
        data["requirements"].append({
            "document_type": doc_type.to_dict(),
            "document": document.to_dict() if document else None,
        })

    return data


def submit(student, program_id):
    if student.status != "Active":
        raise ApiError("Only active students can apply.", 403)

    program = get_or_404(ScholarshipProgram, program_id, "Program")

    if program.status != "Active":
        raise ApiError("This program is not open for applications.")

    existing = Application.query.filter(
        Application.student_id == student.id,
        Application.program_id == program.id,
        Application.status != "Rejected",
    ).first()
    if existing:
        raise ApiError(f"You already applied for this program (APP-{existing.id}).", 409)

    record = eligibility.latest_record(student.id)
    if record and not eligibility.meets(record.gpa, program):
        raise ApiError(
            f"Your latest GPA ({record.gpa}) does not meet the {program.min_gpa} "
            f"requirement for {program.name}."
        )

    application = Application(student_id=student.id, program_id=program.id)
    db.session.add(application)
    db.session.flush()

    audit.log("Application submitted", f"{student.full_name} applied for {program.name}",
              "application", application.id, user=student.user)
    db.session.commit()
    return application


def review(application, data, admin):
    """Approve / reject / update an application and verify its documents."""
    status = v.choice(data, "status", "Status", APPLICATION_STATUSES)
    remarks = v.text(data, "admin_remarks", "Remarks", 500, required=False)
    program = application.program

    required = {t.id for t in program.requirements}
    student_docs = {
        d.id: d for d in StudentDocument.query.filter_by(student_id=application.student_id)
        if d.document_type_id in required
    }

    # 1. Read the proposed document decisions (nothing is saved yet).
    proposed = {}
    for item in data.get("documents") or []:
        document = student_docs.get(v.integer(item, "document_id", "Document"))
        if document is None:
            raise ApiError("That document is not part of this application.")

        new_status = v.choice(item, "verification_status", "Verification status",
                              ("Pending", "Verified", "Rejected"))
        note = v.text(item, "remarks", "Document note", 255, required=False)

        if new_status == "Rejected" and not note:
            raise ApiError(f"Add a note explaining why the {document.document_type.name} was rejected.")

        proposed[document.id] = (new_status, note)

    def status_of(document):
        return proposed.get(document.id, (document.verification_status,))[0]

    # 2. Check the rules against the proposed result.
    if status == "Approved":
        unverified = [
            t.name for t in program.requirements
            if not any(d.document_type_id == t.id and status_of(d) == "Verified"
                       for d in student_docs.values())
        ]
        if unverified:
            raise ApiError("Cannot approve yet. Still needs a verified document: "
                           + ", ".join(unverified) + ".")

    if status == "Rejected" and not remarks:
        raise ApiError("Write a remark so the student knows why it was rejected.")

    if status != "Approved" and Disbursement.query.filter_by(
            application_id=application.id, status="Released").first():
        raise ApiError("This application already has a released payment, so it must stay Approved.")

    # 3. Save.
    for document_id, (new_status, note) in proposed.items():
        document = student_docs[document_id]
        if (document.verification_status, document.remarks or None) != (new_status, note):
            documents.apply_verification(document, new_status, note, admin)

    before = application.status
    application.status = status
    application.admin_remarks = remarks
    application.reviewed_by = admin.id
    application.reviewed_at = utc_now()

    detail_text = f"{application.student.full_name} - {program.name}"
    if before != status:
        detail_text += f". Status: {before} -> {status}"

    audit.log("Application reviewed", detail_text, "application", application.id, user=admin)
    db.session.commit()
    return application
