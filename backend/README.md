# SkillSwap Backend

> **Status:** Phase 1 Complete (Planning & Design). Django project scaffolding begins in **Phase 2 – Backend Foundation**.

## Planned Architecture (`Phase 2+`)

```text
backend/
├── config/
│   ├── settings/
│   │   ├── base.py
│   │   ├── dev.py
│   │   └── prod.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── apps/
│   ├── accounts/       # Track 1: Custom User, JWT auth, email verification, college domain allow-list
│   ├── profiles/       # Track 1: StudentProfile, avatar upload, onboarding, settings
│   ├── skills/         # Track 2: SkillCategory, Skill, StudentSkill (offered/wanted)
│   ├── discovery/      # Track 2: Full-text / trigram search, filters, sorting, pagination
│   ├── matching/       # Track 2: Weighted heuristic matching engine (services.py)
│   ├── exchanges/      # Track 3: ExchangeRequest, ExchangeRequestSkill, state machine
│   ├── scheduling/     # Track 3: AvailabilitySlot, Session booking, UTC overlap checks
│   ├── reviews/        # Track 4: Review submission, rating aggregation, dashboard KPIs
│   ├── notifications/  # Track 4: Notification storage (MVP writes; V2 endpoints & Celery)
│   ├── moderation/     # Track 1 (base) / Track 4 (V2 admin): UserBlock, ModerationReport
│   └── analytics/      # Track 4: AuditLog & V2 platform analytics
├── manage.py
├── requirements.txt
└── pytest.ini
```

See [docs/SRS.md](../docs/SRS.md) and [docs/diagrams/er_diagram.md](../docs/diagrams/er_diagram.md) for the complete 16-table schema and endpoint specifications.
