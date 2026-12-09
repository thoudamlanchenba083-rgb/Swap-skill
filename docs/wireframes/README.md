# SkillSwap – UI/UX Wireframes (All 15 Pages)

**Target Implementation:** Phase 9 (Frontend Integration – React, TypeScript, Tailwind CSS)

---

## 1. Visual Design System & Layout Shell

- **Palette:** Monochrome high-contrast black (`#0A0A0A`) & pure white (`#FFFFFF`) primary surfaces, soft grey backgrounds (`#F5F5F7`), subtle borders (`#E5E7EB`), muted slate text (`#52525B`), semantic status accents only for match badges, session states, and error states. Glassmorphism cards used sparingly (e.g., Landing hero preview / Match breakdown modal).
- **Breakpoints:**
  - **Desktop (`>= 1280px`):** Fixed left sidebar (`240px`) + fluid main content (`max-w-6xl`) + top utility bar.
  - **Tablet (`768px`):** Collapsible icon sidebar (`72px`) + 2-column grid cards.
  - **Mobile (`375px`):** Single-column layout + fixed bottom navigation bar (`Dashboard`, `Explore`, `Matches`, `Sessions`, `Profile`) + overflow drawer for `My Skills`, `Requests`, `Reviews`, `Settings`.
- **Shared States (Mandatory on every screen):** Loading skeleton, empty state with primary CTA, inline form validation, toast notifications, and error boundary fallback.

---

## 2. All 15 Pages Index

| # | Page | Route | Release | Wireframe Document | Primary API Endpoint(s) |
| --- | --- | --- | --- | --- | --- |
| 1 | **Landing** | `/` | MVP | [01_auth_and_onboarding.md](./01_auth_and_onboarding.md#1-landing-page) | `GET /api/v1/health/` |
| 2 | **Register** | `/register` | MVP | [01_auth_and_onboarding.md](./01_auth_and_onboarding.md#2-register-page) | `POST /api/v1/auth/register/` |
| 3 | **Login** | `/login` | MVP | [01_auth_and_onboarding.md](./01_auth_and_onboarding.md#3-login-page) | `POST /api/v1/auth/login/`, `/password-reset/` |
| 4 | **Onboarding** | `/onboarding` | MVP | [01_auth_and_onboarding.md](./01_auth_and_onboarding.md#4-onboarding-wizard) | `PATCH /api/v1/profiles/me/`, `POST /api/v1/skills/my/`, `POST /api/v1/availability/` |
| 5 | **Dashboard** | `/dashboard` | MVP | [02_core_discovery_and_matching.md](./02_core_discovery_and_matching.md#5-dashboard) | `GET /api/v1/dashboard/` |
| 6 | **Explore** | `/explore` | MVP | [02_core_discovery_and_matching.md](./02_core_discovery_and_matching.md#6-explore) | `GET /api/v1/discover/`, `GET /api/v1/skills/categories/` |
| 7 | **My Skills** | `/skills` | MVP | [02_core_discovery_and_matching.md](./02_core_discovery_and_matching.md#7-my-skills) | `GET/POST/PATCH/DELETE /api/v1/skills/my/`, `GET /api/v1/skills/` |
| 8 | **Matches** | `/matches` | MVP | [02_core_discovery_and_matching.md](./02_core_discovery_and_matching.md#8-matches) | `GET /api/v1/matches/` |
| 9 | **Requests** | `/requests` | MVP | [03_exchanges_sessions_reviews.md](./03_exchanges_sessions_reviews.md#9-requests) | `GET/POST/PATCH /api/v1/requests/` |
| 10 | **Messages** | `/messages` | **V2** | [04_profile_settings_messages_admin.md](./04_profile_settings_messages_admin.md#10-messages-v2) | `WS /ws/chat/{id}/`, `GET /api/v1/messages/` *(V2)* |
| 11 | **Sessions** | `/sessions` | MVP | [03_exchanges_sessions_reviews.md](./03_exchanges_sessions_reviews.md#11-sessions) | `GET/POST /api/v1/sessions/`, `PATCH /api/v1/sessions/{id}/{action}/`, `availability/` |
| 12 | **Reviews** | `/reviews` | MVP | [03_exchanges_sessions_reviews.md](./03_exchanges_sessions_reviews.md#12-reviews) | `GET/POST /api/v1/reviews/`, `POST /api/v1/moderation/reports/` |
| 13 | **Profile** | `/profile` & `/students/:id` | MVP | [04_profile_settings_messages_admin.md](./04_profile_settings_messages_admin.md#13-profile-own--public-view) | `GET/PATCH /api/v1/profiles/me/`, `GET /api/v1/profiles/{id}/` |
| 14 | **Settings** | `/settings` | MVP | [04_profile_settings_messages_admin.md](./04_profile_settings_messages_admin.md#14-settings) | `PATCH /profiles/me/`, `POST /auth/change-password/`, `availability/`, `moderation/blocks/` |
| 15 | **Admin** | `/admin` | **V2** *(Django Admin in MVP)* | [04_profile_settings_messages_admin.md](./04_profile_settings_messages_admin.md#15-admin-v2-ui--mvp-django-admin) | `GET/PATCH /api/v1/admin/...` *(V2)* |
