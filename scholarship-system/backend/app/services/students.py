# """Student records, profile locking and change requests."""

# from ..constants import REQUESTABLE_FIELDS, STUDENT_STATUSES, YEAR_LEVELS
# from ..extensions import db
# from ..models import Application, Course, ProfileChangeRequest, Student
# from ..utils import validation as v
# from ..utils.clock import utc_now
# from ..utils.errors import ApiError
# from ..utils.queries import get_or_404
# from . import audit

# FIELD_LABELS = {
#     "full_name": "Full name",
#     "student_number": "Student number",
#     "course_id": "Course",
#     "year_level": "Year level",
#     "email": "Email",
#     "contact_number": "Contact number",
#     "status": "Status",
# }


# def has_applications(student):
#     return db.session.query(
#         Application.query.filter_by(student_id=student.id).exists()
#     ).scalar()


# def serialize(student):
#     data = student.to_dict()
#     data["locked"] = has_applications(student)
#     return data


# def value_label(field, raw):
#     """Readable text for a stored raw value (course_id -> course name)."""
#     if field == "course_id":
#         course = db.session.get(Course, int(raw))
#         return course.name if course else raw
#     return raw


# def _snapshot(student):
#     return {
#         "full_name": student.full_name, "student_number": student.student_number,
#         "course_id": student.course.name, "year_level": student.year_level,
#         "email": student.email, "contact_number": student.contact_number,
#         "status": student.status,
#     }


# def _course_from(data, key="course_id"):
#     course = db.session.get(Course, v.integer(data, key, "Course"))
#     if course is None or not course.is_active:
#         raise ApiError("Choose a valid course.")
#     return course


# # ---------------------------------------------------------------- student side

# def update_own_profile(student, data):
#     """Contact details are always editable. The rest only before applying."""
#     before = _snapshot(student)
#     locked = has_applications(student)

#     # 1. Validate everything first (nothing is changed yet).
#     email = v.email(data)
#     contact = v.phone(data)

#     if Student.query.filter(Student.email == email, Student.id != student.id).first():
#         raise ApiError("That email is already used by another student.", 409)

#     official = None
#     if any(key in data for key in ("full_name", "course_id", "year_level")):
#         official = (
#             v.text(data, "full_name", "Full name", 100),
#             _course_from(data),
#             v.integer(data, "year_level", "Year level", 1, 4),
#         )

#         changed = official != (student.full_name, student.course, student.year_level)
#         if changed and locked:
#             raise ApiError(
#                 "Your name, course and year level are locked because you have an "
#                 "application. Send a change request instead.", 403)

#     # 2. Save.
#     student.email, student.contact_number = email, contact
#     if official:
#         student.full_name, student.course, student.year_level = official
#     db.session.flush()

#     diff = audit.changes(FIELD_LABELS, before, _snapshot(student))
#     if diff:
#         audit.log("Profile updated by student", f"{before['full_name']} - " + "; ".join(diff),
#                   "student", student.id, user=student.user)
#     db.session.commit()
#     return student


# # ---------------------------------------------------------------- admin side

# def admin_update(student, data, admin):
#     """Official fields only. Contact details belong to the student."""
#     before = _snapshot(student)

#     full_name = v.text(data, "full_name", "Full name", 100)
#     number = v.text(data, "student_number", "Student number", 20)
#     course = _course_from(data)
#     year = v.integer(data, "year_level", "Year level", 1, 4)
#     status = v.choice(data, "status", "Status", STUDENT_STATUSES)

#     if number != student.student_number:
#         if has_applications(student) and not data.get("unlock_student_number"):
#             raise ApiError("The student number is locked because this student has "
#                            "applications. Unlock it to correct a genuine mistake.", 409)
#         if Student.query.filter(Student.student_number == number, Student.id != student.id).first():
#             raise ApiError("That student number is already used by another student.", 409)

#     student.full_name, student.student_number = full_name, number
#     student.course, student.year_level, student.status = course, year, status
#     db.session.flush()

#     diff = audit.changes(FIELD_LABELS, before, _snapshot(student))
#     if not diff:
#         db.session.rollback()
#         raise ApiError("You did not change anything.")

#     audit.log("Student record edited", f"{before['full_name']} - " + "; ".join(diff),
#               "student", student.id, user=admin)
#     db.session.commit()
#     return student


# # ---------------------------------------------------------------- change requests

# def create_change_request(student, data):
#     if not has_applications(student):
#         raise ApiError("You can edit this directly on your profile.")

#     field = v.choice(data, "field_name", "Detail", REQUESTABLE_FIELDS)

#     if field == "full_name":
#         new_value = v.text(data, "new_value", "New name", 100)
#     elif field == "course_id":
#         new_value = str(_course_from(data, "new_value").id)
#     else:
#         new_value = str(v.integer(data, "new_value", "Year level", min(YEAR_LEVELS), max(YEAR_LEVELS)))

#     old_value = str(getattr(student, field))
#     reason = v.text(data, "reason", "Reason", 500)

#     if old_value == new_value:
#         raise ApiError("That is already your current value.")

#     if ProfileChangeRequest.query.filter_by(
#             student_id=student.id, field_name=field, status="Pending").first():
#         raise ApiError("You already have a pending request for this detail.", 409)

#     request = ProfileChangeRequest(
#         student_id=student.id, field_name=field,
#         old_value=old_value, new_value=new_value, reason=reason)
#     db.session.add(request)
#     db.session.flush()

#     audit.log("Change requested",
#               f"{student.full_name} - {FIELD_LABELS[field]}: "
#               f"{value_label(field, old_value)} -> {value_label(field, new_value)}",
#               "change_request", request.id, user=student.user)
#     db.session.commit()
#     return request


# def decide_change_request(request, data, admin):
#     if request.status != "Pending":
#         raise ApiError("This request was already decided.", 409)

#     decision = v.choice(data, "decision", "Decision", ("Approve", "Reject"))
#     note = v.text(data, "admin_note", "Note", 500, required=False)
#     approve = decision == "Approve"

#     if not approve and not note:
#         raise ApiError("Write a note so the student knows why it was rejected.")

#     if approve:
#         student = request.student
#         if request.field_name == "course_id":
#             student.course = db.session.get(Course, int(request.new_value))
#         elif request.field_name == "year_level":
#             student.year_level = int(request.new_value)
#         else:
#             student.full_name = request.new_value

#     request.status = "Approved" if approve else "Rejected"
#     request.admin_note = note
#     request.reviewed_by = admin.id
#     request.reviewed_at = utc_now()

#     audit.log(f"Change request {request.status.lower()}",
#               f"{request.student.full_name} - {FIELD_LABELS[request.field_name]}: "
#               f"{value_label(request.field_name, request.old_value)} -> "
#               f"{value_label(request.field_name, request.new_value)}",
#               "change_request", request.id, user=admin)
#     db.session.commit()
#     return request


"""Student records, profile locking and change requests."""

from ..constants import NAME_FIELDS, REQUESTABLE_FIELDS, STUDENT_STATUSES, YEAR_LEVELS
from ..extensions import db
from ..models import Application, Course, ProfileChangeRequest, Student
from ..utils import validation as v
from ..utils.clock import utc_now
from ..utils.errors import ApiError
from ..utils.queries import get_or_404
from . import audit

FIELD_LABELS = {
    "full_name": "Name",
    "first_name": "First name",
    "middle_name": "Middle name",
    "last_name": "Last name",
    "student_number": "Student number",
    "course_id": "Course",
    "year_level": "Year level",
    "email": "Email",
    "contact_number": "Contact number",
    "status": "Status",
}


def has_applications(student):
    return db.session.query(
        Application.query.filter_by(student_id=student.id).exists()
    ).scalar()


def serialize(student):
    data = student.to_dict()
    data["locked"] = has_applications(student)
    return data


def value_label(field, raw):
    """Readable text for a stored raw value (course_id -> course name)."""
    if field == "course_id":
        course = db.session.get(Course, int(raw))
        return course.name if course else raw
    return raw


def _snapshot(student):
    return {
        "full_name": student.full_name, "student_number": student.student_number,
        "course_id": student.course.name, "year_level": student.year_level,
        "email": student.email, "contact_number": student.contact_number,
        "status": student.status,
    }


def _course_from(data, key="course_id"):
    course = db.session.get(Course, v.integer(data, key, "Course"))
    if course is None or not course.is_active:
        raise ApiError("Choose a valid course.")
    return course


# ---------------------------------------------------------------- student side

def update_own_profile(student, data):
    """Contact details are always editable. The rest only before applying."""
    before = _snapshot(student)
    locked = has_applications(student)

    # 1. Validate everything first (nothing is changed yet).
    email = v.email(data)
    contact = v.phone(data)

    if Student.query.filter(Student.email == email, Student.id != student.id).first():
        raise ApiError("That email is already used by another student.", 409)

    official = None
    if any(key in data for key in (*NAME_FIELDS, "course_id", "year_level")):
        official = (
            *v.person_name(data),
            _course_from(data),
            v.integer(data, "year_level", "Year level", 1, 4),
        )

        current = (student.first_name, student.middle_name, student.last_name,
                   student.course, student.year_level)
        changed = official != current
        if changed and locked:
            raise ApiError(
                "Your name, course and year level are locked because you have an "
                "application. Send a change request instead.", 403)

    # 2. Save.
    student.email, student.contact_number = email, contact
    if official:
        (student.first_name, student.middle_name, student.last_name,
         student.course, student.year_level) = official
    db.session.flush()

    diff = audit.changes(FIELD_LABELS, before, _snapshot(student))
    if diff:
        audit.log("Profile updated by student", f"{before['full_name']} - " + "; ".join(diff),
                  "student", student.id, user=student.user)
    db.session.commit()
    return student


# ---------------------------------------------------------------- admin side

def admin_update(student, data, admin):
    """Official fields only. Contact details belong to the student."""
    before = _snapshot(student)

    first, middle, last = v.person_name(data)
    number = v.text(data, "student_number", "Student number", 20)
    course = _course_from(data)
    year = v.integer(data, "year_level", "Year level", 1, 4)
    status = v.choice(data, "status", "Status", STUDENT_STATUSES)

    if number != student.student_number:
        if has_applications(student) and not data.get("unlock_student_number"):
            raise ApiError("The student number is locked because this student has "
                           "applications. Unlock it to correct a genuine mistake.", 409)
        if Student.query.filter(Student.student_number == number, Student.id != student.id).first():
            raise ApiError("That student number is already used by another student.", 409)

    student.first_name, student.middle_name, student.last_name = first, middle, last
    student.student_number = number
    student.course, student.year_level, student.status = course, year, status
    db.session.flush()

    diff = audit.changes(FIELD_LABELS, before, _snapshot(student))
    if not diff:
        db.session.rollback()
        raise ApiError("You did not change anything.")

    audit.log("Student record edited", f"{before['full_name']} - " + "; ".join(diff),
              "student", student.id, user=admin)
    db.session.commit()
    return student


# ---------------------------------------------------------------- change requests

def create_change_request(student, data):
    if not has_applications(student):
        raise ApiError("You can edit this directly on your profile.")

    field = v.choice(data, "field_name", "Detail", REQUESTABLE_FIELDS)

    if field in NAME_FIELDS:
        label = FIELD_LABELS[field]
        new_value = v.text(data, "new_value", label, 50, required=field != "middle_name") or ""
    elif field == "course_id":
        new_value = str(_course_from(data, "new_value").id)
    else:
        new_value = str(v.integer(data, "new_value", "Year level", min(YEAR_LEVELS), max(YEAR_LEVELS)))

    old_value = "" if getattr(student, field) is None else str(getattr(student, field))
    reason = v.text(data, "reason", "Reason", 500)

    if old_value == new_value:
        raise ApiError("That is already your current value.")

    if ProfileChangeRequest.query.filter_by(
            student_id=student.id, field_name=field, status="Pending").first():
        raise ApiError("You already have a pending request for this detail.", 409)

    request = ProfileChangeRequest(
        student_id=student.id, field_name=field,
        old_value=old_value, new_value=new_value, reason=reason)
    db.session.add(request)
    db.session.flush()

    audit.log("Change requested",
              f"{student.full_name} - {FIELD_LABELS[field]}: "
              f"{value_label(field, old_value)} -> {value_label(field, new_value)}",
              "change_request", request.id, user=student.user)
    db.session.commit()
    return request


def decide_change_request(request, data, admin):
    if request.status != "Pending":
        raise ApiError("This request was already decided.", 409)

    decision = v.choice(data, "decision", "Decision", ("Approve", "Reject"))
    note = v.text(data, "admin_note", "Note", 500, required=False)
    approve = decision == "Approve"

    if not approve and not note:
        raise ApiError("Write a note so the student knows why it was rejected.")

    if approve:
        student = request.student
        if request.field_name == "course_id":
            student.course = db.session.get(Course, int(request.new_value))
        elif request.field_name == "year_level":
            student.year_level = int(request.new_value)
        else:
            # first / middle / last name; a blank middle name means "none"
            setattr(student, request.field_name, request.new_value or None)

    request.status = "Approved" if approve else "Rejected"
    request.admin_note = note
    request.reviewed_by = admin.id
    request.reviewed_at = utc_now()

    audit.log(f"Change request {request.status.lower()}",
              f"{request.student.full_name} - {FIELD_LABELS[request.field_name]}: "
              f"{value_label(request.field_name, request.old_value)} -> "
              f"{value_label(request.field_name, request.new_value)}",
              "change_request", request.id, user=admin)
    db.session.commit()
    return request