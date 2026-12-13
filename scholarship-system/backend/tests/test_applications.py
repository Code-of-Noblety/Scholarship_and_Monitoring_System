from conftest import PNG, upload

ALL_THREE = dict(file_1=PNG, file_2=PNG, file_3=PNG)


def apply(student, program_id=1):
    return student.post("/api/applications", json={"program_id": program_id})


def verify_all(admin, ids=None):
    for doc in admin.get("/api/documents").get_json()["items"]:
        admin.patch(f"/api/documents/{doc['id']}/verify", json={"verification_status": "Verified"})


def test_apply_and_duplicate_blocked(student):
    created = apply(student)
    assert created.status_code == 201
    assert created.get_json()["next_step"]["text"].startswith("Upload Application Letter")
    assert apply(student).status_code == 409


def test_gpa_requirement_blocks_application(student, admin):
    admin.post("/api/academic-records", json={
        "student_id": 1, "school_year": "2026-2027", "semester": "1st Semester", "gpa": 2.3})
    assert apply(student, 1).status_code == 400          # needs 1.75 or better
    assert apply(student, 2).status_code == 201          # needs 2.50 or better


def test_documents_are_reused_across_applications(student, admin):
    upload(student, **ALL_THREE)
    apply(student, 1)
    apply(student, 3)
    verify_all(admin)

    for application_id in (1, 2):
        review = admin.patch(f"/api/applications/{application_id}/review",
                             json={"status": "Approved"})
        assert review.status_code == 200 and review.get_json()["status"] == "Approved"


def test_cannot_approve_without_verified_documents(student, admin):
    apply(student)
    response = admin.patch("/api/applications/1/review", json={"status": "Approved"})
    assert response.status_code == 400 and "verified document" in response.get_json()["error"]


def test_review_can_verify_documents_in_one_step(student, admin):
    upload(student, **ALL_THREE)
    apply(student)
    detail = admin.get("/api/applications/1").get_json()
    docs = [{"document_id": r["document"]["id"], "verification_status": "Verified"}
            for r in detail["requirements"]]
    response = admin.patch("/api/applications/1/review", json={"status": "Approved", "documents": docs})
    assert response.status_code == 200
    assert response.get_json()["documents"]["verified"] == [
        "Application Letter", "COG", "COR"]


def test_rejecting_needs_remarks_and_document_rejection_needs_note(student, admin):
    upload(student, **ALL_THREE)
    apply(student)
    assert admin.patch("/api/applications/1/review", json={"status": "Rejected"}).status_code == 400
    doc_id = admin.get("/api/applications/1").get_json()["requirements"][0]["document"]["id"]
    bad = admin.patch("/api/applications/1/review", json={
        "status": "Under Review",
        "documents": [{"document_id": doc_id, "verification_status": "Rejected"}]})
    assert bad.status_code == 400
    # nothing was saved by the failed request
    assert admin.get("/api/documents").get_json()["items"][0]["verification_status"] == "Pending"


def test_rejected_application_can_be_resubmitted(student, admin):
    apply(student)
    admin.patch("/api/applications/1/review", json={"status": "Rejected", "admin_remarks": "No"})
    assert apply(student).status_code == 201


def test_students_only_see_their_own_applications(app, student, admin):
    apply(student)
    other = app.test_client()
    other.post("/api/auth/register", json={
        "full_name": "Ben", "student_number": "2026-0003", "course_id": 1, "year_level": 1,
        "email": "ben@example.com", "contact_number": "09170000000",
        "username": "ben", "password": "Password1"})
    other.post("/api/auth/login", json={"username": "ben", "password": "Password1"})
    assert other.get("/api/applications").get_json()["items"] == []
    assert len(admin.get("/api/applications").get_json()["items"]) == 1
    assert other.get("/api/applications/1").status_code == 403


def test_dashboard_guides_both_roles(student, admin):
    assert "not applied" in student.get("/api/dashboard").get_json()["attention"][0]["text"]
    apply(student)
    text = student.get("/api/dashboard").get_json()["attention"][0]["text"]
    assert text.startswith("Upload or fix: Application Letter, COG, COR")
    upload(student, **ALL_THREE)
    assert "3 document(s) waiting" in admin.get("/api/dashboard").get_json()["attention"][0]["text"]
