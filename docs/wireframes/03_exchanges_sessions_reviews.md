# Wireframes: Pages 9, 11, 12 (Requests, Sessions, Reviews)

---

## 9. Requests
- **Route:** `/requests` (Protected) | **Release:** MVP
- **API:** `GET/POST /api/v1/requests/?box=received|sent`, `PATCH /api/v1/requests/{id}/`

```text
+------------+----------------------------------------------------------+
| SIDEBAR    |  Exchange Requests                                       |
|            |  [ Incoming (2) ]   [ Outgoing (1) ]   Filter: [All v]   |
|            +----------------------------------------------------------+
|            |  +----------------------------------------------------+  |
|            |  | From: Maya Lin  |  Status: [PENDING]               |  |
|            |  | Maya teaches: Python  <--->  You teach: UI-UX      |  |
|            |  | "Hey! Would love to trade Python for UI-UX help."  |  |
|            |  |                         [Decline]  [Accept]        |  |
|            |  +----------------------------------------------------+  |
|            |  +----------------------------------------------------+  |
|            |  | From: Sam Patel |  Status: [ACCEPTED]              |  |
|            |  | Sam teaches: SQL      <--->  You teach: React      |  |
|            |  |                                   [Book Session ->]|  |
|            |  +----------------------------------------------------+  |
+------------+----------------------------------------------------------+
```
- **Outgoing Tab Actions:** `Pending` requests show `[Cancel Request]`; terminal states (`Accepted`, `Rejected`, `Cancelled`) hide mutation buttons.

---

## 11. Sessions
- **Route:** `/sessions` (Protected) | **Release:** MVP
- **API:** `GET/POST /api/v1/sessions/`, `PATCH /api/v1/sessions/{id}/{confirm|reschedule|cancel|complete}/`

```text
+------------+----------------------------------------------------------+
| SIDEBAR    |  Learning Sessions          [List | Calendar] [+ Book]   |
|            |  Times shown in your local timezone: Asia/Kolkata        |
|            +----------------------------------------------------------+
|            |  UPCOMING & PROPOSED                                     |
|            |  +----------------------------------------------------+  |
|            |  | Thu, Dec 10  18:00 - 19:00  |  Status: [PROPOSED]  |  |
|            |  | With: Maya Lin (Python <-> UI-UX) | Mode: Online   |  |
|            |  | Link: https://meet.jit.si/skillswap-demo           |  |
|            |  |              [Confirm] [Reschedule] [Cancel]       |  |
|            |  +----------------------------------------------------+  |
|            |  +----------------------------------------------------+  |
|            |  | Sat, Dec 12  11:00 - 12:00  |  Status: [CONFIRMED] |  |
|            |  | With: Sam Patel | Mode: Offline (Campus Library 2B)|  |
|            |  |                 [Mark Completed] [Reschedule]      |  |
|            |  +----------------------------------------------------+  |
|            |  PAST / COMPLETED                                        |
|            |  +----------------------------------------------------+  |
|            |  | Mon, Dec 07  | With: Maya Lin | [COMPLETED]        |  |
|            |  |                                   [Leave Review ->]|  |
|            |  +----------------------------------------------------+  |
+------------+----------------------------------------------------------+
```
- **Booking / Reschedule Dialog:** Select accepted exchange request, date, UTC-converted start time, duration (30/45/60/90 min), mode (`Online` -> meeting link, `Offline` -> location). Displays inline error if double-booked or outside participant availability.

---

## 12. Reviews
- **Route:** `/reviews` (Protected) | **Release:** MVP
- **API:** `GET /api/v1/reviews/`, `POST /api/v1/reviews/`, `POST /api/v1/moderation/reports/`

```text
+------------+----------------------------------------------------------+
| SIDEBAR    |  Reviews & Reputation                                    |
|            |  Your Rating: 4.8 * (6 reviews)                          |
|            |  [ Pending to Write (1) ]  [ Received (6) ]  [ Given ] |
|            +----------------------------------------------------------+
|            |  PENDING REVIEW (Completed Session)                      |
|            |  +----------------------------------------------------+  |
|            |  | Session with Maya Lin (Dec 07 - Python/UI-UX)      |  |
|            |  | Rating: [*] [*] [*] [*] [*]  (5 / 5)               |  |
|            |  | Comment:                                           |  |
|            |  | [ Clear explanations and great practice tasks... ] |  |
|            |  |                                    [Submit Review] |  |
|            |  +----------------------------------------------------+  |
|            |  RECEIVED REVIEWS                                        |
|            |  +----------------------------------------------------+  |
|            |  | 5/5 * - From Sam Patel (Dec 02)      [Report]      |  |
|            |  | "Super structured UI critique, learned a lot!"     |  |
|            |  +----------------------------------------------------+  |
+------------+----------------------------------------------------------+
```
- **Validation:** Rating bounded `1–5`; `[Report]` opens a reason modal (`spam`, `harassment`, `inappropriate`) calling `POST /api/v1/moderation/reports/`.
