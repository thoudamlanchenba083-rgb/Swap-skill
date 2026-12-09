# SkillSwap – Matching Engine Specification

**Module:** 05 – Intelligent Matching Engine (`apps/matching/services.py`)  
**Implementation Target:** Phase 5 (with real availability integrated from `apps/scheduling` in Phase 7)

---

## 1. Overview & Formula

SkillSwap uses a deterministic, explainable weighted heuristic before introducing ML in Version 3. Given a requesting student $A$ and a candidate student $B$, the compatibility score $M(A, B) \in [0, 100]$ is:

$$M = 0.50S + 0.20A + 0.15P + 0.10C + 0.05R$$

| Factor | Symbol | Weight | Range | Primary Source |
| --- | --- | --- | --- | --- |
| Skill Compatibility | $S$ | `0.50` (50%) | `0.0 – 100.0` | `student_skills` |
| Availability Overlap | $A$ | `0.20` (20%) | `0.0 – 100.0` | `availability_slots` (`scheduling.services`) |
| Proficiency Suitability | $P$ | `0.15` (15%) | `0.0 – 100.0` | `student_skills.proficiency_level` |
| College Preference | $C$ | `0.10` (10%) | `0.0 – 100.0` | `student_profiles.college_name` & `college_preference` |
| Reputation Rating | $R$ | `0.05` (5%) | `0.0 – 100.0` | `student_profiles.avg_rating` & `review_count` |

All factor functions live as **pure Python functions** in `apps/matching/services.py` so every factor is unit-testable without database access.

---

## 2. Candidate Filtering & Exclusion Rules

Before scoring, candidates $B$ must satisfy **all** of the following:
1. **Self-exclusion:** $B.\text{id} \neq A.\text{id}$.
2. **Account validity:** $B.\text{is\_active} = \text{True}$ and $B.\text{is\_verified} = \text{True}$.
3. **Block exclusion:** Neither $A$ has blocked $B$ nor $B$ has blocked $A$ in `user_blocks`.
4. **Skill intersection:** $B$'s `offered` skills intersect $A$'s `wanted` skills (at least 1 matching skill; filtered to `?skill=` if supplied).
5. **Single optimized candidate query:** Fetch eligible candidates and prefetched skills/profiles/availability in bulk (no per-student query loops).

---

## 3. Match Classification & Ranking Order

- **Reciprocal (`reciprocal`):** $B$ offers $\ge 1$ skill that $A$ wants **AND** $A$ offers $\ge 1$ skill that $B$ wants.
- **One-way (`one_way`):** $B$ offers $\ge 1$ skill that $A$ wants, **AND** $A$ offers $0$ skills that $B$ wants.

**Sorting Priority:**
1. `match_type`: `reciprocal` always ranks before `one_way`.
2. `score` ($M$): descending (rounded to 2 decimal places; e.g., `93.5`).
3. Tie-breaker: higher `avg_rating`, then higher `review_count`, then `student_id` ascending.

---

## 4. Factor Normalization Rules (0 to 100)

### 4.1 $S$ – Skill Compatibility (Weight: `0.50`)

Let:
- $W_A$ = set of skill IDs wanted by $A$, $O_A$ = set of skill IDs offered by $A$.
- $W_B$ = set of skill IDs wanted by $B$, $O_B$ = set of skill IDs offered by $B$.

Compute directional coverage ratios:
$$\text{forward}(A, B) = \begin{cases} \frac{|W_A \cap O_B|}{|W_A|} \times 100 & \text{if } |W_A| > 0 \\ 0 & \text{otherwise} \end{cases}$$

$$\text{reverse}(A, B) = \begin{cases} \frac{|W_B \cap O_A|}{|W_B|} \times 100 & \text{if } |W_B| > 0 \\ 0 & \text{otherwise} \end{cases}$$

Then:
$$S = \frac{\text{forward}(A, B) + \text{reverse}(A, B)}{2}$$

- **Full reciprocal match** ($W_A \subseteq O_B$ and $W_B \subseteq O_A$, both non-empty): $\text{forward}=100, \text{reverse}=100 \implies S = 100.0$.
- **One-way match** ($\text{reverse}=0$): $S = 0.5 \times \text{forward}(A, B) \le 50.0$, naturally ranking below strong reciprocal matches while still surfacing helpful mentors.

### 4.2 $A$ – Availability Overlap (Weight: `0.20`)

Cross-app service contract: `scheduling.services.get_availability_overlap(student_a, student_b) -> float`.
- **Phase 5 Stub:** Returns `100.0` until Phase 7 implements real weekly slot intersection.
- **Phase 7 Real Computation:**
  Let $\text{overlap\_mins}$ be the total overlapping weekly minutes across all active `(day_of_week, start_time_utc, end_time_utc)` slots between $A$ and $B$.
  Let $m_A, m_B$ be the total weekly available minutes of $A$ and $B$ respectively.
  $$A = \begin{cases} 0.0 & \text{if } \min(m_A, m_B) = 0 \\ \min\left(100.0, \frac{\text{overlap\_mins}}{\min(m_A, m_B)} \times 100\right) & \text{otherwise} \end{cases}$$

### 4.3 $P$ – Proficiency Suitability (Weight: `0.15`)

Proficiency levels use an integer scale from `1` (Beginner) to `5` (Expert):
- On an **offered** skill, `proficiency_level` represents the teacher's mastery ($T \in \{1..5\}$).
- On a **wanted** skill, `proficiency_level` represents the learner's desired target level ($L \in \{1..5\}$; defaults to `1` if unspecified).

For each matched directed pair `(teacher_skill, learner_skill)` in $(W_A \cap O_B)$ and $(W_B \cap O_A)$:
$$p_i = \begin{cases} 100.0 & \text{if } T_i \ge L_i \\ \max\left(0.0, 100.0 - 25.0 \times (L_i - T_i)\right) & \text{if } T_i < L_i \end{cases}$$

Then $P$ is the arithmetic mean of $p_i$ across all matched teaching pairs (or `0.0` if none):
$$P = \frac{1}{k} \sum_{i=1}^{k} p_i$$

*Rationale:* A teacher meeting or exceeding the learner's stated need scores `100`; being 1 level below scores `75`, 2 below scores `50`, 3 below scores `25`, 4 below scores `0`.

### 4.4 $C$ – College Preference (Weight: `0.10`)

Each `StudentProfile` has `college_name` and `college_preference` (`any` | `same_college`):
- If `A.college_name == B.college_name` (case-insensitive normalized): **`100.0`**
- Else if `A.college_preference == "any"`: **`50.0`** *(neutral — student has no restriction)*
- Else (`A.college_preference == "same_college"` and colleges differ): **`0.0`**

### 4.5 $R$ – Rating Reputation (Weight: `0.05`)

Each `StudentProfile` stores cached `avg_rating` (`0.00–5.00`) and `review_count`:
$$R = \begin{cases} 50.0 & \text{if } B.\text{review\_count} = 0 \quad (\text{neutral default for new/unreviewed students}) \\ \min\left(100.0, \frac{B.\text{avg\_rating}}{5.0} \times 100\right) & \text{if } B.\text{review\_count} > 0 \end{cases}$$

---

## 5. Worked Benchmark Example (`93.5`)

The Phase 5 test suite requires the Python / UI-UX worked example to score **`93.5`**:

- **Student A:** Wants `Python` (target level 3), offers `UI-UX` (level 4). College: `MIT` (`same_college` preference). Weekly availability: `200` mins.
- **Student B:** Offers `Python` (level 5), wants `UI-UX` (target level 3). College: `MIT`. Weekly availability: `240` mins, overlapping `140` mins with A. Reviews: `4.5 / 5.0` (`review_count = 4`).

**Factor Calculations:**
1. **Skill Compatibility ($S$):**
   - $\text{forward}(A, B) = |\{\text{Python}\}| / |\{\text{Python}\}| \times 100 = 100.0$
   - $\text{reverse}(A, B) = |\{\text{UI-UX}\}| / |\{\text{UI-UX}\}| \times 100 = 100.0$
   - $S = (100.0 + 100.0) / 2 = \mathbf{100.0}$ (classification: `reciprocal`)
2. **Availability ($A$):**
   - $\min(200, 240) = 200$ mins; overlap = `140` mins.
   - $A = (140 / 200) \times 100 = \mathbf{70.0}$
3. **Proficiency Suitability ($P$):**
   - Python: $T=5 \ge L=3 \implies 100.0$
   - UI-UX: $T=4 \ge L=3 \implies 100.0$
   - $P = (100.0 + 100.0) / 2 = \mathbf{100.0}$
4. **College Preference ($C$):**
   - Same college (`MIT == MIT`) $\implies C = \mathbf{100.0}$
5. **Rating ($R$):**
   - `4.5 / 5.0 * 100` $\implies R = \mathbf{90.0}$

**Final Score:**
$$M = 0.50(100.0) + 0.20(70.0) + 0.15(100.0) + 0.10(100.0) + 0.05(90.0)$$
$$M = 50.0 + 14.0 + 15.0 + 10.0 + 4.5 = \mathbf{93.5}$$

---

## 6. Caching & Invalidation

- **Cache Key:** `matches:user:<user_id>:skill:<skill_filter|all>`
- **TTL:** Short-lived cache (e.g., `300 seconds` / 5 minutes).
- **Invalidation Triggers:**
  - User creates, updates, or deletes a `StudentSkill`
  - User creates, updates, or deletes an `AvailabilitySlot`
  - User updates `college_preference` on `StudentProfile`
  - User blocks or unblocks another student (`UserBlock`)
  - A review updates `avg_rating` (short TTL absorbs global shifts; candidate review writes can bump cache version or expire naturally).
