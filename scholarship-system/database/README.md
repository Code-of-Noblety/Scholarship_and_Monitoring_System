# Database

- `schema.sql` : MySQL 8 schema (15 tables) + reference data. Run: `mysql -u root -p < database/schema.sql`
- `ERD.png` / `ERD.svg` : the diagram. `erd.mmd` is its Mermaid source (edit, then re-render with `mmdc -i erd.mmd -o ERD.png`).

![ERD](ERD.png)

## Why it is normalized

| Rule | How the design follows it |
|---|---|
| **1NF** (one value per cell) | A program's required documents are rows in `program_requirements`, not a comma list. A term is `school_year` + `semester`, not one text blob. |
| **2NF** (no partial dependency) | `program_requirements` has a composite key and no other columns. `academic_records` stores only the GPA; the school year and semester live once in `academic_terms`. |
| **3NF** (no dependency between non-key columns) | Course name lives in `courses`, role name in `roles`, document and payment-method names in their own tables. Other tables store only the id. |

## Design decisions

- **Lookup table vs ENUM.** Lists an administrator may change (roles, courses, document types, payment methods) are tables. Fixed workflow states (Pending / Verified / Rejected ...) are ENUMs.
- **Eligibility is not stored.** "Qualifies / Not Qualified" is calculated from the GPA and the program's `min_gpa`, so it can never go out of date. Lower GPA is better (Philippine scale), so a student qualifies when `gpa <= min_gpa`.
- **Documents belong to the student**, not to an application. `UNIQUE(student_id, document_type_id)` means one current file per type, reused by every application.
- **Files stay on disk**, with a random name. The database keeps only metadata (`stored_filename`, `mime_type`, `file_size`).
- **Passwords** are stored only as hashes (`password_hash`).
- **Integrity in the database itself**: foreign keys, UNIQUE keys, and CHECKs (year level 1-4, GPA 1.00-5.00, amount > 0, a Released payment must have a release date).
- **Accountability**: `reviewed_by`, `verified_by`, `processed_by`, `recorded_by` point to `users`; `audit_logs` keeps who did what; `profile_change_requests` keeps old and new values.
