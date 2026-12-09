# Wireframes: Pages 1–4 (Landing, Register, Login, Onboarding)

---

## 1. Landing Page
- **Route:** `/` (Public) | **Release:** MVP

```text
+-----------------------------------------------------------------------+
| [SkillSwap Logo]              How it Works | Features | [Login] [Join]|
+-----------------------------------------------------------------------+
|                                                                       |
|  Exchange Skills with Verified Peers on Campus.                       |
|  Teach what you know. Learn what you need. Zero fees.                 |
|  [ Get Started with College Email ]   [ Browse How Matching Works ]   |
|                                                                       |
|  +-----------------------------------------------------------------+  |
|  | [Glass Preview Card]  93.5% Match - Reciprocal                  |  |
|  | You teach: UI-UX  <--->  Peer teaches: Python                   |  |
|  +-----------------------------------------------------------------+  |
+-----------------------------------------------------------------------+
|  3-Step Value Grid: [1. List Skills] [2. Get Matched] [3. Meet & Learn]|
+-----------------------------------------------------------------------+
|  Footer: About | Privacy | Terms | College Domains                    |
+-----------------------------------------------------------------------+
```
- **Responsive:** Hero stacks vertically on `375px`; preview card scales full-width.

---

## 2. Register Page
- **Route:** `/register` (Public) | **Release:** MVP
- **API:** `POST /api/v1/auth/register/` (plus `/verify-email/` result banner/route)

```text
+-----------------------------------------------+
|  [SkillSwap]                                  |
|  Create your student account                  |
|                                               |
|  Full Name                                    |
|  [ Alex Rivera                              ] |
|  College Email (validated against allow-list) |
|  [ alex.rivera@mit.edu                      ] |
|  Password                                     |
|  [ ******************                       ] |
|  Confirm Password                             |
|  [ ******************                       ] |
|                                               |
|  [ Create Account ]                           |
|  Already registered? Sign in                  |
+-----------------------------------------------+
```
- **States:** Inline error if domain not allow-listed (`400`); success state shows `"Check your college inbox to verify your email"`; verification landing view (`/verify-email?token=...`) displays Verified / Expired Link states.

---

## 3. Login Page
- **Route:** `/login` (Public) | **Release:** MVP
- **API:** `POST /api/v1/auth/login/`, `POST /api/v1/auth/password-reset/`

```text
+-----------------------------------------------+
|  [SkillSwap]                                  |
|  Welcome back                                 |
|                                               |
|  College Email                                |
|  [ alex.rivera@mit.edu                      ] |
|  Password                                     |
|  [ ******************                       ] |
|                        [Forgot password?]     |
|                                               |
|  [ Sign In ]                                  |
|  New to SkillSwap? Create an account          |
+-----------------------------------------------+
```
- **States:** Invalid credentials alert; unverified email prompt with resend option; Forgot Password modal/sub-view triggers `POST /auth/password-reset/`.

---

## 4. Onboarding Wizard
- **Route:** `/onboarding` (Protected; forced/prompted when `onboarding_completed == false`) | **Release:** MVP
- **API:** `PATCH /api/v1/profiles/me/`, `POST /api/v1/skills/my/`, `POST /api/v1/availability/`

```text
+-----------------------------------------------------------------------+
| Step [1 Profile] -> [2 Teach] -> [3 Learn] -> [4 Availability]        |
| Progress: [=========>....................] 25%                        |
+-----------------------------------------------------------------------+
|  Tell peers about yourself                                            |
|                                                                       |
|  [Avatar Upload]   College Name: [ MIT                        ]       |
|                    Department:   [ Computer Science           ]       |
|                    Grad Year:    [ 2027                       ]       |
|                    Timezone:     [ Asia/Kolkata (auto-detect) ]       |
|  Bio:                                                                 |
|  [ Interested in backend systems and product design...        ]       |
|                                                                       |
|  [ Skip for now ]                                    [ Save & Next ->]|
+-----------------------------------------------------------------------+
```
- **Steps 2 & 3:** Typeahead search against `GET /api/v1/skills/`, proficiency slider/selector (1–5), `teaching_experience` (Step 2) or `learning_objective` (Step 3).
- **Step 4:** Weekly grid to add `availability_slots` (`day_of_week`, local start/end converted to UTC) and sets `onboarding_completed = true` on Finish.
