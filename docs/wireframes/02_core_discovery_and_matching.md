# Wireframes: Pages 5–8 (Dashboard, Explore, My Skills, Matches)

---

## 5. Dashboard
- **Route:** `/dashboard` (Protected) | **Release:** MVP
- **API:** `GET /api/v1/dashboard/`

```text
+------------+----------------------------------------------------------+
| SIDEBAR    |  Welcome back, Alex                      [+ Add Skill]   |
|            +----------------------------------------------------------+
| Dashboard  |  [Offered: 3] [Wanted: 2] [Active: 2] [Completed: 5]     |
| Explore    |  [Pending Req: 1] [Avg Rating: 4.8 *]                    |
| My Skills  +----------------------------------------------------------+
| Matches    |  TOP RECOMMENDED MATCHES              [View all ->]      |
| Requests   |  +----------------------+  +----------------------+      |
| Sessions   |  | Maya Lin (93.5%)     |  | Sam Patel (84.0%)    |      |
| Reviews    |  | [Reciprocal] MIT     |  | [Reciprocal] MIT     |      |
| Profile    |  | Offers: Python       |  | Offers: Django       |      |
| Settings   |  | [View] [Request]     |  | [View] [Request]     |      |
|            +----------------------------------------------------------+
|            |  RECENT ACTIVITY                                         |
|            |  - Session with Maya confirmed for Thu 18:00             |
|            |  - Sam Patel accepted your exchange request              |
+------------+----------------------------------------------------------+
```

---

## 6. Explore
- **Route:** `/explore` (Protected) | **Release:** MVP
- **API:** `GET /api/v1/discover/?q=&category=&proficiency_min=&college=&sort=&page=`

```text
+------------+----------------------------------------------------------+
| SIDEBAR    |  Explore Campus Peers                                    |
|            |  [ Search skill or student name...            ] [Search] |
|            |  Filters: [Category v] [Min Level v] [College v] [Sort v]|
|            +----------------------------------------------------------+
|            |  +------------------------+  +------------------------+  |
|            |  | [AV] Maya Lin    4.5 * |  | [AV] Liam Chen   4.9 * |  |
|            |  | MIT - CS '27           |  | Stanford - EE '26      |  |
|            |  | Teaches: Python (5/5)  |  | Teaches: Figma (5/5)   |  |
|            |  | Wants: UI-UX           |  | Wants: React           |  |
|            |  | [View Profile][Request]|  | [View Profile][Request]|  |
|            |  +------------------------+  +------------------------+  |
|            |                  [< Prev]  Page 1 of 4  [Next >]        |
+------------+----------------------------------------------------------+
```
- **States:** Empty result card (`"No students matched these filters — Reset filters"`); skeleton cards during fetch.

---

## 7. My Skills
- **Route:** `/skills` (Protected) | **Release:** MVP
- **API:** `GET/POST/PATCH/DELETE /api/v1/skills/my/`, `GET /api/v1/skills/`

```text
+------------+----------------------------------------------------------+
| SIDEBAR    |  My Skills                               [+ Add Skill]   |
|            |  [ Skills I Offer (3) ]   [ Skills I Want to Learn (2) ] |
|            +----------------------------------------------------------+
|            |  +----------------------------------------------------+  |
|            |  | UI-UX Design   | Category: Design | Level: 4/5     |  |
|            |  | Exp: "2 years building Figma prototypes"           |  |
|            |  |                                  [Edit]  [Remove]  |  |
|            |  +----------------------------------------------------+  |
|            |  +----------------------------------------------------+  |
|            |  | Django REST    | Category: Backend | Level: 3/5    |  |
|            |  | Exp: "Built 3 university hackathon APIs"           |  |
|            |  |                                  [Edit]  [Remove]  |  |
|            |  +----------------------------------------------------+  |
+------------+----------------------------------------------------------+
```
- **Modal (`+ Add Skill`):** Select/create normalized skill, toggle `Offered` / `Wanted`, Proficiency (1–5), `teaching_experience` or `learning_objective`. Duplicate `(skill, type)` disabled/validated.

---

## 8. Matches
- **Route:** `/matches` (Protected) | **Release:** MVP
- **API:** `GET /api/v1/matches/?skill=`

```text
+------------+----------------------------------------------------------+
| SIDEBAR    |  Smart Matches                                           |
|            |  Filter by wanted skill: [ All Wanted Skills v ]         |
|            +----------------------------------------------------------+
|            |  +----------------------------------------------------+  |
|            |  | [AV] Maya Lin   [RECIPROCAL]       Score: 93.5/100 |  |
|            |  | MIT | Teaches: Python | Wants: UI-UX               |  |
|            |  | Breakdown:                                         |  |
|            |  |  S Skill 100 | A Avail 70 | P Prof 100 | C 100 | R 90|
|            |  | [========] [======   ] [========] [========] [=====]|  |
|            |  |                       [View Profile] [Send Request]|  |
|            |  +----------------------------------------------------+  |
|            |  +----------------------------------------------------+  |
|            |  | [AV] Noah Kim   [ONE-WAY]          Score: 68.0/100 |  |
|            |  | MIT | Teaches: Python | Wants: (no match)          |  |
|            |  |                       [View Profile] [Send Request]|  |
|            |  +----------------------------------------------------+  |
+------------+----------------------------------------------------------+
```
- **Notes:** `Reciprocal` matches always render first; per-factor progress bars display exact `S, A, P, C, R` scores returned by the backend.
