"""Importing this package registers every table with SQLAlchemy."""

from .academic import AcademicRecord, AcademicTerm
from .application import Application
from .audit import AuditLog
from .document import DocumentType, StudentDocument
from .payment import Disbursement, PaymentMethod
from .program import ScholarshipProgram, program_requirements
from .student import Course, ProfileChangeRequest, Student
from .user import Role, User

__all__ = [
    "AcademicRecord", "AcademicTerm", "Application", "AuditLog",
    "Course", "Disbursement", "DocumentType", "PaymentMethod",
    "ProfileChangeRequest", "Role", "ScholarshipProgram", "Student",
    "StudentDocument", "User", "program_requirements",
]
