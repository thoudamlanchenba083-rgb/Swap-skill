# SkillSwap

**SkillSwap** is a peer-to-peer college skill-exchange platform where students teach skills they know and learn skills they want through a weighted reciprocal matching engine, structured exchange requests, availability-aware session scheduling, and post-session reputation reviews.

---

## Tech Stack

| Layer | Technology (MVP) | Deferred to Version 2 / 3 |
| --- | --- | --- |
| **Backend** | Django, Django REST Framework, PostgreSQL, SimpleJWT, `drf-spectacular`, `django-filter`, `django-cors-headers` | Redis, Django Channels, Celery / Django-Q, Cloudinary / S3 |
| **Frontend** | React, TypeScript, Tailwind CSS (Vite), React Router, TanStack Query, Axios | Real-time WebSocket chat UI, Admin Analytics UI |
| **Testing & Quality** | `pytest`, `pytest-django`, React Testing Library, Playwright, Ruff / Flake8, ESLint / Prettier | OWASP ZAP CI automation, Sentry |
| **Deployment** | Render (Django + Gunicorn + PostgreSQL + WhiteNoise), Vercel (React SPA) | Embedded Video (Jitsi / Daily) in V3 |

---

## Repository Structure

```text
Swap-skill/
├── backend/                  # Django project (Phase 2+: config/, apps/, manage.py, requirements.txt)
├── frontend/                 # React + TypeScript + Vite SPA (Phase 9+)
├── docs/                     # Phase 1 Planning & Design deliverables
│   ├── SRS.md                # Software Requirements Specification (Modules 01–14, NFRs, Scope, Traceability)
│   ├── ROLES_AND_PERMISSIONS.md  # Roles (Student, Admin), permission classes, & endpoint permission matrix
│   ├── MATCHING_SPEC.md      # Weighted matching formula, normalization rules, & worked example
│   ├── diagrams/             # Use-case diagram, 16-table ER diagram, Level 0 & Level 1 DFDs
│   └── wireframes/           # Wireframes & UI specifications for all 15 screens
├── .gitignore
└── README.md
```

---

## Parallel Work Split & Folder Ownership (5 Tracks)

To enable parallel development without merge conflicts, each track owns specific folders and communicates across apps **only via service functions** (never by importing another app's views or serializers).

| Track | Owner | Phases | Owned Folders / Apps | Starts | Dependencies |
| --- | --- | --- | --- | --- | --- |
| **1 – Core & Accounts** | Agent 1 | 1, 2, 3, CI & Deploy | `docs/`, `backend/config/`, `backend/apps/accounts/`, `backend/apps/profiles/`, `backend/apps/moderation/` (base) | Day 1 | None |
| **2 – Skills & Matching** | Agent 2 | 4, 5 | `backend/apps/skills/`, `backend/apps/discovery/`, `backend/apps/matching/` | Day 3 | Track 1 Day-0 contract & auth stub |
| **3 – Exchanges & Sessions** | Agent 3 | 6, 7 | `backend/apps/exchanges/`, `backend/apps/scheduling/` | Day 3 | Track 1 users; Track 2 skills |
| **4 – Trust & Insights** | Agent 4 | 8, V2 (notif, analytics, admin) | `backend/apps/reviews/`, `backend/apps/notifications/`, `backend/apps/analytics/` | Day 8 | Track 3 sessions & Track 1 users |
| **5 – Frontend** | Agent 5 | 9 | `frontend/` | Day 5 | OpenAPI schema (`drf-spectacular`) |

---

## Repository Rules & Workflow

### 1. Branch Strategy
- **`main`**: Production-ready branch. Updated only after a verified integration merge point passes all tests and checks.
- **`dev`**: Active integration branch. All feature/task branches merge into `dev` via pull request.
- **Feature branches**: One branch per task using the convention:
  - `feature/<track>-<short-description>` (e.g., `feature/t1-auth-jwt`, `feature/t2-matching-engine`)
  - `fix/<short-description>`
  - `docs/<short-description>`

### 2. Pull Request & Ownership Rules
1. Edit only the folders owned by your track. Any change to another track's app must go through a PR reviewed by that app's owner.
2. Only the owner of an app creates its database migrations. Shared model changes are coordinated by Track 1 and announced to all tracks.
3. Inter-app communication must go through `services.py` functions (e.g., `matching.services.get_match_score(a, b)`, `scheduling.services.get_availability_overlap(a, b)`).
4. Any API request/response change must update the OpenAPI schema (`drf-spectacular`) in the same PR. Breaking changes require Track 5 sign-off.

### 3. Code Style & Quality Standards
- **Backend (Python)**: PEP 8 via `ruff` / `black` / `isort` (line length 100), type hints on service functions, docstrings on public services and permissions. Business logic lives in `services.py`, keeping views thin.
- **Frontend (TypeScript)**: Strict TypeScript (`strict: true`), ESLint + Prettier, functional React components with TanStack Query hooks.

### 4. Testing & CI Checks
- Every track maintains isolated tests and fixtures inside its own app so tests can run independently:
  ```bash
  # Run tests for a single app
  pytest apps/<app_name>

  # Run full backend test suite with coverage (target >= 80% on services & permissions)
  pytest --cov=apps --cov-report=term-missing
  ```
- **CI Pipeline (GitHub Actions)** runs on every PR into `dev` and `main`:
  - Backend linting (`ruff check .`) and formatting check
  - Django migration check (`python manage.py makemigrations --check --dry-run`)
  - Full `pytest` suite against PostgreSQL
  - Frontend type-check (`tsc --noEmit`), lint (`npm run lint`), and build (`npm run build`)

---

## Phase 1 Deliverables Index

| Deliverable | Document | Status |
| --- | --- | --- |
| Software Requirements Specification (Modules 01–14, NFRs, Scope, Traceability) | [docs/SRS.md](docs/SRS.md) | Complete |
| Roles & Endpoint Permission Matrix | [docs/ROLES_AND_PERMISSIONS.md](docs/ROLES_AND_PERMISSIONS.md) | Complete |
| Matching Formula & Normalization Spec | [docs/MATCHING_SPEC.md](docs/MATCHING_SPEC.md) | Complete |
| Use-Case Diagram | [docs/diagrams/use_case_diagram.md](docs/diagrams/use_case_diagram.md) | Complete |
| ER Diagram (16 Tables) | [docs/diagrams/er_diagram.md](docs/diagrams/er_diagram.md) | Complete |
| Level 0 & Level 1 Data Flow Diagrams | [docs/diagrams/dfd.md](docs/diagrams/dfd.md) | Complete |
| Page Wireframes (All 15 Pages) | [docs/wireframes/README.md](docs/wireframes/README.md) | Complete |

---

## Implementation Roadmap Summary

- **Phase 1 (Days 1–3)**: Planning & Design *(Complete)*
- **Phase 2 (Days 4–6)**: Backend Foundation (Django, 11 apps, 16-table schema, seed command, CI)
- **Phase 3 (Days 7–9)**: Authentication & Profiles (JWT, college email allow-list, permissions) *(Implemented)*
- **Phase 4 (Days 10–12)**: Skill Management & Discovery *(Implemented)*
- **Phase 5 (Days 13–16)**: Matching Engine *(Implemented; availability factor stubbed until Phase 7)*
- **Phase 6 (Days 17–18)**: Exchange Workflow *(Implemented)*
- **Phase 7 (Days 19–21)**: Availability & Sessions
- **Phase 8 (Days 22–23)**: Reviews & Dashboard
- **Phase 9 (Days 24–31)**: Frontend Integration
- **Phase 10 (Days 32–36)**: Testing, Security Scan & Deployment
- **Phase 11 (Post-MVP)**: Version 2 (Notifications API, Real-Time Chat, Admin Panel, Analytics)
- **Phase 12 (Post-V2)**: Version 3 (AI Recommendations, Embedded Video, Progress Tracking)
