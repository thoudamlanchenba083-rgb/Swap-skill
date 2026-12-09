# SkillSwap Documentation (Phase 1 – Planning & Design)

This directory contains all Phase 1 deliverables designed to lock scope and establish the Day 0 contract before backend and frontend implementation begin.

## Contents

1. **[SRS.md](./SRS.md)** — Software Requirements Specification
   - Functional requirements for **Modules 01 to 14**
   - Non-functional requirements (performance, security, scalability, accessibility)
   - Release scope split (**MVP vs Version 2 vs Version 3**)
   - **Phase 1 Exit Criteria Traceability Matrix** (every MVP feature mapped to Table(s), Endpoint(s), and Screen(s))
2. **[ROLES_AND_PERMISSIONS.md](./ROLES_AND_PERMISSIONS.md)** — Roles & Endpoint Permission Matrix
   - Roles (`Guest`, `Student`, `Administrator`) and DRF permission classes (`IsOwner`, `IsStudent`, `IsAdmin`)
   - Complete endpoint-by-endpoint permission matrix, error format, and pagination contract
3. **[MATCHING_SPEC.md](./MATCHING_SPEC.md)** — Matching Algorithm Specification
   - Formula $M = 0.50S + 0.20A + 0.15P + 0.10C + 0.05R$
   - Normalization rules (0–100) for each factor, edge cases, and caching invalidation
   - Verified Python / UI-UX worked example (**93.5** benchmark test case)
4. **Diagrams (`./diagrams/`)**
   - [use_case_diagram.md](./diagrams/use_case_diagram.md) — Actors & Use Cases (MVP + V2/V3)
   - [er_diagram.md](./diagrams/er_diagram.md) — 16-table Entity-Relationship Diagram with constraints & indexes
   - [dfd.md](./diagrams/dfd.md) — Level 0 Context Diagram & Level 1 Data Flow Diagram
5. **Wireframes (`./wireframes/`)**
   - [README.md](./wireframes/README.md) — Design system tokens, navigation architecture, and index of all **15 pages**
   - [01_auth_and_onboarding.md](./wireframes/01_auth_and_onboarding.md) — Landing, Register, Login, Onboarding
   - [02_core_discovery_and_matching.md](./wireframes/02_core_discovery_and_matching.md) — Dashboard, Explore, My Skills, Matches
   - [03_exchanges_sessions_reviews.md](./wireframes/03_exchanges_sessions_reviews.md) — Requests, Sessions, Reviews
   - [04_profile_settings_messages_admin.md](./wireframes/04_profile_settings_messages_admin.md) — Profile, Settings, Messages (V2), Admin (V2)
