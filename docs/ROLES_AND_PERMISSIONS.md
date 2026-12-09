# SkillSwap – Roles & Endpoint Permission Matrix

**Scope:** Phase 1 Design & Day 0 Shared API Contract  
**Owner:** Track 1 (Core and Accounts)

---

## 1. System Roles

| Role | `users.role` Value | Description | Capabilities |
| --- | --- | --- | --- |
| **Guest** | *(unauthenticated)* | Public visitor | View landing page, health endpoint, register with college email, verify email, log in, request/confirm password reset. Cannot access any student or admin data (`401 Unauthorized`). |
| **Student** | `student` | Verified college learner & peer mentor | Manage own profile/skills/availability, discover peers, view matches, send/respond to exchange requests, schedule/confirm/complete sessions, submit post-session reviews, view dashboard, block/report users/reviews. |
| **Administrator** | `admin` | Platform moderator & operator | All management privileges: manage `allowed_college_domains`, `skill_categories`, resolve `moderation_reports`, suspend/reactivate users, view `audit_logs` & V2 platform analytics. Uses Django Admin in MVP; dedicated Admin UI in V2. |

---

## 2. Permission Classes & Auth Helpers (`apps/accounts/permissions.py`)

Every private resource enforces **both** view-level role permissions and object-level ownership/participation checks:

| Symbol | Type | Rule | Failure Status |
| --- | --- | --- | --- |
| `get_current_student(request)` | Helper | Returns `request.user.profile` if authenticated, `is_active=True`, `is_verified=True`, and `role == 'student'`; raises `PermissionDenied` otherwise. | `401` / `403` |
| `IsStudent` | BasePermission | Requires `request.user.is_authenticated`, `is_active=True`, `is_verified=True`, and `role == 'student'`. | `401` (unauth) / `403` (wrong role or unverified) |
| `IsAdmin` | BasePermission | Requires `request.user.is_authenticated` and `role == 'admin'` (or `is_superuser`). | `401` (unauth) / `403` (not admin) |
| `IsOwner` | BasePermission (Object) | Checks `obj.user_id == request.user.id` or `obj.student_id == request.user.id` (or `obj.id == request.user.id` on profile). | `403 Forbidden` |
| `IsParticipant` | BasePermission (Object) | For `ExchangeRequest` / `Session`: requires `request.user.id in (sender_id, receiver_id)`. Specific actions enforce `sender`-only or `receiver`-only rules. | `403 Forbidden` |

---

## 3. Shared API Response, Error & Pagination Format (Day 0 Contract)

### Pagination Envelope (`PageNumberPagination`, default `page_size=20`, max `50`)
```json
{
  "count": 42,
  "next": "https://api.skillswap.dev/api/v1/discover/?page=2",
  "previous": null,
  "results": []
}
```

### Standard Error Envelope
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Human-readable summary",
    "details": {
      "field_name": ["Specific validation error"]
    }
  }
}
```
- **`401 Unauthorized`**: Missing, malformed, expired, or blacklisted JWT token.
- **`403 Forbidden`**: Authenticated user lacks role, verification, ownership, or participation permission.
- **`400 Bad Request`**: Validation failure, illegal state transition, overlapping slot/session, duplicate pending request, or non-allow-listed email domain.

---

## 4. Complete Endpoint Permission Matrix

### 4.1 System & Authentication (`accounts`)

| Method & Endpoint | Release | Guest | Student | Admin | Object / Business Rules |
| --- | --- | --- | --- | --- | --- |
| `GET /api/v1/health/` | MVP | Allow | Allow | Allow | DB connectivity check only. |
| `POST /api/v1/auth/register/` | MVP | Allow | Deny | Deny | Validates domain against `allowed_college_domains`; rate-limited. |
| `POST /api/v1/auth/verify-email/` | MVP | Allow | Allow | Allow | Validates signed/hashed token in `email_verification_tokens`. |
| `POST /api/v1/auth/login/` | MVP | Allow | Allow | Allow | Returns access + refresh JWT; rate-limited. |
| `POST /api/v1/auth/token/refresh/` | MVP | Allow | Allow | Allow | Rotates refresh token; rejects blacklisted tokens. |
| `POST /api/v1/auth/logout/` | MVP | Deny | Allow | Allow | Blacklists caller's refresh token. |
| `POST /api/v1/auth/password-reset/` | MVP | Allow | Allow | Allow | Sends reset link; uniform `200` to avoid email enumeration. |
| `POST /api/v1/auth/password-reset/confirm/` | MVP | Allow | Allow | Allow | Validates reset token and updates password. |
| `POST /api/v1/auth/change-password/` | MVP | Deny | Own | Own | Requires `current_password` verification. |

### 4.2 Student Profiles (`profiles`)

| Method & Endpoint | Release | Guest | Student | Admin | Object / Business Rules |
| --- | --- | --- | --- | --- | --- |
| `GET /api/v1/profiles/me/` | MVP | Deny | Own | Own | Returns full private + public profile (`401` if unauthenticated). |
| `PATCH /api/v1/profiles/me/` | MVP | Deny | Own | Own | Updates editable profile fields & `onboarding_completed`. |
| `DELETE /api/v1/profiles/me/` | MVP | Deny | Own | Own | Soft-deactivates account (`is_active=False`). |
| `POST /api/v1/profiles/me/avatar/` | MVP | Deny | Own | Own | Validates image MIME (`jpg/png/webp`) & size `<= 2 MB`. |
| `GET /api/v1/profiles/{id}/` | MVP | Deny | Allow | Allow | Public fields only (`email`, `college_preference` hidden); `404` if blocked. |

### 4.3 Skills & Discovery (`skills`, `discovery`, `matching`)

| Method & Endpoint | Release | Guest | Student | Admin | Object / Business Rules |
| --- | --- | --- | --- | --- | --- |
| `GET /api/v1/skills/categories/` | MVP | Allow | Allow | Allow | Active skill categories. |
| `POST/PATCH/DELETE /api/v1/skills/categories/{id}/` | MVP | Deny | Deny | Allow | Admin-only category management (Django Admin in MVP; REST in V2). |
| `GET /api/v1/skills/` | MVP | Deny | Allow | Allow | Searchable normalized skill catalogue. |
| `POST /api/v1/skills/` | MVP | Deny | Allow | Allow | Creates or returns case-insensitive normalized skill. |
| `GET /api/v1/skills/my/` | MVP | Deny | Own | Deny | Lists caller's `offered` and `wanted` `student_skills`. |
| `POST /api/v1/skills/my/` | MVP | Deny | Own | Deny | Enforces unique `(student, skill, type)`. |
| `PATCH/DELETE /api/v1/skills/my/{id}/` | MVP | Deny | Own | Deny | `IsOwner`; editing another student's skill returns `403`. |
| `GET /api/v1/discover/` | MVP | Deny | Allow | Allow | Search & filter active verified students; excludes self & blocked users. |
| `GET /api/v1/matches/` | MVP | Deny | Allow | Deny | Ranked matches for caller (`?skill=` optional); excludes self & blocked. |

### 4.4 Exchanges & Scheduling (`exchanges`, `scheduling`)

| Method & Endpoint | Release | Guest | Student | Admin | Object / Business Rules |
| --- | --- | --- | --- | --- | --- |
| `GET /api/v1/requests/` | MVP | Deny | Participant | Deny | Filterable `?box=sent|received&status=...`; returns only caller's requests. |
| `POST /api/v1/requests/` | MVP | Deny | Allow | Deny | No self-request; no duplicate `pending` pair; not blocked. |
| `GET /api/v1/requests/{id}/` | MVP | Deny | Participant | Allow | `IsParticipant`; non-participants get `403`. |
| `PATCH /api/v1/requests/{id}/` | MVP | Deny | Participant | Deny | `accept`/`reject`: `receiver` only (`403` for sender); `cancel`: `sender` only (`403` for receiver); illegal transition returns `400`. |
| `GET/POST /api/v1/availability/` | MVP | Deny | Own | Deny | `start_time_utc < end_time_utc`; rejects overlapping slots (`400`). |
| `PATCH/DELETE /api/v1/availability/{id}/` | MVP | Deny | Own | Deny | `IsOwner`; invalidates matching cache on change. |
| `GET /api/v1/sessions/` | MVP | Deny | Participant | Allow | Lists sessions where caller is sender or receiver of parent request. |
| `POST /api/v1/sessions/` | MVP | Deny | Participant | Deny | Parent request must be `accepted`; both free in slot; no overlap (`400`). |
| `PATCH /api/v1/sessions/{id}/confirm/` | MVP | Deny | Participant | Deny | Other participant confirms proposed/rescheduled slot. |
| `PATCH /api/v1/sessions/{id}/reschedule/` | MVP | Deny | Participant | Deny | Validates new UTC slot availability & no double-booking. |
| `PATCH /api/v1/sessions/{id}/cancel/` | MVP | Deny | Participant | Deny | Allowed from `proposed`, `confirmed`, `rescheduled`. |
| `PATCH /api/v1/sessions/{id}/complete/` | MVP | Deny | Participant | Deny | Allowed from `confirmed`; unlocks post-session reviews. |

### 4.5 Reviews, Dashboard & Moderation (`reviews`, `moderation`)

| Method & Endpoint | Release | Guest | Student | Admin | Object / Business Rules |
| --- | --- | --- | --- | --- | --- |
| `POST /api/v1/reviews/` | MVP | Deny | Participant | Deny | Session must be `completed`; 1 review per `(session, reviewer)`; no self-review. |
| `GET /api/v1/reviews/` | MVP | Deny | Allow | Allow | Filterable by `?reviewee_id=`. |
| `GET /api/v1/dashboard/` | MVP | Deny | Own | Deny | Aggregated counts, recent activity, top 5 matches for caller. |
| `GET/POST /api/v1/moderation/blocks/` | MVP | Deny | Own | Allow | Block a user (`blocker != blocked`). |
| `DELETE /api/v1/moderation/blocks/{blocked_id}/` | MVP | Deny | Own | Allow | Unblock a user (`IsOwner`). |
| `POST /api/v1/moderation/reports/` | MVP | Deny | Allow | Allow | Report inappropriate user or review into `moderation_reports`. |

### 4.6 Version 2 Endpoints *(Deferred from MVP Build)*

| Method & Endpoint | Release | Guest | Student | Admin | Object / Business Rules |
| --- | --- | --- | --- | --- | --- |
| `GET /api/v1/notifications/`, `PATCH .../read/` | V2 | Deny | Own | Own | Read/mark-read own notifications. |
| `GET/POST /api/v1/messages/...` & `WS /ws/chat/{id}/` | V2 | Deny | Participant | Deny | Conversation participants only; excludes blocked pairs. |
| `GET/PATCH /api/v1/admin/reports/...` | V2 | Deny | Deny | Allow | `IsAdmin`; writes `audit_logs` row on every action. |
| `GET/PATCH /api/v1/admin/users/...` | V2 | Deny | Deny | Allow | `IsAdmin`; suspend/verify users + `audit_logs`. |
| `GET /api/v1/admin/analytics/` | V2 | Deny | Deny | Allow | `IsAdmin`; platform signups, exchanges, sessions metrics. |
