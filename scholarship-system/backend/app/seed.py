"""Starter data. Safe to run more than once (it only adds what is missing)."""

from .constants import ROLE_ADMIN, ROLE_APPLICANT
from .extensions import db
from .models import (
    Course, DocumentType, PaymentMethod, Role, ScholarshipProgram, Student, User,
)

ROLES = (ROLE_APPLICANT, ROLE_ADMIN)
PAYMENT_METHODS = ("Cash", "Bank Transfer", "Check", "E-Wallet")
DOCUMENT_TYPES = ("Application Letter", "COG", "COR", "Barangay Indigency")
COURSES = (
    "BS in Computer Science", "BS in Information Technology",
    "BS in Criminology", "BS in Psychology", "BS in Hospitality Management",
    "BS in Business Administration", "Bachelor of Secondary Education",
)

PROGRAMS = (
    ("Academic Scholarship",
     "Financial assistance for students with excellent academic performance.",
     "1.75", ("Application Letter", "COG", "COR")),
    ("Financial Assistance",
     "Educational support for students who need financial assistance.",
     "2.50", ("Application Letter", "COG", "COR", "Barangay Indigency")),
    ("Student Merit Scholarship",
     "Recognition and support for deserving students.",
     "2.00", ("Application Letter", "COG", "COR")),
)


def _get_or_create(model, **lookup):
    item = model.query.filter_by(**lookup).first()
    if item is None:
        item = model(**lookup)
        db.session.add(item)
        db.session.flush()
    return item


def seed_reference_data():
    """Lookup rows the app cannot run without (same as schema.sql)."""
    for name in ROLES:
        _get_or_create(Role, name=name)
    for name in PAYMENT_METHODS:
        _get_or_create(PaymentMethod, name=name)
    for name in DOCUMENT_TYPES:
        _get_or_create(DocumentType, name=name)
    for name in COURSES:
        _get_or_create(Course, name=name)
    db.session.commit()


def seed_demo_data():
    """Demo programs and two demo accounts."""
    seed_reference_data()

    for name, description, min_gpa, required in PROGRAMS:
        if ScholarshipProgram.query.filter_by(name=name).first() is None:
            db.session.add(ScholarshipProgram(
                name=name, description=description, min_gpa=min_gpa,
                requirements=DocumentType.query.filter(DocumentType.name.in_(required)).all(),
            ))

    if User.query.filter_by(username="admin").first() is None:
        admin = User(username="admin", role=Role.query.filter_by(name=ROLE_ADMIN).one())
        admin.set_password("Admin2026!")
        db.session.add(admin)

    if User.query.filter_by(username="student").first() is None:
        user = User(username="student", role=Role.query.filter_by(name=ROLE_APPLICANT).one())
        user.set_password("Student2026!")
        db.session.add(user)
        db.session.add(Student(
            user=user, student_number="202612348", first_name="Super-Saiyan", last_name="Gantala",
            course=Course.query.filter_by(name="BS in Information Technology").one(),
            year_level=1, email="student@example.com", contact_number="09123456789",
        ))

    db.session.commit()
