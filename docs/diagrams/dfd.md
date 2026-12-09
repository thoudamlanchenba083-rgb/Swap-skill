# SkillSwap – Level 0 & Level 1 Data Flow Diagrams (DFD)

---

## 1. Level 0 – Context Diagram

The Level 0 DFD shows **Process 0 (SkillSwap Platform)** interacting with three external entities: **Student**, **Administrator**, and **Email Service**.

```mermaid
flowchart LR
    Student["Student"]
    Admin["Administrator"]
    Email["Email Service (SMTP / Console)"]
    P0(("0.0 SkillSwap Platform"))

    Student -->|"Registration, Profile, Skills, Availability"| P0
    Student -->|"Search Queries, Match Requests, Session Actions, Reviews, Reports"| P0
    P0 -->|"JWT Tokens, Ranked Matches, Discovery Results, Sessions, Dashboard KPIs"| Student

    Admin -->|"College Domains, Skill Categories, Report Resolutions, User Suspensions"| P0
    P0 -->|"Moderation Queue, Audit Trail, Analytics [V2]"| Admin

    P0 -->|"Verification Links, Password Resets, Reminders [V2]"| Email
    Email -->|"Delivery Status"| P0
```

---

## 2. Level 1 – System Decomposition

The Level 1 DFD breaks Process 0 into seven functional sub-processes mapped to the 16 data stores (`D1–D16`).

```mermaid
flowchart TB
    Student["Student"]
    Admin["Administrator"]
    Email["Email Service"]

    P1(("1.0 Auth & Profile Management"))
    P2(("2.0 Skill Catalogue & Discovery"))
    P3(("3.0 Matching Engine"))
    P4(("4.0 Exchange Workflow"))
    P5(("5.0 Availability & Scheduling"))
    P6(("6.0 Reviews & Dashboard"))
    P7(("7.0 Moderation & Notifications"))

    D1[("D1-D4: users, domains, tokens, student_profiles")]
    D2[("D5-D7: categories, skills, student_skills")]
    D3[("D8: availability_slots")]
    D4[("D9-D11: exchange_requests, request_skills, sessions")]
    D5[("D12: reviews")]
    D6[("D13-D16: notifications, blocks, reports, audit_logs")]

    Student -->|"Credentials, Profile, Avatar"| P1
    P1 -->|"Verification / Reset Email"| Email
    P1 <-->|"Read / Write User & Profile"| D1
    P1 -->|"JWT & Profile Payload"| Student

    Student -->|"Offered/Wanted Skills, Search & Filters"| P2
    Admin -->|"Manage Categories"| P2
    P2 <-->|"Skill CRUD & Trigram Query"| D2
    P2 -->|"Read Profiles & Blocks"| D1
    P2 -->|"Exclude Blocked Users"| D6
    P2 -->|"Paginated Discovery Results"| Student

    Student -->|"Match Request (?skill=)"| P3
    P3 -->|"Read Wanted/Offered Skills"| D2
    P3 -->|"Read Availability Overlap"| D3
    P3 -->|"Read College & Avg Rating"| D1
    P3 -->|"Exclude Blocked Users"| D6
    P3 -->|"Ranked Matches + Breakdown"| Student

    Student -->|"Create / Accept / Reject / Cancel"| P4
    P4 <-->|"Atomic State Transition"| D4
    P4 -->|"Insert Notification Row"| D6
    P4 -->|"Updated Request Status"| Student

    Student -->|"Weekly Slots, Book / Confirm / Complete"| P5
    P5 <-->|"Validate Overlap & Save Slots"| D3
    P5 <-->|"Verify Accepted Request & No Double-Book"| D4
    P5 -->|"Insert Session Notification"| D6
    P5 -->|"Session Schedule (UTC)"| Student

    Student -->|"Submit Rating & Request Dashboard"| P6
    P6 -->|"Verify Completed Session"| D4
    P6 <-->|"Save Review"| D5
    P6 -->|"Update avg_rating & review_count"| D1
    P6 -->|"Fetch Top Matches"| P3
    P6 -->|"Dashboard KPIs & Reviews"| Student

    Student -->|"Block User / Report Abuse"| P7
    Admin -->|"Triage Reports & Suspend"| P7
    P7 <-->|"Store Blocks, Reports, Audit"| D6
    P7 -->|"Deactivate / Flag Account"| D1
```

---

## 3. Data Store Mapping Reference

| Store Group | Tables Covered | Primary Owners |
| --- | --- | --- |
| `D1–D4` | `users`, `allowed_college_domains`, `email_verification_tokens`, `student_profiles` | Track 1 (`accounts`, `profiles`) |
| `D5–D7` | `skill_categories`, `skills`, `student_skills` | Track 2 (`skills`, `discovery`) |
| `D8` | `availability_slots` | Track 3 (`scheduling`) |
| `D9–D11` | `exchange_requests`, `exchange_request_skills`, `sessions` | Track 3 (`exchanges`, `scheduling`) |
| `D12` | `reviews` | Track 4 (`reviews`) |
| `D13–D16` | `notifications`, `user_blocks`, `moderation_reports`, `audit_logs` | Tracks 1 & 4 (`moderation`, `notifications`, `analytics`) |
