-- =====================================================================
--  Scholarship and Monitoring System  -  MySQL 8.0+ schema
--
--  How to use:   mysql -u root -p < database/schema.sql
--  Design notes: see database/README.md (ERD + normalization notes)
--
--  Rules followed
--    * Every table has a single-column surrogate primary key.
--    * Admin-managed lists (roles, courses, document types, payment
--      methods) are lookup tables, so values are never typed twice.
--    * Fixed workflow states (Pending / Approved ...) use ENUM.
--    * Derived data is NOT stored (e.g. GPA eligibility is calculated).
--    * Uploaded files live on disk; the database stores only metadata.
-- =====================================================================

CREATE DATABASE IF NOT EXISTS scholarship_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE scholarship_db;


-- ---------------------------------------------------------------------
--  1. ACCOUNTS
-- ---------------------------------------------------------------------

CREATE TABLE roles (
    role_id    TINYINT UNSIGNED NOT NULL AUTO_INCREMENT,
    role_name  VARCHAR(30)      NOT NULL,
    PRIMARY KEY (role_id),
    UNIQUE KEY uq_roles_name (role_name)
) ENGINE=InnoDB;

CREATE TABLE users (
    user_id        INT UNSIGNED     NOT NULL AUTO_INCREMENT,
    role_id        TINYINT UNSIGNED NOT NULL,
    username       VARCHAR(50)      NOT NULL,
    password_hash  VARCHAR(255)     NOT NULL,
    is_active      BOOLEAN          NOT NULL DEFAULT TRUE,
    created_at     DATETIME         NOT NULL DEFAULT CURRENT_TIMESTAMP,
    last_login_at  DATETIME         NULL,
    PRIMARY KEY (user_id),
    UNIQUE KEY uq_users_username (username),
    KEY idx_users_role (role_id),
    CONSTRAINT fk_users_role
        FOREIGN KEY (role_id) REFERENCES roles (role_id)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;


-- ---------------------------------------------------------------------
--  2. STUDENTS
-- ---------------------------------------------------------------------

CREATE TABLE courses (
    course_id    SMALLINT UNSIGNED NOT NULL AUTO_INCREMENT,
    course_name  VARCHAR(100)      NOT NULL,
    is_active    BOOLEAN           NOT NULL DEFAULT TRUE,
    PRIMARY KEY (course_id),
    UNIQUE KEY uq_courses_name (course_name)
) ENGINE=InnoDB;

CREATE TABLE students (
    student_id      INT UNSIGNED      NOT NULL AUTO_INCREMENT,
    user_id         INT UNSIGNED      NOT NULL,
    student_number  VARCHAR(20)       NOT NULL,
    full_name       VARCHAR(100)      NOT NULL,
    course_id       SMALLINT UNSIGNED NOT NULL,
    year_level      TINYINT UNSIGNED  NOT NULL,
    email           VARCHAR(120)      NOT NULL,
    contact_number  VARCHAR(20)       NOT NULL,
    status          ENUM('Active', 'Inactive', 'On LOA')
                    NOT NULL DEFAULT 'Active',
    created_at      DATETIME          NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (student_id),
    UNIQUE KEY uq_students_user (user_id),
    UNIQUE KEY uq_students_number (student_number),
    UNIQUE KEY uq_students_email (email),
    KEY idx_students_course (course_id),
    CONSTRAINT ck_students_year CHECK (year_level BETWEEN 1 AND 4),
    CONSTRAINT fk_students_user
        FOREIGN KEY (user_id) REFERENCES users (user_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_students_course
        FOREIGN KEY (course_id) REFERENCES courses (course_id)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;


-- ---------------------------------------------------------------------
--  3. ACADEMIC MONITORING
--     A term is stored once and shared by every student's record.
-- ---------------------------------------------------------------------

CREATE TABLE academic_terms (
    term_id      SMALLINT UNSIGNED NOT NULL AUTO_INCREMENT,
    school_year  CHAR(9)           NOT NULL,          -- e.g. 2026-2027
    semester     ENUM('1st Semester', '2nd Semester', 'Summer') NOT NULL,
    PRIMARY KEY (term_id),
    UNIQUE KEY uq_terms_year_semester (school_year, semester)
) ENGINE=InnoDB;

CREATE TABLE academic_records (
    record_id    INT UNSIGNED      NOT NULL AUTO_INCREMENT,
    student_id   INT UNSIGNED      NOT NULL,
    term_id      SMALLINT UNSIGNED NOT NULL,
    gpa          DECIMAL(3,2)      NOT NULL,   -- 1.00 (best) to 5.00
    remarks      VARCHAR(255)      NULL,
    recorded_by  INT UNSIGNED      NULL,
    recorded_at  DATETIME          NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (record_id),
    UNIQUE KEY uq_records_student_term (student_id, term_id),
    KEY idx_records_term (term_id),
    CONSTRAINT ck_records_gpa CHECK (gpa BETWEEN 1.00 AND 5.00),
    CONSTRAINT fk_records_student
        FOREIGN KEY (student_id) REFERENCES students (student_id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_records_term
        FOREIGN KEY (term_id) REFERENCES academic_terms (term_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_records_recorder
        FOREIGN KEY (recorded_by) REFERENCES users (user_id)
        ON UPDATE CASCADE ON DELETE SET NULL
) ENGINE=InnoDB;


-- ---------------------------------------------------------------------
--  4. SCHOLARSHIP PROGRAMS AND THEIR REQUIRED DOCUMENTS
-- ---------------------------------------------------------------------

CREATE TABLE document_types (
    document_type_id  TINYINT UNSIGNED NOT NULL AUTO_INCREMENT,
    type_name         VARCHAR(60)      NOT NULL,
    PRIMARY KEY (document_type_id),
    UNIQUE KEY uq_document_types_name (type_name)
) ENGINE=InnoDB;

CREATE TABLE scholarship_programs (
    program_id    SMALLINT UNSIGNED NOT NULL AUTO_INCREMENT,
    program_name  VARCHAR(100)      NOT NULL,
    description   VARCHAR(500)      NOT NULL,
    min_gpa       DECIMAL(3,2)      NOT NULL,   -- student GPA must be <= this
    status        ENUM('Active', 'Inactive') NOT NULL DEFAULT 'Active',
    created_at    DATETIME          NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (program_id),
    UNIQUE KEY uq_programs_name (program_name),
    CONSTRAINT ck_programs_gpa CHECK (min_gpa BETWEEN 1.00 AND 5.00)
) ENGINE=InnoDB;

-- Many-to-many: which document types each program requires.
CREATE TABLE program_requirements (
    program_id        SMALLINT UNSIGNED NOT NULL,
    document_type_id  TINYINT UNSIGNED  NOT NULL,
    PRIMARY KEY (program_id, document_type_id),
    KEY idx_requirements_type (document_type_id),
    CONSTRAINT fk_requirements_program
        FOREIGN KEY (program_id) REFERENCES scholarship_programs (program_id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_requirements_type
        FOREIGN KEY (document_type_id) REFERENCES document_types (document_type_id)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;


-- ---------------------------------------------------------------------
--  5. STUDENT DOCUMENTS
--     Belong to the student, NOT to one application. One current file
--     per document type; every application that needs it reuses it.
-- ---------------------------------------------------------------------

CREATE TABLE student_documents (
    document_id          INT UNSIGNED     NOT NULL AUTO_INCREMENT,
    student_id           INT UNSIGNED     NOT NULL,
    document_type_id     TINYINT UNSIGNED NOT NULL,
    original_filename    VARCHAR(255)     NOT NULL,
    stored_filename      VARCHAR(100)     NOT NULL,   -- random name on disk
    mime_type            VARCHAR(100)     NOT NULL,
    file_size            INT UNSIGNED     NOT NULL,   -- bytes
    uploaded_at          DATETIME         NOT NULL DEFAULT CURRENT_TIMESTAMP,
    verification_status  ENUM('Pending', 'Verified', 'Rejected')
                         NOT NULL DEFAULT 'Pending',
    remarks              VARCHAR(255)     NULL,
    verified_by          INT UNSIGNED     NULL,
    verified_at          DATETIME         NULL,
    PRIMARY KEY (document_id),
    UNIQUE KEY uq_documents_student_type (student_id, document_type_id),
    UNIQUE KEY uq_documents_stored (stored_filename),
    KEY idx_documents_type (document_type_id),
    KEY idx_documents_status (verification_status),
    CONSTRAINT fk_documents_student
        FOREIGN KEY (student_id) REFERENCES students (student_id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_documents_type
        FOREIGN KEY (document_type_id) REFERENCES document_types (document_type_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_documents_verifier
        FOREIGN KEY (verified_by) REFERENCES users (user_id)
        ON UPDATE CASCADE ON DELETE SET NULL
) ENGINE=InnoDB;


-- ---------------------------------------------------------------------
--  6. APPLICATIONS
-- ---------------------------------------------------------------------

CREATE TABLE applications (
    application_id  INT UNSIGNED      NOT NULL AUTO_INCREMENT,
    student_id      INT UNSIGNED      NOT NULL,
    program_id      SMALLINT UNSIGNED NOT NULL,
    status          ENUM('Submitted', 'Under Review', 'Approved', 'Rejected')
                    NOT NULL DEFAULT 'Submitted',
    applied_at      DATETIME          NOT NULL DEFAULT CURRENT_TIMESTAMP,
    admin_remarks   VARCHAR(500)      NULL,
    reviewed_by     INT UNSIGNED      NULL,
    reviewed_at     DATETIME          NULL,
    PRIMARY KEY (application_id),
    KEY idx_applications_student (student_id),
    KEY idx_applications_program (program_id),
    KEY idx_applications_status (status),
    CONSTRAINT fk_applications_student
        FOREIGN KEY (student_id) REFERENCES students (student_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_applications_program
        FOREIGN KEY (program_id) REFERENCES scholarship_programs (program_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_applications_reviewer
        FOREIGN KEY (reviewed_by) REFERENCES users (user_id)
        ON UPDATE CASCADE ON DELETE SET NULL
) ENGINE=InnoDB;


-- ---------------------------------------------------------------------
--  7. BILLING / DISBURSEMENTS
-- ---------------------------------------------------------------------

CREATE TABLE payment_methods (
    payment_method_id  TINYINT UNSIGNED NOT NULL AUTO_INCREMENT,
    method_name        VARCHAR(40)      NOT NULL,
    PRIMARY KEY (payment_method_id),
    UNIQUE KEY uq_payment_methods_name (method_name)
) ENGINE=InnoDB;

CREATE TABLE disbursements (
    disbursement_id    INT UNSIGNED     NOT NULL AUTO_INCREMENT,
    application_id     INT UNSIGNED     NOT NULL,
    payment_method_id  TINYINT UNSIGNED NOT NULL,
    amount             DECIMAL(10,2)    NOT NULL,
    reference_number   VARCHAR(50)      NOT NULL,
    release_date       DATE             NULL,
    status             ENUM('Pending', 'Released', 'Cancelled')
                       NOT NULL DEFAULT 'Pending',
    processed_by       INT UNSIGNED     NULL,
    created_at         DATETIME         NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (disbursement_id),
    UNIQUE KEY uq_disbursements_reference (reference_number),
    KEY idx_disbursements_application (application_id),
    KEY idx_disbursements_method (payment_method_id),
    CONSTRAINT ck_disbursements_amount CHECK (amount > 0),
    CONSTRAINT ck_disbursements_released
        CHECK (status <> 'Released' OR release_date IS NOT NULL),
    CONSTRAINT fk_disbursements_application
        FOREIGN KEY (application_id) REFERENCES applications (application_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_disbursements_method
        FOREIGN KEY (payment_method_id) REFERENCES payment_methods (payment_method_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_disbursements_processor
        FOREIGN KEY (processed_by) REFERENCES users (user_id)
        ON UPDATE CASCADE ON DELETE SET NULL
) ENGINE=InnoDB;


-- ---------------------------------------------------------------------
--  8. PROFILE CHANGE REQUESTS
--     Name, course and year level are locked once a student has an
--     application, so the student asks and an administrator decides.
--     old_value / new_value hold the raw value (course_id for course).
-- ---------------------------------------------------------------------

CREATE TABLE profile_change_requests (
    request_id    INT UNSIGNED NOT NULL AUTO_INCREMENT,
    student_id    INT UNSIGNED NOT NULL,
    field_name    ENUM('full_name', 'course_id', 'year_level') NOT NULL,
    old_value     VARCHAR(150) NOT NULL,
    new_value     VARCHAR(150) NOT NULL,
    reason        VARCHAR(500) NOT NULL,
    status        ENUM('Pending', 'Approved', 'Rejected')
                  NOT NULL DEFAULT 'Pending',
    admin_note    VARCHAR(500) NULL,
    reviewed_by   INT UNSIGNED NULL,
    requested_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    reviewed_at   DATETIME     NULL,
    PRIMARY KEY (request_id),
    KEY idx_requests_student (student_id),
    KEY idx_requests_status (status),
    CONSTRAINT fk_requests_student
        FOREIGN KEY (student_id) REFERENCES students (student_id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_requests_reviewer
        FOREIGN KEY (reviewed_by) REFERENCES users (user_id)
        ON UPDATE CASCADE ON DELETE SET NULL
) ENGINE=InnoDB;


-- ---------------------------------------------------------------------
--  9. AUDIT LOG  (who changed what, and when)
-- ---------------------------------------------------------------------

CREATE TABLE audit_logs (
    audit_id     BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    user_id      INT UNSIGNED    NULL,
    action       VARCHAR(100)    NOT NULL,
    entity_type  VARCHAR(50)     NULL,
    entity_id    INT UNSIGNED    NULL,
    details      VARCHAR(1000)   NOT NULL DEFAULT '',
    created_at   DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (audit_id),
    KEY idx_audit_user (user_id),
    KEY idx_audit_created (created_at),
    CONSTRAINT fk_audit_user
        FOREIGN KEY (user_id) REFERENCES users (user_id)
        ON UPDATE CASCADE ON DELETE SET NULL
) ENGINE=InnoDB;


-- ---------------------------------------------------------------------
--  REFERENCE DATA  (lookup rows the application needs to run)
-- ---------------------------------------------------------------------

INSERT INTO roles (role_name) VALUES ('Applicant'), ('Administrator');

INSERT INTO payment_methods (method_name)
VALUES ('Cash'), ('Bank Transfer'), ('Check'), ('E-Wallet');

INSERT INTO document_types (type_name)
VALUES ('Application Letter'), ('COG'), ('COR'), ('Barangay Indigency');

INSERT INTO courses (course_name) VALUES
    ('BS in Computer Science'),
    ('BS in Information Technology'),
    ('BS in Criminology'),
    ('BS in Psychology'),
    ('BS in Hospitality Management'),
    ('BS in Business Administration'),
    ('Bachelor of Secondary Education');
