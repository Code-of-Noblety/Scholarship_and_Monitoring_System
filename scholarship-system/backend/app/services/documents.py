"""Student documents: upload once, reuse for every application."""

import uuid
from pathlib import Path

from flask import current_app

from ..constants import OPEN_STATUSES
from ..extensions import db
from ..models import Application, DocumentType, StudentDocument
from ..utils.clock import utc_now
from ..utils.errors import ApiError
from . import audit

# File type is decided by the file's first bytes, never by its name.
ALLOWED_FILES = {
    "application/pdf": (b"%PDF", ".pdf"),
    "image/png": (b"\x89PNG\r\n\x1a\n", ".png"),
    "image/jpeg": (b"\xff\xd8\xff", ".jpg"),
}


def upload_folder():
    folder = Path(current_app.config["UPLOAD_FOLDER"])
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def file_path(document):
    return upload_folder() / document.stored_filename


def _detect(data):
    for mime, (magic, extension) in ALLOWED_FILES.items():
        if data.startswith(magic):
            return mime, extension
    return None, None


def save_uploads(student, files):
    """files = {document_type_id: FileStorage}. Saves all or nothing."""
    limit = current_app.config["MAX_UPLOAD_BYTES"]
    types = {t.id: t for t in DocumentType.query}
    prepared = []

    for type_id, storage in files.items():
        doc_type = types.get(type_id)
        if doc_type is None or not storage or not storage.filename:
            continue

        data = storage.read(limit + 1)

        if not data:
            raise ApiError(f"{doc_type.name}: the file is empty.")
        if len(data) > limit:
            raise ApiError(f"{doc_type.name}: the file is too large (maximum {limit // 1024} KB).")

        mime, extension = _detect(data)
        if mime is None:
            raise ApiError(f"{doc_type.name}: only PDF, JPG and PNG files are allowed.")

        prepared.append((doc_type, storage.filename, data, mime, extension))

    if not prepared:
        raise ApiError("Choose at least one file to upload.")

    written, replaced = [], []

    try:
        for doc_type, original, data, mime, extension in prepared:
            stored = uuid.uuid4().hex + extension
            (upload_folder() / stored).write_bytes(data)
            written.append(stored)

            document = StudentDocument.query.filter_by(
                student_id=student.id, document_type_id=doc_type.id
            ).first()

            if document:
                replaced.append(file_path(document))
                if document.verification_status != "Pending":
                    audit.log(
                        "Document replaced",
                        f"{student.full_name} - {doc_type.name} "
                        f"(was {document.verification_status})",
                        "student_document", document.id,
                    )
            else:
                document = StudentDocument(student_id=student.id, document_type_id=doc_type.id)
                db.session.add(document)

            document.original_filename = Path(original).name[:255]
            document.stored_filename = stored
            document.mime_type = mime
            document.file_size = len(data)
            document.uploaded_at = utc_now()
            document.verification_status = "Pending"
            document.remarks = None
            document.verified_by = None
            document.verified_at = None

        db.session.commit()
    except Exception:
        db.session.rollback()
        for name in written:
            (upload_folder() / name).unlink(missing_ok=True)
        raise

    for old in replaced:
        old.unlink(missing_ok=True)

    return len(prepared)


def document_progress(student_id, program):
    """Sorts a program's required documents by the student's current state."""
    result = {"verified": [], "pending": [], "rejected": [], "missing": []}

    for doc_type in program.requirements:
        document = StudentDocument.query.filter_by(
            student_id=student_id, document_type_id=doc_type.id
        ).first()

        if document is None:
            result["missing"].append(doc_type.name)
        else:
            result[document.verification_status.lower()].append(doc_type.name)

    return result


def needed_by(student_id, document_type_id):
    """Open applications of this student that require this document type."""
    applications = Application.query.filter(
        Application.student_id == student_id,
        Application.status.in_(OPEN_STATUSES),
    ).order_by(Application.id)

    return [
        a.id for a in applications
        if any(t.id == document_type_id for t in a.program.requirements)
    ]


def overview_for_student(student):
    """One row per document type, with the student's file (if any)."""
    rows = []

    for doc_type in DocumentType.query.order_by(DocumentType.id):
        document = StudentDocument.query.filter_by(
            student_id=student.id, document_type_id=doc_type.id
        ).first()

        rows.append({
            "document_type": doc_type.to_dict(),
            "document": document.to_dict() if document else None,
            "needed_by": needed_by(student.id, doc_type.id),
        })

    return rows


def apply_verification(document, status, remarks, admin):
    """Changes one document's status (caller commits)."""
    if status == "Rejected" and not remarks:
        raise ApiError(f"Add a note explaining why the {document.document_type.name} was rejected.")

    before = document.verification_status

    document.verification_status = status
    document.remarks = remarks
    document.verified_by = admin.id if status != "Pending" else None
    document.verified_at = utc_now() if status != "Pending" else None

    if before != status:
        audit.log(
            "Document verified",
            f"{document.student.full_name} - {document.document_type.name}: {before} -> {status}",
            "student_document", document.id, user=admin,
        )


def verify(document, status, remarks, admin):
    apply_verification(document, status, remarks, admin)
    db.session.commit()
