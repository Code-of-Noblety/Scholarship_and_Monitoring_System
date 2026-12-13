from conftest import PNG, upload


def profile(**changes):
    data = {"full_name": "Juan Dela Cruz", "course_id": 2, "year_level": 1,
            "email": "student@example.com", "contact_number": "09123456789"}
    data.update(changes)
    return data


def test_student_edits_everything_before_applying(student):
    response = student.patch("/api/students/me", json=profile(full_name="Juan D. Cruz", course_id=1))
    assert response.status_code == 200 and response.get_json()["full_name"] == "Juan D. Cruz"
    assert response.get_json()["course"]["id"] == 1 and response.get_json()["locked"] is False


def test_official_fields_lock_after_applying_but_contact_stays_editable(student):
    student.post("/api/applications", json={"program_id": 1})
    assert student.patch("/api/students/me", json=profile(year_level=2)).status_code == 403
    assert student.patch("/api/students/me", json=profile(email="new@example.com")).status_code == 200
    assert student.get("/api/students/me").get_json()["locked"] is True


def test_change_request_flow(student, admin):
    student.post("/api/applications", json={"program_id": 1})
    body = {"field_name": "course_id", "new_value": 1, "reason": "I shifted courses"}

    created = student.post("/api/change-requests", json=body)
    assert created.status_code == 201
    assert created.get_json()["new_value"] == "BS in Computer Science"
    assert student.post("/api/change-requests", json=body).status_code == 409

    assert admin.patch("/api/change-requests/1", json={"decision": "Reject"}).status_code == 400
    assert admin.patch("/api/change-requests/1", json={"decision": "Approve"}).status_code == 200
    assert student.get("/api/students/me").get_json()["course"]["name"] == "BS in Computer Science"
    assert admin.patch("/api/change-requests/1", json={"decision": "Approve"}).status_code == 409


def test_unlocked_student_cannot_file_a_change_request(student):
    response = student.post("/api/change-requests", json={
        "field_name": "year_level", "new_value": 2, "reason": "typo"})
    assert response.status_code == 400


def test_admin_student_number_is_locked_with_applications(student, admin):
    body = {"full_name": "Juan Dela Cruz", "student_number": "2026-0100", "course_id": 2,
            "year_level": 1, "status": "Active"}
    assert admin.patch("/api/students/1", json=body).status_code == 200   # no applications yet

    student.post("/api/applications", json={"program_id": 1})
    body["student_number"] = "2026-0200"
    assert admin.patch("/api/students/1", json=body).status_code == 409
    assert admin.patch("/api/students/1", json={**body, "unlock_student_number": True}).status_code == 200


def test_admin_edit_with_no_change_is_rejected(admin):
    body = {"full_name": "Juan Dela Cruz", "student_number": "2026-0001", "course_id": 2,
            "year_level": 1, "status": "Active"}
    assert admin.patch("/api/students/1", json=body).status_code == 400


def test_everything_is_in_the_audit_log(student, admin):
    student.patch("/api/students/me", json=profile(contact_number="09999999999"))
    student.post("/api/applications", json={"program_id": 1})
    actions = [a["action"] for a in admin.get("/api/audit").get_json()["items"]]
    assert "Profile updated by student" in actions and "Application submitted" in actions
