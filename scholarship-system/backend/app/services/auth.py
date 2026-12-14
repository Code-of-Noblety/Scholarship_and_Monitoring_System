# """Registering and signing in."""

# from ..constants import ROLE_APPLICANT
# from ..extensions import db
# from ..models import Course, Role, Student, User
# from ..utils import validation as v
# from ..utils.clock import utc_now
# from ..utils.errors import ApiError
# from . import audit, students


# def register_student(data):
#     username = v.username(data)
#     password = v.password(data)
#     full_name = v.text(data, "full_name", "Full name", 100)
#     number = v.text(data, "student_number", "Student number", 20)
#     email = v.email(data)
#     contact = v.phone(data)
#     year = v.integer(data, "year_level", "Year level", 1, 4)
#     course = db.session.get(Course, v.integer(data, "course_id", "Course"))

#     if course is None or not course.is_active:
#         raise ApiError("Choose a valid course.")
#     if User.query.filter_by(username=username).first():
#         raise ApiError("That username already exists.", 409)
#     if Student.query.filter_by(student_number=number).first():
#         raise ApiError("That student number is already registered.", 409)
#     if Student.query.filter_by(email=email).first():
#         raise ApiError("That email is already registered.", 409)

#     user = User(username=username, role=Role.query.filter_by(name=ROLE_APPLICANT).one())
#     user.set_password(password)
#     student = Student(user=user, student_number=number, full_name=full_name,
#                       course_id=course.id, year_level=year, email=email,
#                       contact_number=contact)
  
#     db.session.add_all([user, student])
#     db.session.flush()

#     audit.log("Student registered", f"{full_name} ({number})", "student", student.id, user=user)
#     db.session.commit()
#     return user


# def authenticate(username, password):
#     user = User.query.filter_by(username=(username or "").strip()).first()

#     if user is None or not user.check_password(password or ""):
#         raise ApiError("Invalid username or password.", 401)
#     if not user.is_active:
#         raise ApiError("This account is disabled. Contact the administrator.", 403)
#     if user.student and user.student.status == "Inactive":
#         raise ApiError("Your student account is inactive. Contact the administrator.", 403)

#     user.last_login_at = utc_now()
#     db.session.commit()
#     return user


# def describe(user):
#     """What the browser needs to know about the signed-in user."""
#     data = user.to_dict()
#     data["student"] = students.serialize(user.student) if user.student else None
#     data["display_name"] = user.student.full_name if user.student else user.username
#     return data




from ..constants import ROLE_APPLICANT
from ..extensions import db
from ..models import Course, Role, Student, User
from ..utils import validation as v
from ..utils.clock import utc_now
from ..utils.errors import ApiError
from . import audit, students


def register_student(data):
    username = v.username(data)
    password = v.password(data)
    first, middle, last = v.person_name(data)
    number = v.text(data, "student_number", "Student number", 20)
    email = v.email(data)
    contact = v.phone(data)
    year = v.integer(data, "year_level", "Year level", 1, 4)
    course = db.session.get(Course, v.integer(data, "course_id", "Course"))

    if course is None or not course.is_active:
        raise ApiError("Choose a valid course.")
    if User.query.filter_by(username=username).first():
        raise ApiError("That username already exists.", 409)
    if Student.query.filter_by(student_number=number).first():
        raise ApiError("That student number is already registered.", 409)
    if Student.query.filter_by(email=email).first():
        raise ApiError("That email is already registered.", 409)

    user = User(username=username, role=Role.query.filter_by(name=ROLE_APPLICANT).one())
    user.set_password(password)
    student = Student(user=user, student_number=number,
                      first_name=first, middle_name=middle, last_name=last,
                      course_id=course.id, year_level=year, email=email,
                      contact_number=contact)
    db.session.add_all([user, student])
    db.session.flush()

    audit.log("Student registered", f"{student.full_name} ({number})", "student", student.id, user=user)
    db.session.commit()
    return user


def authenticate(username, password):
    user = User.query.filter_by(username=(username or "").strip()).first()

    if user is None or not user.check_password(password or ""):
        raise ApiError("Invalid username or password.", 401)
    if not user.is_active:
        raise ApiError("This account is disabled. Contact the administrator.", 403)
    if user.student and user.student.status == "Inactive":
        raise ApiError("Your student account is inactive. Contact the administrator.", 403)

    user.last_login_at = utc_now()
    db.session.commit()
    return user


def describe(user):
    """What the browser needs to know about the signed-in user."""
    data = user.to_dict()
    data["student"] = students.serialize(user.student) if user.student else None
    data["display_name"] = user.student.full_name if user.student else user.username
    return data