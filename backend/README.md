# SkillSwap Backend

> **Status:** Phase 2 Complete (Backend Foundation & Day 0 Schema/Auth Contract).

## Architecture

```text
backend/
├── config/
│   ├── settings/
│   │   ├── base.py     # Shared Django, DRF, SimpleJWT, Spectacular, CORS settings
│   │   ├── dev.py      # Development overrides & console email backend
│   │   └── prod.py     # Production security (HTTPS, HSTS, PostgreSQL, SMTP)
│   ├── urls.py         # /django-admin/, /api/v1/health/, /api/v1/auth/, /api/schema/, /api/docs/
│   ├── asgi.py
│   └── wsgi.py
├── apps/
│   ├── accounts/       # User, AllowedCollegeDomain, EmailVerificationToken, JWT stub, permissions, seed_data
│   ├── profiles/       # StudentProfile
│   ├── skills/         # SkillCategory, Skill, StudentSkill
│   ├── discovery/      # Track 2 (Phase 4)
│   ├── matching/       # Track 2 (Phase 5; Day 0 services.py stub)
│   ├── exchanges/      # ExchangeRequest, ExchangeRequestSkill
│   ├── scheduling/     # AvailabilitySlot, Session (Day 0 get_availability_overlap stub)
│   ├── reviews/        # Review
│   ├── notifications/  # Notification
│   ├── moderation/     # UserBlock, ModerationReport
│   └── analytics/      # AuditLog
├── manage.py
├── pyproject.toml      # Ruff lint/isort configuration
├── pytest.ini
└── requirements.txt
```

## Local Setup & Verification

```bash
cd backend
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env

# Optional: start local PostgreSQL 17 via Docker from repo root
# docker compose up -d

python manage.py migrate
python manage.py seed_data
python manage.py runserver

# Run lint, migration check, and tests
ruff check .
python manage.py makemigrations --check --dry-run
pytest --cov=apps --cov-report=term-missing
```
