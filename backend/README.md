# SkillSwap Backend

> **Status:** Phase 2 (11-app, 16-table schema) + Phase 3 (Authentication & Profiles) merged.
> `accounts` and `profiles` have full APIs; the other apps (`skills`, `matching`, `exchanges`, …)
> currently contain models/migrations only and get their logic in later phases.
>
> **Upgrading an existing dev DB:** Phase 3 re-created the `accounts` and `profiles` initial
> migrations, so drop and re-create your local database (`docker compose down -v`, or delete
> `db.sqlite3`) before running `python manage.py migrate` and `python manage.py seed_data`.

**Phase 4 (Skills & Discovery)** is also merged: skills catalogue, student skills and discovery search.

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
against PostgreSQL. API docs: `/api/v1/docs/` (Swagger) and `/api/v1/schema/` (OpenAPI);
`/api/docs/` and `/api/schema/` remain as aliases. Django admin: `/django-admin/`.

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
See [docs/SRS.md](../docs/SRS.md) and [docs/diagrams/er_diagram.md](../docs/diagrams/er_diagram.md) for the complete 16-table schema and endpoint specifications.


---

## Phase 4 – Skills & Discovery (Track 2)

### Run it (PowerShell)

```powershell
cd backend
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env          # then point DATABASE_URL at your local PostgreSQL
python manage.py migrate
python manage.py seed_skills
python -m pytest
```

PostgreSQL is **required** (trigram search + GIN index; the `pg_trgm` extension is created by the skills migration, which needs a DB user allowed to `CREATE EXTENSION`).

### Endpoints (all under `/api/v1/`, student JWT required)

| Method | Path | Notes |
| --- | --- | --- |
| GET | `skills/categories/` | Active categories |
| GET / POST | `skills/` | `?q=` substring, `?category=` (uuid or slug). POST is a case-insensitive get-or-create (201 new, 200 existing) |
| GET / POST | `skills/my/` | `?type=offered\|wanted`. POST takes `skill_id` **or** `skill_name`(+`category_id`), `skill_type`, `proficiency_level` 1-5, `teaching_experience` (offered), `learning_objective` (wanted) |
| GET / PATCH / DELETE | `skills/my/{id}/` | Owner only (403 otherwise). Skill and type are immutable; delete and re-add instead |
| GET | `discover/` | `q`, `category`, `proficiency_min`, `college`, `skill_type` (default `offered`), `sort` (`relevance`\|`rating`), `page`, `page_size` (max 50) |

Discovery excludes the requester, unverified/inactive/non-student accounts, and blocked users. It uses a constant number of queries per request and returns public profile fields only.

### Integration notes

- Blocked users: discovery calls `apps.moderation.services.get_blocked_user_ids(user)` if that module exists (return ids blocked by **or** blocking `user`); until then nobody is blocked.
- `apps.skills.services` is the supported interface for other apps (`get_or_create_skill`, `add_student_skill`, `normalize_skill_name`).
- Not included: trigram index on `student_profiles.full_name`. Not needed at 1,000 students, worth adding later.

### Demo data

```powershell
python manage.py seed_discovery_demo --students 1000   # demo users, password: demo-pass-123
```

### Phase 4 exit-criteria check

`pytest apps/discovery -s` seeds 1,000 students and asserts every discovery query is under 300 ms (measured 11-20 ms locally on PostgreSQL 16), plus a test that query count does not grow with result size.
