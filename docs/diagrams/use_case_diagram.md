# SkillSwap – Use-Case Diagram

**Actors:**
- **Guest (Unauthenticated Visitor):** Landing page, college-email registration, email verification, login, password reset.
- **Student (Primary Authenticated User):** Profile & onboarding, offered/wanted skills, discovery & matching, exchange requests, availability & session scheduling, reviews, dashboard, blocking & reporting, plus V2 chat & notifications.
- **Administrator:** Manage college email domains, skill categories, moderation reports, user suspensions, audit logs & V2 analytics.
- **Email Service (External System):** Delivers verification and password reset links (and V2 reminders).

## Mermaid Use-Case Overview

```mermaid
flowchart LR
    Guest["Guest Visitor"]
    Student["Verified Student"]
    Admin["Administrator"]
    EmailSys["Email Service"]

    subgraph Auth_Boundary["Module 01-02: Identity & Onboarding (MVP)"]
        UC1("UC-01 Register with College Email")
        UC2("UC-02 Verify Email & Reset Password")
        UC3("UC-03 Login / Refresh / Logout JWT")
        UC4("UC-04 Complete Onboarding & Edit Profile")
    end

    subgraph Skills_Match_Boundary["Module 03-05: Skills, Discovery & Matching (MVP)"]
        UC5("UC-05 Manage Offered & Wanted Skills")
        UC6("UC-06 Search & Filter Peers")
        UC7("UC-07 View Ranked Matches & Breakdown")
    end

    subgraph Exchange_Session_Boundary["Module 06-08: Exchanges, Sessions & Reviews (MVP)"]
        UC8("UC-08 Send / Accept / Reject / Cancel Request")
        UC9("UC-09 Set Weekly Availability Slots")
        UC10("UC-10 Propose / Confirm / Reschedule / Complete Session")
        UC11("UC-11 Submit Post-Session Rating & Review")
        UC12("UC-12 View Student Dashboard KPIs")
    end

    subgraph Safety_Admin_Boundary["Module 11-14: Safety, Admin & V2/V3 Extensions"]
        UC13("UC-13 Block User or Report Abuse")
        UC14("UC-14 Manage Categories & College Domains")
        UC15("UC-15 Triage Reports & Suspend Accounts")
        UC16("UC-16 Real-Time Chat & Notifications [V2]")
        UC17("UC-17 Platform Analytics & Audit Logs [V2]")
        UC18("UC-18 AI Matches, Video Calls & Progress [V3]")
    end

    Guest --> UC1
    Guest --> UC2
    Guest --> UC3
    UC1 --> EmailSys
    UC2 --> EmailSys

    Student --> UC3
    Student --> UC4
    Student --> UC5
    Student --> UC6
    Student --> UC7
    Student --> UC8
    Student --> UC9
    Student --> UC10
    Student --> UC11
    Student --> UC12
    Student --> UC13
    Student --> UC16
    Student --> UC18

    Admin --> UC14
    Admin --> UC15
    Admin --> UC17
```

## Use-Case Actor Mapping Summary

| ID | Use Case | Primary Actor(s) | Release |
| --- | --- | --- | --- |
| UC-01 | Register with allow-listed college email | Guest | MVP |
| UC-02 | Verify email address / reset forgotten password | Guest, Student, Email Service | MVP |
| UC-03 | Authenticate, rotate JWT, logout (blacklist refresh) | Guest, Student, Admin | MVP |
| UC-04 | Complete 4-step onboarding, edit profile & avatar | Student | MVP |
| UC-05 | Add/edit/remove offered & wanted skills | Student | MVP |
| UC-06 | Search & filter peers by skill, category, proficiency, college | Student | MVP |
| UC-07 | View ranked reciprocal & one-way matches with factor breakdown | Student | MVP |
| UC-08 | Send, accept, reject, or cancel exchange requests | Student | MVP |
| UC-09 | Configure recurring weekly UTC availability slots | Student | MVP |
| UC-10 | Propose, confirm, reschedule, cancel, or complete sessions | Student | MVP |
| UC-11 | Submit 1–5 star rating & review on completed sessions | Student | MVP |
| UC-12 | View dashboard KPIs, activity, and top 5 matches | Student | MVP |
| UC-13 | Block users or report inappropriate reviews/accounts | Student | MVP |
| UC-14 | Manage skill categories & allowed college domains | Administrator | MVP (Django Admin) / V2 (UI) |
| UC-15 | Review moderation queue & suspend/reactivate users | Administrator | MVP (Django Admin) / V2 (UI) |
| UC-16 | Real-time WebSocket chat & notification center | Student | Version 2 |
| UC-17 | View platform analytics & immutable audit logs | Administrator | Version 2 |
| UC-18 | AI recommendations, embedded video calls, progress tracking | Student | Version 3 |
