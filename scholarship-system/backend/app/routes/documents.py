from flask import Blueprint, g, jsonify, request, send_file

from ..models import StudentDocument
from ..services import documents
from ..utils.auth import admin_required, login_required, student_required
from ..utils.errors import ApiError
from ..utils.queries import get_or_404
from ..utils.validation import choice, json_body, text
from ..constants import VERIFICATION_STATUSES

bp = Blueprint("documents", __name__, url_prefix="/api/documents")


@bp.get("")
@admin_required
def list_documents():
    items = StudentDocument.query.order_by(StudentDocument.id.desc()).all()
    rows = []
    for item in items:
        row = item.to_dict()
        row["student"] = {"id": item.student.id, "full_name": item.student.full_name}
        row["needed_by"] = documents.needed_by(item.student_id, item.document_type_id)
        rows.append(row)
    return jsonify({"items": rows})


@bp.get("/mine")
@student_required
def my_documents():
    return jsonify({"items": documents.overview_for_student(g.student)})


@bp.post("")
@student_required
def upload():
    files = {}
    for key, storage in request.files.items():
        if not key.startswith("file_") or not key[5:].isdigit():
            raise ApiError("Unknown upload field.")
        files[int(key[5:])] = storage

    count = documents.save_uploads(g.student, files)
    return jsonify({"uploaded": count}), 201


@bp.get("/<int:document_id>/file")
@login_required
def download(document_id):
    document = get_or_404(StudentDocument, document_id, "Document")

    if not g.user.is_admin and document.student_id != g.student.id:
        raise ApiError("Document not found.", 404)

    path = documents.file_path(document)
    if not path.exists():
        raise ApiError("The file is missing on the server.", 404)

    return send_file(path, mimetype=document.mime_type,
                     download_name=document.original_filename)


@bp.patch("/<int:document_id>/verify")
@admin_required
def verify(document_id):
    document = get_or_404(StudentDocument, document_id, "Document")
    data = json_body()
    documents.verify(
        document,
        choice(data, "verification_status", "Verification status", VERIFICATION_STATUSES),
        text(data, "remarks", "Note", 255, required=False),
        g.user,
    )
    return jsonify(document.to_dict())
