# SkillSwap – Software Requirements Specification (SRS)

**Version:** 1.0 (Phase 1 Scope Lock)  
**Date:** December 9, 2026  
**Project:** SkillSwap – Peer-to-Peer College Skill Exchange Platform

---

## 1. Introduction

### 1.1 Purpose
This Software Requirements Specification (SRS) locks the functional and non-functional scope for **SkillSwap** across its **MVP (Phases 1–10)**, **Version 2 (Phase 11)**, and **Version 3 (Phase 12)** releases. It serves as the single requirements baseline for backend, frontend, and QA tracks.

### 1.2 Product Overview
SkillSwap connects verified college students to exchange skills on a peer-to-peer basis without monetary transactions. Students list skills they can teach (`offered`) and skills they want to learn (`wanted`), discover peers, receive ranked recommendations from a weighted matching engine, propose skill exchanges, schedule conflict-free learning sessions in UTC, and build reputation through post-session reviews.

### 1.3 System Architecture Summary
- **Backend:** Django + Django REST Framework (DRF), PostgreSQL, SimpleJWT, `drf-spectacular` (OpenAPI 3.x), `django-filter`, `django-cors-headers`. Business logic lives in `services.py` modules.
- **Frontend:** React + TypeScript + Tailwind CSS (Vite), React Router, TanStack Query, Axios with JWT refresh interceptor.
- **Infrastructure (MVP):** Render (Gunicorn + PostgreSQL + WhiteNoise) and Vercel (React SPA).
- **Deferred Infrastructure (V2+):** Redis, Django Channels (WebSockets), Celery/Django-Q, Cloudinary/S3.

---

## 2. Release Scope: MVP vs Version 2 vs Version 3

| Module | Module Name | MVP (Phases 1–10) | Version 2 (Phase 11) | Version 3 (Phase 12) |
| --- | --- | --- | --- | --- |
| **01** | Registration & Authentication | College email allow-list, JWT login/refresh/logout blacklist, email verification, password reset | Stricter rate limits, audit logging | — |
| **02** | Student Profile & Onboarding | Profile CRUD, public vs private view, local avatar upload, onboarding wizard, settings | S3/Cloudinary storage | — |
| **03** | Skill Catalogue & Management | Categories (Admin), case-insensitive normalized skills, offered/wanted CRUD, proficiency/exp/objective | Admin UI for categories | Skill milestones |
| **04** | Skill Discovery & Search | Full-text/trigram search, category/proficiency/college filters, sorting, pagination (`<300 ms`) | — | — |
| **05** | Matching Engine | Weighted heuristic (`0.50S+0.20A+0.15P+0.10C+0.05R`), reciprocal-first ranking, breakdown, cache | Weight tuning from session/rating data, learning-goal similarity, cold-start strategy | ML/AI recommendations trained on completed outcomes |
| **06** | Exchange Request Workflow | Send, accept, reject, cancel; strict state machine; `exchange_request_skills`; transactional | — | — |
| **07** | Availability & Session Scheduling | Weekly availability slots, overlap checks, propose/confirm/reschedule/cancel/complete, UTC | Scheduled reminders (Celery/Django-Q) | Embedded video calls (Jitsi / Daily) |
| **08** | Reviews & Reputation | 1–5 rating + comment on completed sessions, 1 review/participant/session, cached avg rating | — | — |
| **09** | Student Dashboard | KPIs (offered, wanted, active exchanges, completed sessions, pending requests, avg rating), activity, top matches | — | Learning progress dashboard |
| **10** | Onboarding & Settings | 4-step onboarding flow, timezone/preferences/password/deactivate settings | — | — |
| **11** | Moderation & Safety | Block users, report users/reviews (API + DB), Django Admin review | Dedicated Admin Moderation UI, user suspension | — |
| **12** | Notifications | DB rows written on request/session events (`notifications` table) | Notifications API (`GET`, mark-read, unread count), scheduled reminders | — |
| **13** | Real-Time Messaging | *Deferred (UI wireframe defined; excluded from MVP build)* | Django Channels + Redis WebSocket chat, read receipts, REST history fallback | — |
| **14** | Admin Operations, Analytics & Extensions | Django Admin for seed/categories/moderation; `audit_logs` table | Admin Panel UI, Platform Analytics endpoints/charts, full audit log | AI Matching, Video Sessions, Learning Progress Tracking |

---

## 3. Functional Requirements (Modules 01–14)

### Module 01 – User Registration & Authentication *(MVP)*
- **FR-01.1:** Students register using an institutional email whose domain exists in `allowed_college_domains` (`is_active=True`). Non-allow-listed domains are rejected with `400 Bad Request`.
- **FR-01.2:** Email addresses are unique and case-insensitive (`users.email`). Custom user model uses `email` as `USERNAME_FIELD` and includes `role` (`student` | `admin`).
- **FR-01.3:** On registration, the system creates an unverified user (`is_verified=False`) and sends a time-limited verification token (`email_verification_tokens`, console backend in dev, SMTP in prod).
- **FR-01.4:** Users authenticate via `POST /api/v1/auth/login/` to receive a short-lived JWT access token (e.g., 15 min) and rotating refresh token (e.g., 7 days).
- **FR-01.5:** Token refresh (`POST /api/v1/auth/token/refresh/`) rotates refresh tokens; logout (`POST /api/v1/auth/logout/`) blacklists the active refresh token.
- **FR-01.6:** Password reset flow generates a single-use reset token and invalidates prior reset tokens upon completion.

### Module 02 – Student Profile & Onboarding *(MVP)*
- **FR-02.1:** Every registered student receives a corresponding `student_profiles` row.
- **FR-02.2:** Students can read and update their full profile via `GET/PATCH /api/v1/profiles/me/`, including `full_name`, `college_name`, `department`, `graduation_year`, `bio`, `college_preference`, `timezone`, and `avatar`.
- **FR-02.3:** Public profile view (`GET /api/v1/profiles/{id}/`) exposes public fields (name, college, department, bio, avatar, skills, avg rating, review count) while hiding private fields (`email`, exact preferences, account flags).
- **FR-02.4:** Profile photo uploads validate MIME type (`image/jpeg`, `image/png`, `image/webp`) and maximum file size (`<= 2 MB`), stored locally in MVP.

### Module 03 – Skill Catalogue & Management *(MVP)*
- **FR-03.1:** Administrators manage `skill_categories` (name, slug, description, active state). Students read categories via `GET /api/v1/skills/categories/`.
- **FR-03.2:** Canonical skills are stored in `skills` with a unique case-insensitive `normalized_name` (e.g., `"python"` and `"Python"` resolve to the same skill record).
- **FR-03.3:** Students perform CRUD on their own `student_skills` (`type = offered | wanted`), recording `proficiency_level` (1–5), optional `teaching_experience` (for offered), and optional `learning_objective` (for wanted).
- **FR-03.4:** A student cannot add the same `(skill, type)` pair twice (enforced by unique constraint). A student cannot modify or delete another student's `student_skills`.

### Module 04 – Skill Discovery & Search *(MVP)*
- **FR-04.1:** `GET /api/v1/discover/` searches active, verified students by skill name or student name using PostgreSQL full-text/trigram search.
- **FR-04.2:** Supports query filters: `category`, `proficiency_min`, `college`, `skill_type` (default `offered`), and excludes the requesting user and blocked users.
- **FR-04.3:** Supports sorting by `relevance` (default) and `rating` (descending `avg_rating`), and consistent page-number pagination.

### Module 05 – Intelligent Matching Engine *(MVP; Tuning V2)*
- **FR-05.1:** `GET /api/v1/matches/` computes a weighted compatibility score $M \in [0, 100]$:
  $$M = 0.50S + 0.20A + 0.15P + 0.10C + 0.05R$$
  (See [MATCHING_SPEC.md](./MATCHING_SPEC.md) for exact normalization rules.)
- **FR-05.2:** Candidates are fetched via an optimized single query intersecting candidate `offered` skills with the requester's `wanted` skills (no N+1 loops).
- **FR-05.3:** Each match is classified as `reciprocal` (both students teach at least one skill the other wants) or `one_way` (candidate teaches what requester wants). Reciprocal matches rank above one-way matches, then sorted by score descending.
- **FR-05.4:** Optional `?skill=<id|name>` query parameter filters matches to candidates teaching that skill.
- **FR-05.5:** Response returns candidate ID, profile summary, `score`, `match_type`, matched skills, and per-factor breakdown (`S`, `A`, `P`, `C`, `R`).
- **FR-05.6:** Match results are cached per user with short TTL and invalidated whenever the user's skills or availability change.

### Module 06 – Exchange Request Workflow *(MVP)*
- **FR-06.1:** Students initiate an exchange via `POST /api/v1/requests/` specifying `receiver_id`, optional `message`, and 1+ entries in `exchange_request_skills` (`skill_id`, `direction`: `sender_teaches` | `receiver_teaches`).
- **FR-06.2:** State machine enforces `pending -> accepted | rejected | cancelled` only. Terminal states (`accepted`, `rejected`, `cancelled`) reject all further transitions with `400 Bad Request`.
- **FR-06.3:** Authorization rules: only `receiver` can `accept` or `reject`; only `sender` can `cancel`. Non-participants receive `403 Forbidden`.
- **FR-06.4:** Self-requests (`sender == receiver`) and duplicate `pending` requests between the same pair are rejected.
- **FR-06.5:** Each request creation or status transition executes inside a DB transaction (`transaction.atomic`) and inserts a corresponding `notifications` record for the other party.

### Module 07 – Availability & Session Scheduling *(MVP)*
- **FR-07.1:** Students manage weekly recurring slots (`availability_slots`: `day_of_week` 0–6, `start_time_utc`, `end_time_utc`). System validates `start_time_utc < end_time_utc` and rejects overlapping slots for the same student.
- **FR-07.2:** Real availability overlap feeds factor $A$ in `matching.services` via `scheduling.services.get_availability_overlap(student_a, student_b)` (Phase 7 replaces Phase 5 stub).
- **FR-07.3:** Students book sessions (`POST /api/v1/sessions/`) only against an `accepted` exchange request. Fields: `exchange_request_id`, `start_time_utc`, `duration_minutes`, `mode` (`online` | `offline`), and `meeting_link` or `location`.
- **FR-07.4:** Booking and rescheduling validate that both participants are available in the requested window and neither has an overlapping active (`proposed`, `confirmed`, `rescheduled`) session. Double-booking returns `400 Bad Request`.
- **FR-07.5:** Session lifecycle: `proposed -> confirmed -> completed`, with `rescheduled` (re-confirmable) and `cancelled` side branches. Only request participants may act on a session.
- **FR-07.6:** All timestamps are persisted in UTC and converted to the student's local timezone on the frontend.

### Module 08 – Reviews & Reputation System *(MVP)*
- **FR-08.1:** Only participants of a `completed` session may submit a review via `POST /api/v1/reviews/` with `rating` (integer 1–5) and `comment`.
- **FR-08.2:** Enforces one review per `(session, reviewer)` via DB unique constraint, no self-reviews, and `reviewee` must be the other session participant.
- **FR-08.3:** Submitting a review atomically recalculates and persists `avg_rating` and `review_count` on the reviewee's `student_profiles` row, immediately feeding factor $R$ in matching.

### Module 09 – Student Dashboard *(MVP)*
- **FR-09.1:** `GET /api/v1/dashboard/` returns a single aggregated payload for the authenticated student: `skills_offered_count`, `skills_wanted_count`, `active_exchanges_count`, `completed_sessions_count`, `pending_requests_count`, `avg_rating`, `recent_activity`, and `top_matches` (top 5).

### Module 10 – Onboarding & Account Settings *(MVP)*
- **FR-10.1:** Tracks `onboarding_completed` on `student_profiles`. The frontend 4-step wizard saves profile details, offered skills, wanted skills, and availability slots before marking onboarding complete.
- **FR-10.2:** Settings screen allows updating timezone, college preference, changing password, and deactivating account.

### Module 11 – Moderation, Reporting & Safety *(MVP Base + V2 Admin UI)*
- **FR-11.1:** Students can block/unblock other users (`user_blocks`). Blocked users are mutually excluded from discovery, matches, and exchange requests.
- **FR-11.2:** Students can report inappropriate reviews or users (`moderation_reports`), placing items into the moderation queue for Administrator triage.
- **FR-11.3:** In MVP, Administrators resolve reports and suspend accounts via Django Admin. In V2, a dedicated Admin UI replaces Django Admin for moderation workflows.

### Module 12 – Notifications & Reminders *(MVP Writes; V2 API/UI)*
- **FR-12.1 (MVP):** Exchange request and session lifecycle transitions write rows to `notifications`.
- **FR-12.2 (V2):** Expose `GET /api/v1/notifications/`, `PATCH /api/v1/notifications/{id}/read/`, `POST /api/v1/notifications/read-all/`, unread badge count, and scheduled session/review reminders via Celery/Django-Q.

### Module 13 – Real-Time Messaging & Chat *(V2)*
- **FR-13.1 (V2):** `messaging` app using Django Channels + Redis with JWT-authenticated WebSockets, conversation history REST fallback, read receipts, and `<1s` message delivery latency on production.

### Module 14 – Admin Operations, Analytics & Extensions *(V2 & V3)*
- **FR-14.1 (V2):** Admin UI for college domain allow-list management, user suspension, skill categories, moderation queue, platform statistics/charts (`analytics`), and mandatory `audit_logs` on every admin action.
- **FR-14.2 (V3):** AI-based recommendation model trained on completed session outcomes; embedded video sessions (Jitsi/Daily); learning progress tracking (goals, milestones, skills gained).

---

## 4. Non-Functional Requirements

| Category | Requirement | Verification Target |
| --- | --- | --- |
| **Performance** | `GET /api/v1/discover/` responds in `< 300 ms` on 1,000 seeded students; zero N+1 queries on discovery and matching. | `EXPLAIN ANALYZE` + Django query count assertions in pytest (Phases 4, 5, 10). |
| **Security** | JWT short access + rotating blacklisted refresh; BOLA/IDOR protection on every private resource (`401`/`403`); rate limiting on auth endpoints; upload MIME/size checks; XSS sanitization; `DEBUG=False`, HSTS, strict CORS in prod. | Automated auth/permission tests (Phase 3+) & OWASP ZAP scan (Phase 10). |
| **Data Integrity** | Foreign keys, unique constraints, check constraints, and `transaction.atomic` for state transitions & rating updates from first migration. | PostgreSQL constraint tests (Phases 2–8). |
| **Testability & Coverage** | `>= 80%` test coverage on backend `services.py` and `permissions.py`; Playwright E2E full student journey passing against production. | `pytest --cov` & Playwright CI (Phase 10). |
| **Usability & Accessibility** | Responsive UI verified at `375px` (mobile), `768px` (tablet), `1280px` (desktop); keyboard navigation and ARIA labels for interactive controls. | Manual & RTL/Playwright checks (Phases 9–10). |
| **Reliability & Backups** | Automated PostgreSQL backups with at least one verified restore test; Sentry error monitoring and uptime checks in production. | Phase 10 deployment checklist. |

---

## 5. Phase 1 Exit Criteria – MVP Feature Traceability Matrix

Every MVP feature maps to at least one **Database Table**, **API Endpoint**, and **Frontend Screen**:

| MVP Feature | Module | Database Table(s) | API Endpoint(s) | Screen(s) |
| --- | --- | --- | --- | --- |
| Student Registration & College Domain Check | 01 | `users`, `allowed_college_domains`, `email_verification_tokens` | `POST /api/v1/auth/register/`, `POST /api/v1/auth/verify-email/` | Register, Verification Result |
| Login, JWT Refresh, Logout & Password Reset | 01 | `users`, `email_verification_tokens` | `POST /api/v1/auth/login/`, `/token/refresh/`, `/logout/`, `/password-reset/` | Login, Forgot Password |
| Own & Public Student Profile | 02 | `student_profiles`, `users` | `GET/PATCH /api/v1/profiles/me/`, `GET /api/v1/profiles/{id}/`, `POST /api/v1/profiles/me/avatar/` | Profile (Own & Public), Onboarding |
| Account Settings & Deactivation | 10 | `users`, `student_profiles` | `PATCH /api/v1/profiles/me/`, `POST /api/v1/auth/change-password/`, `DELETE /api/v1/profiles/me/` | Settings |
| Skill Catalogue & Categories | 03 | `skill_categories`, `skills` | `GET /api/v1/skills/categories/`, `GET/POST /api/v1/skills/` | My Skills, Onboarding |
| Student Offered & Wanted Skills | 03 | `student_skills`, `skills` | `GET/POST/PATCH/DELETE /api/v1/skills/my/` | My Skills, Onboarding |
| Skill Discovery & Search | 04 | `student_profiles`, `student_skills`, `skills`, `user_blocks` | `GET /api/v1/discover/` | Explore |
| Weighted Reciprocal & One-Way Matching | 05 | `student_skills`, `availability_slots`, `student_profiles`, `user_blocks` | `GET /api/v1/matches/` | Matches, Dashboard |
| Exchange Request Lifecycle | 06 | `exchange_requests`, `exchange_request_skills`, `notifications` | `GET/POST /api/v1/requests/`, `PATCH /api/v1/requests/{id}/` | Requests, Profile (Send Request) |
| Weekly Availability Management | 07 | `availability_slots` | `GET/POST/PATCH/DELETE /api/v1/availability/` | Onboarding, Settings, Sessions |
| Session Booking & Status Flow | 07 | `sessions`, `exchange_requests`, `availability_slots`, `notifications` | `GET/POST /api/v1/sessions/`, `PATCH /api/v1/sessions/{id}/{action}/` | Sessions |
| Post-Session Reviews & Rating Avg | 08 | `reviews`, `sessions`, `student_profiles` | `POST /api/v1/reviews/`, `GET /api/v1/reviews/` | Reviews, Sessions, Profile |
| Student Workspace Dashboard | 09 | `student_skills`, `exchange_requests`, `sessions`, `reviews`, `student_profiles` | `GET /api/v1/dashboard/` | Dashboard |
| Block & Report Abuse | 11 | `user_blocks`, `moderation_reports` | `POST/DELETE /api/v1/moderation/blocks/`, `POST /api/v1/moderation/reports/` | Profile, Reviews, Settings, Admin (Django Admin in MVP) |
| Public Marketing & Entry | — | — | `GET /api/v1/health/` (status) | Landing |

> **V2 Screens Wired in Phase 1 Wireframes:** `Messages` (Module 13) and `Admin` UI (Module 14) are wireframed in Phase 1 for architectural completeness and clearly tagged as **Version 2**.
