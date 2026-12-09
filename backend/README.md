# SkillSwap Backend

> **Status:** Phase 3 (Authentication & Profiles) implemented for Track 1 apps `accounts` and
> `profiles`. Other apps (`skills`, `matching`, `exchanges`, …) are added by their owning tracks.

## Quick start

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env              # set DATABASE_URL (PostgreSQL) and DJANGO_SECRET_KEY
python manage.py migrate
python manage.py add_college_domain mit.edu "MIT"     # allow-list a college email domain
python manage.py createsuperuser                      # admin (role=admin) for Django Admin
python manage.py runserver
```

Without `DATABASE_URL` the project falls back to SQLite for quick local use. Verification and
password-reset emails print to the console in dev.

Tests: `pytest` (or `pytest apps/accounts`). CI runs ruff, the migration check and pytest
against PostgreSQL. API docs: `/api/v1/docs/` (Swagger) and `/api/v1/schema/` (OpenAPI).

## Phase 3 endpoints (`/api/v1/`)

| Endpoint | Notes |
| --- | --- |
| `GET health/` | DB connectivity |
| `POST auth/register/` | `{email, password, full_name}`; email domain must be allow-listed; creates unverified user + profile; sends verification email |
| `POST auth/verify-email/` | `{token}`; single-use, 24 h expiry |
| `POST auth/login/` | returns `access` (15 min), `refresh` (7 d, rotating) and `user`; 10/min/IP |
| `POST auth/token/refresh/` | rotates refresh token, blacklists the old one |
| `POST auth/logout/` | `{refresh}`; blacklists it (must belong to caller) |
| `POST auth/password-reset/` | `{email}`; always 200 (no account enumeration) |
| `POST auth/password-reset/confirm/` | `{token, password}`; single-use, 1 h expiry; revokes all sessions |
| `POST auth/change-password/` | `{current_password, new_password}`; revokes all sessions |
| `GET/PATCH/DELETE profiles/me/` | own profile; DELETE soft-deactivates and revokes tokens |
| `POST profiles/me/avatar/` | multipart `avatar`; JPEG/PNG/WebP, ≤ 2 MB, re-encoded server-side |
| `GET profiles/{id}/` | public fields only (`{id}` is the **profile** id) |

Errors use the shared envelope `{"error": {"code", "message", "details"}}`; lists use
`{count, next, previous, results}` (`config/exceptions.py`, `config/pagination.py`).

## Shared helpers for other tracks (`apps/accounts/permissions.py`)

`IsStudent`, `IsAdmin`, `IsOwner` and `get_current_student(request)`. `IsStudent` requires an
active, e-mail-verified `student`; unauthenticated callers get 401, others 403.

## Layout

```text
backend/
├── config/            settings/{base,dev,test,prod}.py, urls, exceptions, pagination
├── apps/accounts/     User, AllowedCollegeDomain, EmailVerificationToken, auth endpoints
├── apps/profiles/     StudentProfile, profile + avatar endpoints
├── conftest.py        shared fixtures (make_student, login, ...)
└── manage.py, requirements.txt, pytest.ini, pyproject.toml
```

See [docs/SRS.md](../docs/SRS.md) and [docs/diagrams/er_diagram.md](../docs/diagrams/er_diagram.md).
