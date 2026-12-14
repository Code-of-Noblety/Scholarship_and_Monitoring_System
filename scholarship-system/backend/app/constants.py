"""Fixed values used across the app. They match the ENUMs in schema.sql."""

ROLE_APPLICANT = "Applicant"
ROLE_ADMIN = "Administrator"

STUDENT_STATUSES = ("Active", "Inactive", "On LOA")
PROGRAM_STATUSES = ("Active", "Inactive")
APPLICATION_STATUSES = ("Submitted", "Under Review", "Approved", "Rejected")
VERIFICATION_STATUSES = ("Pending", "Verified", "Rejected")
PAYMENT_STATUSES = ("Pending", "Released", "Cancelled")
REQUEST_STATUSES = ("Pending", "Approved", "Rejected")
SEMESTERS = ("1st Semester", "2nd Semester", "Summer")

# An application is "open" while the administrator has not decided yet.
OPEN_STATUSES = ("Submitted", "Under Review")

# Profile fields a locked student may ask an administrator to change.
NAME_FIELDS = ("first_name", "middle_name", "last_name")
REQUESTABLE_FIELDS = NAME_FIELDS + ("course_id", "year_level")

YEAR_LEVELS = (1, 2, 3, 4)
