from conftest import PNG, upload


def test_program_management(admin, student):
    body = {"name": "Dean's List", "description": "For top students", "min_gpa": 1.5,
            "status": "Active", "requirement_ids": [1, 2]}
    created = admin.post("/api/programs", json=body)
    assert created.status_code == 201 and len(created.get_json()["requirements"]) == 2

    assert admin.post("/api/programs", json=body).status_code == 409
    assert admin.post("/api/programs", json={**body, "name": "X", "requirement_ids": []}).status_code == 400
    assert admin.put("/api/programs/4", json={**body, "status": "Inactive"}).status_code == 200

    names = [p["name"] for p in student.get("/api/programs").get_json()["items"]]
    assert "Dean's List" not in names                       # inactive = hidden from students
    assert student.post("/api/programs", json=body).status_code == 403


def test_students_see_gpa_fit_on_programs(admin, student):
    admin.post("/api/academic-records", json={
        "student_id": 1, "school_year": "2026-2027", "semester": "1st Semester", "gpa": 2.3})
    fits = {p["name"]: p["fit"]["state"] for p in student.get("/api/programs").get_json()["items"]}
    assert fits == {"Academic Scholarship": "bad", "Financial Assistance": "ok",
                    "Student Merit Scholarship": "bad"}


def test_academic_records(admin, student):
    body = {"student_id": 1, "school_year": "2026-2027", "semester": "1st Semester", "gpa": 1.6}
    created = admin.post("/api/academic-records", json=body)
    assert created.status_code == 201 and created.get_json()["eligibility"] == "Qualified"
    assert admin.post("/api/academic-records", json=body).status_code == 409
    assert admin.post("/api/academic-records", json={**body, "school_year": "2026-2030"}).status_code == 400
    assert admin.post("/api/academic-records", json={**body, "semester": "Summer", "gpa": 9}).status_code == 400

    preview = admin.get("/api/academic-records/preview?gpa=2.6").get_json()["qualifies_for"]
    assert preview == []
    assert student.get("/api/academic-records").get_json()["summary"]["gpa"] == 1.6


def approve_first_application(student, admin):
    upload(student, file_1=PNG, file_2=PNG, file_3=PNG)
    for doc in admin.get("/api/documents").get_json()["items"]:
        admin.patch(f"/api/documents/{doc['id']}/verify", json={"verification_status": "Verified"})
    assert admin.patch("/api/applications/1/review", json={"status": "Approved"}).status_code == 200


def test_payments(admin, student):
    pay = {"application_id": 1, "payment_method_id": 1, "amount": 5000,
           "reference_number": "REF-1", "status": "Pending"}

    student.post("/api/applications", json={"program_id": 1})
    assert admin.post("/api/disbursements", json=pay).status_code == 400   # not approved yet

    approve_first_application(student, admin)

    assert admin.post("/api/disbursements", json={**pay, "status": "Released"}).status_code == 400  # no date
    created = admin.post("/api/disbursements", json={**pay, "status": "Released", "release_date": "2026-12-12"})
    assert created.status_code == 201
    assert admin.post("/api/disbursements", json=pay).status_code == 409   # same reference
    assert admin.post("/api/disbursements", json={**pay, "reference_number": "R2", "amount": 0}).status_code == 400

    mine = student.get("/api/disbursements").get_json()
    assert mine["totals"]["total_released"] == 5000 and len(mine["items"]) == 1

    # cannot walk an application away from Approved once money was released
    undo = admin.patch("/api/applications/1/review", json={"status": "Under Review"})
    assert undo.status_code == 400


def test_user_management(admin, student, app):
    assert admin.post("/api/users", json={"username": "admin2", "password": "Password1"}).status_code == 201
    assert admin.post("/api/users", json={"username": "admin2", "password": "Password1"}).status_code == 409
    assert admin.post("/api/users/1/reset-password", json={"password": "NewPassword1"}).status_code == 200
    assert admin.patch("/api/users/1", json={"is_active": False}).status_code == 400   # cannot disable self

    # a disabled account can no longer sign in (user 2 is the demo student)
    assert admin.patch("/api/users/2", json={"is_active": False}).status_code == 200
    response = app.test_client().post("/api/auth/login",
                                      json={"username": "student", "password": "Student2026!"})
    assert response.status_code == 403
