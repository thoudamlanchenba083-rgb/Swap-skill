# Wireframes: Pages 10, 13, 14, 15 (Messages [V2], Profile, Settings, Admin [V2])

---

## 10. Messages *(Version 2)*
- **Route:** `/messages` (Protected) | **Release:** **Version 2** *(Excluded from MVP build)*
- **API (V2):** `WS /ws/chat/{conversation_id}/`, `GET /api/v1/messages/`

```text
+------------+-------------------+--------------------------------------+
| SIDEBAR    | CONVERSATIONS     | Maya Lin (Online)     [Block/Report] |
|            | > Maya Lin        +--------------------------------------+
|            |   Sam Patel       | Maya: Ready for Thursday's Python    |
|            |   Noah Kim        |       session?                 14:02 |
|            |                   |                                      |
|            |                   | You:  Yes! Sharing my UI deck. 14:04 |
|            |                   |                             [Read v] |
|            |                   +--------------------------------------+
|            |                   | [ Type a message...         ] [Send] |
+------------+-------------------+--------------------------------------+
```

---

## 13. Profile (Own & Public View)
- **Route:** `/profile` (Own) and `/students/:id` (Public) | **Release:** MVP
- **API:** `GET/PATCH /api/v1/profiles/me/`, `POST /api/v1/profiles/me/avatar/`, `GET /api/v1/profiles/{id}/`

```text
+------------+----------------------------------------------------------+
| SIDEBAR    |  +----------------------------------------------------+  |
|            |  | [Avatar]  Maya Lin                  4.5 * (4 rev)  |  |
|            |  |           MIT - Computer Science '27               |  |
|            |  |           [Send Exchange Request]   [Block / Report|  |
|            |  +----------------------------------------------------+  |
|            |  Bio: "ML & Python enthusiast learning product design."  |
|            +----------------------------------------------------------+
|            |  SKILLS OFFERED               |  SKILLS WANTED           |
|            |  - Python (5/5)               |  - UI-UX (Target: 3/5)   |
|            |  - SQL (4/5)                  |  - Figma (Target: 3/5)   |
|            +----------------------------------------------------------+
|            |  WEEKLY AVAILABILITY (Converted to Viewer's Local Time)  |
|            |  Tue 18:00-20:00  |  Thu 17:00-19:00  |  Sat 10:00-12:00 |
|            +----------------------------------------------------------+
|            |  RECENT REVIEWS (4)                                      |
|            |  - 5/5 * "Patient Python mentor." - Alex R.              |
+------------+----------------------------------------------------------+
```
- **Own vs Public Differences:** Own view shows `[Edit Profile]` + `[Change Avatar]` and displays private `email` & `college_preference`; Public view hides `email` & private preferences and shows `[Send Exchange Request]` and `[Block / Report]`.

---

## 14. Settings
- **Route:** `/settings` (Protected) | **Release:** MVP
- **API:** `PATCH /api/v1/profiles/me/`, `GET/POST/DELETE /api/v1/availability/`, `POST /api/v1/auth/change-password/`, `GET/DELETE /api/v1/moderation/blocks/`

```text
+------------+----------------------------------------------------------+
| SIDEBAR    |  Account Settings                                        |
|            |  [ Preferences & Availability ] [ Security ] [ Blocked ] |
|            +----------------------------------------------------------+
|            |  Timezone:           [ Asia/Kolkata                  v ] |
|            |  College Preference: (o) Same College  ( ) Any College   |
|            |                                         [Save Changes]   |
|            +----------------------------------------------------------+
|            |  WEEKLY AVAILABILITY SLOTS             [+ Add Time Slot] |
|            |  - Tuesday   | 18:00 - 20:00  [Edit] [Delete]            |
|            |  - Thursday  | 17:00 - 19:00  [Edit] [Delete]            |
|            +----------------------------------------------------------+
|            |  DANGER ZONE                                             |
|            |  [Deactivate Account]                                    |
+------------+----------------------------------------------------------+
```

---

## 15. Admin *(Version 2 UI; Django Admin in MVP)*
- **Route:** `/admin` (Protected – `IsAdmin` only) | **Release:** **Version 2 UI** *(MVP uses Django Admin `/django-admin/`)*
- **API (V2):** `GET/PATCH /api/v1/admin/reports/`, `GET/PATCH /api/v1/admin/users/`, `GET /api/v1/admin/analytics/`

```text
+------------+----------------------------------------------------------+
| ADMIN NAV  |  Platform Operations & Moderation                        |
| Overview   |  [Users: 412] [Active Exchanges: 89] [Open Reports: 3]   |
| Reports    +----------------------------------------------------------+
| Users      |  MODERATION QUEUE                                        |
| Categories |  +----------------------------------------------------+  |
| Domains    |  | Report #19 | Target: Review #88 | Reason: Spam     |  |
| Audit Log  |  | Reporter: Alex R. | Status: [OPEN]                 |  |
|            |  |             [Dismiss] [Remove Content & Warn User] |  |
|            |  +----------------------------------------------------+  |
|            |  Every admin action writes an immutable audit_logs row.  |
+------------+----------------------------------------------------------+
```
