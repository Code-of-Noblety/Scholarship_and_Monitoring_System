# Scholarship and Monitoring System

Flask + MySQL backend, vanilla JavaScript (ES modules) frontend. No build step.

```
scholarship-system/
├── database/    schema.sql, ERD.png, ERD.svg, erd.mmd, README.md (normalization notes)
├── backend/
│   ├── run.py                  start the server
│   ├── requirements.txt, .env.example
│   ├── app/
│   │   ├── __init__.py         create_app() (app factory)
│   │   ├── config.py, extensions.py, constants.py, cli.py, seed.py
│   │   ├── models/             one file per area (SQLAlchemy tables)
│   │   ├── services/           business rules (no Flask objects)
│   │   ├── routes/             thin HTTP endpoints, /api/...
│   │   └── utils/              validation, auth decorators, errors
│   └── tests/                  pytest (38 tests)
├── frontend/
│   ├── index.html
│   ├── css/                    base, auth, layout, components, responsive
│   ├── assets/
│   └── js/
│       ├── main.js             entry point
│       ├── config.js           menus per role
│       ├── api/                the only code that calls fetch()
│       ├── core/               state, router, session, event handling
│       ├── components/         table, form, modal, badge, ...
│       ├── pages/              one file per screen
│       └── utils/
└── docs/                       original Figma design
```

Flow of one request: `routes/` checks login and reads JSON, `services/` applies the rules, `models/` talks to the database.

## Run it

```bash
cd backend
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                  # then edit DATABASE_URL and SECRET_KEY
```

**MySQL (recommended):** `mysql -u root -p < ../database/schema.sql`, then set `DATABASE_URL=mysql+pymysql://root:PASSWORD@localhost/scholarship_db` in `.env`.
**No MySQL yet?** Use `DATABASE_URL=sqlite:///scholarship.db` and run `flask --app run init-db`.

```bash
flask --app run seed      # reference data, 3 demo programs, demo accounts
python run.py             # open http://localhost:5000
```

Demo accounts: `admin / Admin2026!` and `student / Student2026!`. Change them before real use.

Tests: `cd backend && pytest`

## Main rules
- Students edit only their contact details once they have an application. Name, course and year level change through an admin-approved request. The student number is locked and only an admin can unlock it.
- Documents are uploaded once per student and reused. An application can be approved only when every required document is Verified.
- Files: PDF/JPG/PNG up to 2 MB, checked by content, not by file name.
- Security: hashed passwords, HttpOnly session cookie, role checks on every endpoint, security headers, no inline scripts.
