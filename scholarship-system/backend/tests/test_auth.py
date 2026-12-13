from conftest import login

REGISTER = {
    "full_name": "Ana Reyes", "student_number": "2026-0002", "course_id": 1,
    "year_level": 2, "email": "ana@example.com", "contact_number": "09171234567",
    "username": "ana", "password": "Password1",
}


def test_register_then_login(client):
    assert client.post("/api/auth/register", json=REGISTER).status_code == 201
    login(client, "ana", "Password1")
    me = client.get("/api/auth/me").get_json()["user"]
    assert me["role"] == "Applicant" and me["student"]["student_number"] == "2026-0002"


def test_register_rejects_duplicates_and_bad_input(client):
    client.post("/api/auth/register", json=REGISTER)
    assert client.post("/api/auth/register", json=REGISTER).status_code == 409

    bad = {**REGISTER, "username": "ana2", "student_number": "x", "email": "ana2@example.com",
           "password": "short"}
    assert client.post("/api/auth/register", json=bad).status_code == 400


def test_login_failure_and_logout(client):
    assert client.post("/api/auth/login", json={"username": "admin", "password": "nope"}).status_code == 401
    login(client, "admin", "Admin2026!")
    client.post("/api/auth/logout")
    assert client.get("/api/auth/me").status_code == 401


def test_routes_require_login_and_role(client, student):
    assert client.get("/api/programs").status_code == 401
    assert student.get("/api/students").status_code == 403
    assert student.get("/api/audit").status_code == 403
    assert student.get("/api/users").status_code == 403


def test_inactive_student_cannot_sign_in(app, admin):
    admin.patch("/api/students/1", json={
        "full_name": "Juan Dela Cruz", "student_number": "2026-0001", "course_id": 2,
        "year_level": 1, "status": "Inactive"})
    response = app.test_client().post(
        "/api/auth/login", json={"username": "student", "password": "Student2026!"})
    assert response.status_code == 403


def test_lookups_are_public(client):
    data = client.get("/api/lookups").get_json()
    assert len(data["courses"]) == 7 and len(data["document_types"]) == 4


def test_errors_are_json(client):
    response = client.get("/api/does-not-exist")
    assert response.status_code == 404 and "error" in response.get_json()
