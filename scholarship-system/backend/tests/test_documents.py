import io

from conftest import PDF, PNG, upload


def test_upload_several_at_once_and_view(student):
    response = upload(student, file_1=PNG, file_2=PDF, file_3=PNG)
    assert response.status_code == 201 and response.get_json()["uploaded"] == 3

    rows = student.get("/api/documents/mine").get_json()["items"]
    assert [r["document"] is not None for r in rows] == [True, True, True, False]

    document_id = rows[0]["document"]["id"]
    download = student.get(f"/api/documents/{document_id}/file")
    assert download.status_code == 200 and download.data.startswith(b"\x89PNG")


def test_upload_is_all_or_nothing(student):
    response = upload(student, file_1=PNG, file_2=b"not a real image")
    assert response.status_code == 400 and "COG" in response.get_json()["error"]
    assert all(r["document"] is None for r in student.get("/api/documents/mine").get_json()["items"])


def test_file_type_is_checked_by_content_not_name(student):
    data = {"file_1": (io.BytesIO(b"<script>alert(1)</script>"), "evil.png")}
    response = student.post("/api/documents", data=data, content_type="multipart/form-data")
    assert response.status_code == 400


def test_too_large_and_empty_files(student, app):
    big = PNG + b"0" * (app.config["MAX_UPLOAD_BYTES"] + 1)
    assert upload(student, file_1=big).status_code == 400
    assert upload(student).status_code == 400


def test_replacing_resets_verification_and_keeps_one_per_type(student, admin):
    upload(student, file_1=PNG)
    doc_id = student.get("/api/documents/mine").get_json()["items"][0]["document"]["id"]
    admin.patch(f"/api/documents/{doc_id}/verify", json={"verification_status": "Verified"})

    upload(student, file_1=PDF)
    docs = admin.get("/api/documents").get_json()["items"]
    assert len(docs) == 1 and docs[0]["verification_status"] == "Pending"


def test_other_students_cannot_download(app, student, admin):
    upload(student, file_1=PNG)
    doc_id = admin.get("/api/documents").get_json()["items"][0]["id"]

    other = app.test_client()
    other.post("/api/auth/register", json={
        "full_name": "Ben", "student_number": "2026-0003", "course_id": 1, "year_level": 1,
        "email": "ben@example.com", "contact_number": "09170000000",
        "username": "ben", "password": "Password1"})
    other.post("/api/auth/login", json={"username": "ben", "password": "Password1"})
    assert other.get(f"/api/documents/{doc_id}/file").status_code == 404
    assert admin.get(f"/api/documents/{doc_id}/file").status_code == 200


def test_rejecting_needs_a_note(student, admin):
    upload(student, file_1=PNG)
    doc_id = admin.get("/api/documents").get_json()["items"][0]["id"]
    assert admin.patch(f"/api/documents/{doc_id}/verify",
                       json={"verification_status": "Rejected"}).status_code == 400
    assert admin.patch(f"/api/documents/{doc_id}/verify",
                       json={"verification_status": "Rejected", "remarks": "blurry"}).status_code == 200
