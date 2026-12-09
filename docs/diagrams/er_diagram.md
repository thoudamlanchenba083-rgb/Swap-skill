# SkillSwap – Entity-Relationship Diagram (16 Tables)

All **16 core tables** are created in **Phase 2** across the 11 Django apps so every parallel track shares a stable schema from Day 0.

## Table Inventory (16 Tables)

| # | Table Name | Django App | Purpose |
| --- | --- | --- | --- |
| 1 | `users` | `accounts` | Custom user account (email login, role, verification/active flags) |
| 2 | `allowed_college_domains` | `accounts` | Institutional email domain allow-list |
| 3 | `email_verification_tokens` | `accounts` | Single-use email verification and password reset tokens |
| 4 | `student_profiles` | `profiles` | Student bio, college, avatar, preferences, cached `avg_rating` & `review_count` |
| 5 | `skill_categories` | `skills` | Admin-managed skill categories |
| 6 | `skills` | `skills` | Canonical skills with case-insensitive `normalized_name` |
| 7 | `student_skills` | `skills` | Junction table for student's `offered` / `wanted` skills + proficiency |
| 8 | `availability_slots` | `scheduling` | Weekly recurring availability windows in UTC |
| 9 | `exchange_requests` | `exchanges` | Skill exchange proposals and state machine status |
| 10 | `exchange_request_skills` | `exchanges` | Skills & teaching direction included in an exchange request |
| 11 | `sessions` | `scheduling` | Booked learning sessions tied to an `accepted` exchange request |
| 12 | `reviews` | `reviews` | Post-session ratings (1–5) and comments |
| 13 | `notifications` | `notifications` | Event notifications written from Phase 6+; surfaced in V2 |
| 14 | `user_blocks` | `moderation` | Mutual exclusion block records between two users |
| 15 | `moderation_reports` | `moderation` | Reported users and reviews queued for admin triage |
| 16 | `audit_logs` | `analytics` | Security & admin action audit trail + analytics metadata |

---

## Mermaid ER Diagram

```mermaid
erDiagram
    users ||--o| student_profiles : "has profile"
    users ||--o{ email_verification_tokens : "owns tokens"
    users ||--o{ student_skills : "lists skills"
    users ||--o{ availability_slots : "sets slots"
    users ||--o{ exchange_requests : "sends"
    users ||--o{ exchange_requests : "receives"
    users ||--o{ sessions : "proposes"
    users ||--o{ reviews : "writes"
    users ||--o{ reviews : "receives"
    users ||--o{ notifications : "receives"
    users ||--o{ notifications : "triggers"
    users ||--o{ user_blocks : "blocks"
    users ||--o{ user_blocks : "blocked_by"
    users ||--o{ moderation_reports : "reports"
    users ||--o{ moderation_reports : "reported_user"
    users ||--o{ audit_logs : "performs"

    skill_categories ||--o{ skills : "groups"
    skills ||--o{ student_skills : "referenced_in"
    skills ||--o{ exchange_request_skills : "exchanged_in"

    exchange_requests ||--|{ exchange_request_skills : "includes"
    exchange_requests ||--o{ sessions : "schedules"

    sessions ||--o{ reviews : "unlocks"
    reviews ||--o{ moderation_reports : "flagged_in"

    users {
        uuid id PK
        varchar email UK
        varchar password
        varchar role
        boolean is_verified
        boolean is_active
        boolean is_staff
        timestamptz created_at
        timestamptz updated_at
    }

    allowed_college_domains {
        uuid id PK
        varchar domain UK
        varchar college_name
        boolean is_active
        timestamptz created_at
    }

    email_verification_tokens {
        uuid id PK
        uuid user_id FK
        varchar token_hash UK
        varchar token_type
        timestamptz expires_at
        timestamptz used_at
        timestamptz created_at
    }

    student_profiles {
        uuid id PK
        uuid user_id FK, UK
        varchar full_name
        varchar college_name
        varchar department
        int graduation_year
        text bio
        varchar avatar_url
        varchar college_preference
        varchar timezone
        numeric avg_rating
        int review_count
        boolean onboarding_completed
        timestamptz created_at
        timestamptz updated_at
    }

    skill_categories {
        uuid id PK
        varchar name UK
        varchar slug UK
        text description
        boolean is_active
        timestamptz created_at
    }

    skills {
        uuid id PK
        uuid category_id FK
        varchar name
        varchar normalized_name UK
        text description
        timestamptz created_at
    }

    student_skills {
        uuid id PK
        uuid student_id FK
        uuid skill_id FK
        varchar skill_type
        smallint proficiency_level
        text teaching_experience
        text learning_objective
        timestamptz created_at
        timestamptz updated_at
    }

    availability_slots {
        uuid id PK
        uuid student_id FK
        smallint day_of_week
        time start_time_utc
        time end_time_utc
        boolean is_active
        timestamptz created_at
        timestamptz updated_at
    }

    exchange_requests {
        uuid id PK
        uuid sender_id FK
        uuid receiver_id FK
        varchar status
        text message
        timestamptz responded_at
        timestamptz created_at
        timestamptz updated_at
    }

    exchange_request_skills {
        uuid id PK
        uuid request_id FK
        uuid skill_id FK
        varchar direction
        timestamptz created_at
    }

    sessions {
        uuid id PK
        uuid exchange_request_id FK
        uuid proposer_id FK
        timestamptz start_time_utc
        int duration_minutes
        timestamptz end_time_utc
        varchar mode
        varchar meeting_link
        varchar location
        varchar status
        boolean confirmed_by_sender
        boolean confirmed_by_receiver
        timestamptz completed_at
        timestamptz created_at
        timestamptz updated_at
    }

    reviews {
        uuid id PK
        uuid session_id FK
        uuid reviewer_id FK
        uuid reviewee_id FK
        smallint rating
        text comment
        timestamptz created_at
        timestamptz updated_at
    }

    notifications {
        uuid id PK
        uuid recipient_id FK
        uuid actor_id FK
        varchar notification_type
        varchar title
        text body
        varchar reference_type
        uuid reference_id
        boolean is_read
        timestamptz read_at
        timestamptz created_at
    }

    user_blocks {
        uuid id PK
        uuid blocker_id FK
        uuid blocked_id FK
        varchar reason
        timestamptz created_at
    }

    moderation_reports {
        uuid id PK
        uuid reporter_id FK
        varchar target_type
        uuid reported_user_id FK
        uuid reported_review_id FK
        varchar reason
        text details
        varchar status
        uuid reviewed_by_id FK
        text resolution_note
        timestamptz created_at
        timestamptz resolved_at
    }

    audit_logs {
        uuid id PK
        uuid actor_id FK
        varchar action
        varchar target_type
        uuid target_id
        jsonb metadata
        inet ip_address
        timestamptz created_at
    }
```

---

## Database Constraints & Indexes (Enforced from First Migration)

### Unique Constraints
1. `users`: unique(`email`) (case-insensitive functional unique index on `LOWER(email)`).
2. `allowed_college_domains`: unique(`domain`).
3. `student_profiles`: unique(`user_id`).
4. `skills`: unique(`normalized_name`).
5. `student_skills`: unique(`student_id`, `skill_id`, `skill_type`) — prevents duplicate offered or wanted entries for the same skill.
6. `exchange_requests`: partial unique index on `(LEAST(sender_id, receiver_id), GREATEST(sender_id, receiver_id)) WHERE status = 'pending'` — prevents duplicate pending requests between the same pair in either direction.
7. `exchange_request_skills`: unique(`request_id`, `skill_id`, `direction`).
8. `reviews`: unique(`session_id`, `reviewer_id`) — enforces one review per participant per session.
9. `user_blocks`: unique(`blocker_id`, `blocked_id`).

### Check Constraints
1. `student_skills`: `skill_type IN ('offered', 'wanted')`, `proficiency_level BETWEEN 1 AND 5`.
2. `availability_slots`: `day_of_week BETWEEN 0 AND 6`, `start_time_utc < end_time_utc`.
3. `exchange_requests`: `sender_id <> receiver_id` (no self-requests), `status IN ('pending', 'accepted', 'rejected', 'cancelled')`.
4. `exchange_request_skills`: `direction IN ('sender_teaches', 'receiver_teaches')`.
5. `sessions`: `duration_minutes > 0`, `end_time_utc > start_time_utc`, `mode IN ('online', 'offline')`, `status IN ('proposed', 'confirmed', 'rescheduled', 'cancelled', 'completed')`.
6. `reviews`: `reviewer_id <> reviewee_id` (no self-review), `rating BETWEEN 1 AND 5`.
7. `user_blocks`: `blocker_id <> blocked_id`.
8. `moderation_reports`: `(target_type = 'user' AND reported_user_id IS NOT NULL) OR (target_type = 'review' AND reported_review_id IS NOT NULL)`.

### Performance Indexes
- **Foreign keys:** Explicit B-tree indexes on all FK columns (`student_id`, `skill_id`, `sender_id`, `receiver_id`, `exchange_request_id`, `session_id`, `reviewer_id`, `reviewee_id`, `recipient_id`).
- **Search & Discovery (Phase 4 `<300 ms` target):** PostgreSQL `GIN` trigram (`gin_trgm_ops`) indexes on `skills.normalized_name`, `student_profiles.full_name`, and `student_profiles.college_name`; composite index on `student_skills(skill_type, skill_id, student_id)`.
- **Scheduling & Notifications:** Composite indexes on `availability_slots(student_id, day_of_week, is_active)`, `sessions(status, start_time_utc)`, and `notifications(recipient_id, is_read, created_at DESC)`.
