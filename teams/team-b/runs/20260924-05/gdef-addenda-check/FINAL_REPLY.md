# gdef-addenda-check — final reply

Provenance: transcribed by the Team B spawner from the final reply of `gdef-addenda-check` (relaunch workflow `wf_825ee237-9f2` (queue revisions 13-16, 2026-09-24)); report `.md` writes are blocked for subagents. The full check is `CHECK.md` (written by the checker).

All seven gdef-audit addenda (S', BA, BJ, NE, LB, CAP, E_r) hold up under an independent check. The one false statement is the audit's chord sentence that master finding GDEF-ENDPOINT-01 targets: I confirmed exactly that it is wrong, and nothing depends on it. The traps P1, P2, PB and DC reproduce exactly with my own code, and I added three new exact traps (DC', WA, TC). This is not an exclusion and gives no new bound.

My exact checker (`check_addenda.py`, stdlib Fractions, does not import `check_gdef.py`) ends with `GDEF ADDENDA CHECKS PASS` in about 20 seconds. Replay from the repository root:
`python teams/team-b/runs/20260924-05/gdef-addenda-check/check_addenda.py`
It rejected all four deliberately broken variants I ran against it. The random parts are sanity checks, not proofs.

**Verdicts**

| Item | Verdict |
|---|---|
| S' | SOUND |
| BA | SOUND. The statement is exact, but the audit's proof sketch has a gap (GAC-BA-01, below); I give a complete proof. |
| BJ | SOUND |
| NE | SOUND (point anchors only) |
| LB | SOUND |
| CAP | SOUND. It stays valid if only a certified subset of O is used. |
| E_r | SOUND. The chained sets need not be open (GAC-Er-01, below). |
| Audit sentence "chord ≥ 1 exactly when \|v\| < ℓ(w)/2" | FALSE (GDEF-ENDPOINT-01) |

**Objections**
- **GDEF-ENDPOINT-01:** for tilt t > 0 the open chord at |v| = ℓ(w)/2 has length exactly 1, because there |v| − (c−s)/2 = s(1−c) > 0 and the chord equals (w/2−|v|)/(cs) = 1.
  - With h = 1/100 (c = 9999/10001, s = 200/10001) the chord is exactly 1 at the endpoint, below 1 just beyond and above 1 just before.
  - `check_gdef` check [9] samples only i ≤ 19 and i = 21, so it never tested the one point where the claim fails.
  - Corrected wording: "For t ∈ (0, π/4] the open chord has length ≥ 1 exactly when |v| ≤ ℓ(w)/2, with length exactly 1 at |v| = ℓ(w)/2. For t = 0 this holds exactly when |v| < 1/2. In all cases |v| < ℓ(w)/2 implies length ≥ 1, the only direction the draft and Lemma 1 use."
  - Nothing downstream uses the false direction.
- **GAC-BA-01:** the audit's condition "eps smaller than the gaps of w" does not keep the chain below s. Exact instance: v_2 = 22/25 > s = 8601/10000. My replacement construction is w'_g = min(w_g, s−jε) above the target and max(w_g, s+j'ε) below it; it is verified.
- **GAC-Er-01:** BA sets at a shared index are not open. E_r only needs R^t ∩ R^t' ≠ ∅; sets whose closures merely touch still do not count.
- **GAC-DC-02 (trap DC'):** also bars mixing an anchor with a different deficit line. The only valid way to combine points and lines is converting anchors into deficits on distinct compatible lines.

**New traps**
- **WA:** at a non-true angle the combined point q lands in O, in witness C.
- **TC:** chaining through two squares that only touch puts q at the centre of disk 1 in witness C, so it would wrongly exclude an actual configuration.

**Negative control:** E1V (the exact packing at L = V, with its 7 wide squares as O, so r = 6) passes 800 grids and 800 tight quadruples.

**Reporting**
- **(a) Gain versus accepted scopes:** none numerically. WP147, EXT461, CM9, F15, RC1, H16-R3, H16W105, SI20 and scoped C14 are unchanged. The gain is that the addenda now have a non-author check and the ledger has one correction.
- **(b) Remaining gap:** certified anchors, lines or E_r chains that hold uniformly over every parameter cell of 14 narrow squares + Z1 + Z2 + D, with a complete cover. Both Z squares' bodies are required. The master still has to inspect the addenda.
- **(c) Proposed next decision:**
  - The spawner issues a versioned correction to the gdef-audit ledger (ENDPOINT-01, GAC-BA-01, GAC-Er-01, DC').
  - The master admits the addenda in the scopes above.
  - The r = 2 pilot runs only as a bounded mechanism pilot.

**What an r = 2 pilot may rely on** (addenda only after master inspection):
- **From the draft:**
  - Lemma 1 (sufficient direction only);
  - joint compatibility, one family at a time;
  - deficit and saturation with fixed jointly compatible anchors;
  - the explicit rectangles;
  - the line-deficit theorem with certified weights;
  - full-line containment of B_i;
  - the combined point at the true angle.
- **From the addenda:**
  - S';
  - BA, only after an exact per-coordinate check that a compatible selection exists;
  - BJ;
  - NE;
  - LB;
  - CAP, per orientation;
  - E_r with R^t ∩ R^t' ≠ ∅, a complete cover of [−t₁, t₁], and uniformity per cell.
- **Forbidden:**
  - the traps P1, P2, PB, DC, DC', WA and TC;
  - the reverse chord direction;
  - closure points as anchors;
  - replacing Z1 or Z2 by a disk.

The harness did not block the write, so CHECK.md is in my directory and its full text follows below.

Files are in `C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-05\gdef-addenda-check\`:
- CHECK.md
- check_addenda.py
- check_addenda.log
- checkpoint.json

---

# gdef-addenda-check: non-author check of the gdef-audit addenda

Queue task B-20260924-008 rev 2, Team B run 20260924-05, checker `gdef-addenda-check`.
I wrote neither the master draft, nor the gdef-audit, nor its addenda, nor H16W.

- Objects (all read with `git show a6562315:<path>`; SHA-256 of committed bytes):
  `teams/team-b/runs/20260924-05/gdef-audit/AUDIT.md` `1525f63d1866d217...`,
  `.../gdef-audit/check_gdef.py` `820fea854ab7d7d4...` (read, never imported or run),
  `research/master/h16w-admission-20260924/DEFICIT_SATURATION.tex` `0541c8da6d0cdefe...`.
  All three are unchanged at HEAD `70ad794f`. Background: H16W_rules.tex (CL, FLL, EN, RS+(E)).
- Own exact checker: `check_addenda.py` (stdlib, Fractions, explicit raises, fixed seeds).
  Replay from the repository root:
  `python teams/team-b/runs/20260924-05/gdef-addenda-check/check_addenda.py`,
  expected last line `GDEF ADDENDA CHECKS PASS` (about 20 s). Log `check_addenda.log`.
  Script sha256 `f4a12f2797f0e9e3...` (working copy, LF). Random parts are sanity checks, not
  proofs. Four deliberate mutants (wrong BA direction, capacity overcount, understated r on
  E1V and on witness C) were all rejected by it (scratch run, not committed).
- No external sources were used.

## Verdicts

| Item | Verdict |
|---|---|
| S' (variable anchors) | SOUND |
| BA (anchor boxes) | SOUND. The statement is exact. The audit's sufficiency sketch is incomplete as written (exact instance [5c]); a complete proof is given below. |
| BJ (bijection) | SOUND, including its consequence for one fixed point-anchor set, and its extension to box anchors |
| NE (never empty) | SOUND |
| LB (line bijection) | SOUND |
| CAP (capacity) | SOUND; also monotone under shrinking O, so a certificate may use a certified subset of O |
| E_r (combined point) | SOUND. The hypothesis "open sets with open overlap" can be relaxed to "sets with R^t ∩ R^t' ≠ ∅" (needed for BA sets at a shared index, which are not open) |
| Audit sentence "for t > 0 the chord has length >= 1 exactly when \|v\| < ell(w)/2" | FALSE in the reverse direction (GDEF-ENDPOINT-01 confirmed exactly). No downstream statement depends on it |
| Traps P1, P2, PB, DC | CONFIRMED exactly with my own code; new exact traps DC', WA, TC |

## Conventions checked

A grid is one family: TL (tight x, loose y) or LT (transpose). A label is determined by the point
because the T_k are pairwise disjoint and the B_m are pairwise disjoint. A grid has 16 distinct
points. Joint compatibility is a conjunction of pairwise, single-coordinate conditions, so
pairwise compatibility of all members is the same as joint compatibility. The following are
different: compatibility of a new point with each anchor separately (P1), and compatibility of
the whole anchor set. O is open and disjoint from every int N_i. Hence O ∩ N_i = ∅, because
N_i = cl int N_i.

## S' (variable anchors): SOUND

Statement: let R be connected. Suppose every P in R lies in some grid g_P (of either family, and
the family may depend on P) that contains r distinct points of O, all different from P. Then R
lies in one narrow interior, and cl R lies in that closed square.

Proof, re-derived:
1. By Lemma 1 (transposed for LT), each of the 16-r interiors contains a point of g_P.
2. Choosing one point per interior gives 16-r distinct points, because the interiors are
   disjoint, and none of them is in O.
3. These points and the r points of O are disjoint subsets of the 16 points of g_P, so together
   they are all of g_P.
4. P is not one of the O-points, so P is a chosen point and lies in some interior.
5. The interiors are disjoint open sets and R is connected, so R lies in one of them.

A byproduct of the proof: no P in R lies in O. I found no missing case. r = 0 and R = ∅ are
trivial, and grids from different families at different P are harmless because only P's
membership is transferred. Controls: [3], [6b], [11].

## BA (anchor boxes): SOUND, with a repaired proof of the explicit form

Setting: closed offset boxes B^a ⊆ Ω_x × Ω_y of one family, pairwise distinct labels λ_a,
Π_λa(B^a) ⊆ O. C is the set of jointly compatible selections. R_μ, for a label μ that is not
one of the λ_a, is the set of label-μ points jointly compatible with Π(c) for some c in C.

**Convexity and containment.** K = {(c,o)} is cut out by boxes, open ranges, strict linear
inequalities and linear equalities, so K is convex. R_μ is a translate of the projection of K,
so R_μ is convex. Distinct labels in a common grid give distinct points, so S' applies.

**Explicit form (per coordinate; valid because C = C_x × C_y).**
- Group the anchors by index. The group box [p_g, q_g] is the intersection of the member
  projections; an empty intersection means C = ∅.
- For a target index k that is not a group index, the set is
  (lo, hi) = (max(a_x, p_g : k_g > k), min(b_x, q_g : k_g < k)).
- Necessity: s > w_g ≥ p_g for every larger index, and s < w_g ≤ q_g for every smaller index.
- Sufficiency (my proof). Take any feasible chain w and any s in (lo, hi).
  - Groups above k, ranked j = 1, 2, ... from the nearest index: put w'_g = min(w_g, s - jε).
  - Groups below k, ranked j' = 1, 2, ... from the nearest index: put w'_g = max(w_g, s + j'ε).
  - Choose 0 < ε ≤ min((s - p_g)/j, (q_g - s)/j').
  - Then p_g ≤ w'_g ≤ q_g. The minimum or maximum of two strictly decreasing sequences is
    strictly decreasing. So w' together with the target is a jointly compatible chain.
- Nonemptiness when C ≠ ∅: take g above k and g' below k. Then p_g ≤ w_g < w_g' ≤ q_g', and
  both p_g and q_g' lie in the open range (a_x, b_x).
- At a shared index k = k_g0 the set is [p_g0, q_g0] ∩ (lo', hi'), where lo' and hi' are computed
  without g0. The same construction proves it. This set is closed on one side and is not open.

**Objection GAC-BA-01 (proof write-up only).** The audit's sketch reads: "p_g raised by steps
of size eps below s ... for eps smaller than the gaps of w". That condition alone does not keep
the chain below s.
- Exact instance [5c]: boxes [86/100, 95/100] (index 2) and [85/100, 95/100] (index 3),
  w = (94/100, 90/100), target k = 1, s = 8601/10000, ε = 3/100 < gap(w).
- The bottom-up greedy gives v_2 = 22/25 > s.
- The claim itself survives: s is feasible and the min/max construction works.

**Controls.**
- [5a] P2.
- [5b] 1206 feasible and 244 infeasible random box chains, and 33768 targets, including the exact
  endpoints and points just outside, decided exactly with a symbolic-ε chain test and then
  realised explicitly. The results agree with the formula, including 2069 shared-index cases.
- [5d] Genuine closed anchor boxes (half-width 1/100) in witness C's disks 1 and 3, at labels
  (4,3) and (4,4) with shared x-index 4: C ≠ ∅, and all 8 target sets (k = 1..4, m = 1..2) lie in
  8 distinct narrow squares.

## BJ: SOUND

Statement: if a grid contains r points of O (hence exactly r), each narrow interior contains
exactly one of its other 16-r points.

Proof: choose one point per interior. The 16-r choices are distinct and are not in O, so they
exhaust the non-O points. If an interior held two grid points, the second would also be the
choice of another interior, which is impossible because the interiors are disjoint.

**Consequence for one fixed jointly compatible point-anchor set.** Rectangles with distinct
labels lie in distinct squares. The selection rule:
- equal index: use the same offset;
- no anchor index strictly between: the intervals I_k and I_k' coincide, so choose the ordered
  pair inside them;
- an anchor index strictly between: every choice is correctly ordered, because s > s_j* > s'.

This extends to box anchors: each R_μ(c) ⊆ R_μ is nonempty by NE, and R_μ lies in a single
square. So a single anchor set (point or box) never yields an E_r chain.

Controls:
- [6]: 40968 label pairs.
- [6b]: exact on witness C and on A minus Q (each of the 14 interiors holds exactly one of the
  14 non-O points).
- [3], [11]: 2332 saturated grids on the witnesses and 195 on E1V.

## NE: SOUND

For jointly compatible point anchors and target indices k ∉ {k_a} (and m ∉ {m_a}), consider an
anchor j with k_j > k and an anchor j' with k_j' < k. Then s_j < s_j'. Also a_x < s_j' and
s_j < b_x, so max < min. Box anchors are excluded from NE (P2). Control [6]: 11285 rectangles.

## LB: SOUND

Σ_k n(x_k) = Σ_i #{k : x_k ∈ J_i} ≥ 16 - r, with each term at least 1. So equality holds iff
each open window contains exactly one entry. The scope is one tight quadruple and one
orientation. Controls: [3], [8] (two quadruples of witness C), [11] (513 E1V cases).

## CAP: SOUND

Every long chord at ξ is an open interval of length at least 1. It lies in (0,V), avoids the
slice O_ξ and the other long chords, and is connected, so it lies in one component K of
G(ξ) = (0,V) \ O_ξ. At most floor|K| such intervals fit in K.

- cap ≤ floor(V) = 4, so e = 4 - cap is a nonnegative integer.
- Shrinking O to a certified subset can only merge components, and Σ floor ≤ floor Σ. So cap
  can only rise, and the certificate stays valid when only the part of O that is certain
  throughout a parameter cell is used.
- floor(y) + floor(V - y) = 3 iff y ∈ ∪B_m. This was checked including y = j + V - 4 (sum 4)
  and y = j + 1.
- An O-chord longer than V-4 gives cap ≤ 3; longer than V-3 gives cap ≤ 2. The chord length is
  measured after clipping to (0,V). My first sanity run flagged exactly this point: an
  unclipped length is not a valid hypothesis.
- A TL point of O at label (k,m) has y ∈ B_m, so it certifies e ≥ 1 on its own line x_k. This
  is the conversion used in DC.
- Orientation: vertical lines use vertical O-chords and the windows J; horizontal lines are the
  transpose.

Controls: [7] (50775 cases), [8], [9], [11] (n ≤ cap ≤ 4 on 800 E1V quadruples, with genuinely
tilted O-squares).

## E_r: SOUND, with a relaxed overlap wording

Proof, re-derived:
1. Two sets, each inside a single interior, that share a point lie in the same interior. By
   induction on t, the whole chain lies in one int N, and the closure of the union lies in N.
2. The width cos t + sin t is strictly increasing on [0, π/4], so |θ_N| ≤ t_1, equivalently
   |tan(θ_N/2)| ≤ h1. For the exact h1: w(h1) - w1 = 48358511/20013186166580 > 0 and
   (h1+1)^2 < 2.
3. θ_N lies in some H_ν. The point q has normal coordinates P·u ∈ [α, α+1] and
   P'·u' ∈ [β, β+1], so q ∈ N. But N ∩ O = ∅.

Openness of the R^t is not used; only R^t ∩ R^t' ≠ ∅ is needed. Closure contact is NOT enough
(trap TC). Both orders (P,P') and (P',P) are valid for points of N. Requirements: the cover of
[-t_1, t_1] (or of [-h1, h1]) must be complete, q ∈ O must hold for every θ in H_ν, and for a
cell certificate everything must hold for every parameter of the cell.

## GDEF-ENDPOINT-01 (master finding): CONFIRMED; corrected wording

Take c = cos t, s = sin t, w = c + s and ℓ(w) = w - 2cs, so ℓ(w)/2 = w/2 - cs. At
|v| = ℓ(w)/2 one has |v| - (c-s)/2 = s(1-c) > 0 (the outer regime), and the chord length is
(w/2 - |v|)/(cs) = 1.

Exact check at h = tan(t/2) = 1/100 ([2a]):
- c = 9999/10001 and s = 200/10001;
- ℓ(w)/2 = 98000599/200040002 and s(1-c) = 400/100020001;
- the open chord at v = ±ℓ(w)/2, computed directly from |z·u| < 1/2, |z·u'| < 1/2, has length
  exactly 1;
- at a distance 10^-12 beyond the endpoint the length is < 1, and at 10^-12 before it is > 1.

Boundary control [2b], 15129 exact cases with signed angles and the endpoint included:
- t > 0: length ≥ 1 ⟺ |v| ≤ ℓ(w)/2;
- t = 0: length ≥ 1 ⟺ |v| < 1/2, and the chord is empty at |v| = 1/2.

Diagnosis: check_gdef [9] samples v = (ℓ/2)·i/20 for i ≤ 19 and i = 21. It never samples the
endpoint, which is the only place where the stated equivalence fails.

**Corrected wording** (for AUDIT.md "Constants" and log line [9]): "For t ∈ (0, π/4] the open
vertical chord at offset v has length ≥ 1 exactly when |v| ≤ ℓ(w)/2, with length exactly 1 at
|v| = ℓ(w)/2. For t = 0 this holds exactly when |v| < 1/2. In all cases |v| < ℓ(w)/2 implies
length ≥ 1, and this is the only direction used by the draft and by Lemma 1."

Impact:
- None on the draft (it states only the sufficient direction) or on any addendum. n(ξ), CAP, LB
  and the line theorem all use the open window J.
- Caution: n(ξ) is not the number of narrow chords of length ≥ 1 at ξ. At a window endpoint
  there can be more such chords. A closed-window count is also valid if used consistently.

## Traps re-verified with my own code

- **P1** [4] (witness C, r = 2). P = (19/5, 15/4) lies in disk 3 at label (4,4). It is compatible
  with P1 = (19/5, 14/5) (disk 1) and, separately, with P3 = (19/5, 59/20) (disk 2), both at
  label (4,3). P1 and P3 are not compatible with each other. P is in no narrow interior.
- **P2** [5a]. The naive interval for k = 1 is (9/10, 799/800), which is nonempty. The exact
  chain test finds no selection with s_2 > s_3 (C = ∅).
- **PB** [8] (witness C).
  - The vertical line 19/5 has n = cap = 2 (deficit 2). The quadruple
    (99/100, 771/400, 573/200, 19/5) has n = (4,4,4,2): total 2 = r, and LB holds.
  - The horizontal line 15/4 has n' = 3. The quadruple (99/100, 767/400, 569/200, 15/4) has
    n' = (4,4,3,3): total 2 = r, and LB holds.
  - Pooled: 2 + 1 = 3 > r for the two lines, and 4 > r for the two quadruples.
  - A TL grid through (19/5,14/5) and (19/5,15/4), and an LT grid through (37/10,11/4) and
    (37/10,92/25), each carry 2 O-points (pooled 4 > r).
- **DC** [9] (A minus Q, r = 2). P1 = (9/5, 9/5) (disk, label (2,2)) and P3 = (369/100, 37/10)
  (int Q, label (4,4)) are jointly compatible points of O. Both lines have n = cap = 3.
  "P1 + own line = r" would force P3 into a narrow square, but P3 is in O.
- **DC'** (new, same data). "P3 + deficit of line 9/5 = r" would force P1 (label (2,2), on that
  line) into a narrow square; P1 is in O.
  - So a mixed rule must also exclude the deficit lines' indices from its targets.
  - The only valid mixing is conversion to distinct compatible lines. For example, lines 9/5 and
    369/100 have e = 1 each, total 2 = r, and the compatible intervals at k = 1, 3 are exactly
    full (n = 4, no window endpoint inside).
- **WA** (new) [10]. In witness C, N = [2,3]^2 has true angle 0, and disk 1 is tangent at
  (3, 5/2). Take P = (3, 5/2 + (1-s^2)/2) and P' = (3, 5/2 - s^2/2), both in N.
  - At h = h1 and at h = 1/100, q = (3 + sc/2, 5/2) lies in disk 1.
  - At the true angle, q = (3, 5/2 - s^2/2) is not in O.
  - So a single untrue admissible angle gives no contradiction; the cover must contain the true
    angle.
- **TC** (new) [10]. In witness C, the narrow squares [2,3]^2 and [3,4]×[1,2] have disjoint
  interiors and touch only at (3,2). q((7/2,3/2), (5/2,5/2), θ = 0) = (7/2, 5/2) is the centre
  of disk 1. So chaining through touching closures would "exclude" an actual configuration.

## Negative controls

- **E1V** [11]: the exact rational packing at L = V. It has 10 narrow axis squares and 7 wide
  tilted squares, whose interiors form O (r = 6). Containment and pairwise interior-disjointness
  were re-verified exactly (separating axes).
  - Over 800 grids: Lemma 1 held, the maximum number of O-points was 6 ≤ r, and 195 saturated
    grids satisfied BJ.
  - Over 800 tight quadruples: n ≤ cap ≤ 4 and deficit ≤ 6 held, with 513 LB cases.
  - No lemma here is an exclusion, so E1V cannot be contradicted. Its role is to exercise the
    lemmas on a real tilted configuration.
- **Witnesses A, B, C and A minus Q** [3]: 2400 random grids and 2400 quadruples in both
  families. All inequalities held; BJ and LB were exercised in their saturated cases.

## Objection ledger

| ID | Object | Objection | Disposition |
|---|---|---|---|
| GDEF-ENDPOINT-01 | AUDIT.md constants; check_gdef log [9] | Reverse direction of "chord ≥ 1 iff \|v\| < ℓ(w)/2" is false for t > 0 | Confirmed exactly; corrected wording above; no dependent statement |
| GAC-BA-01 | BA sufficiency sketch | "eps < gaps of w" does not keep the chain below s | Proof repaired (min/max construction); statement unchanged |
| GAC-Er-01 | E_r hypothesis "open sets" | BA shared-index sets are not open | Relax to R^t ∩ R^t' ≠ ∅; closure contact still excluded (TC) |
| GAC-DC-02 | mixed point/line budgets | DC' refutes the rule even for a line that is not the anchor's own | Pilot must use line conversion or the point budget alone |

## Reporting (RESULT_REVIEW)

(a) **Gain versus accepted scopes.** There is no new numerical bound or exclusion. WP147 (147/32)
stays the internally accepted lower bound, and EXT461 (461300/99853 < s_17 ≤ U) stays pending
review. CM9, F15, RC1, H16-R3, H16W105, SI20, scoped C14 and the master's newest scoped admissions
are unchanged. The gain is methodological:
- the seven addenda pass a non-author check (one proof repaired, one wording relaxed);
- one false audit sentence is corrected;
- three new exact traps are available as controls.

(b) **Remaining gap.** The draft and the addenda are necessary conditions and conditional
lemmas. The missing theorem-strength part is unchanged: certified anchors, deficit lines or
E_r chains, uniform over every parameter cell of 14 narrow squares + Z1 + Z2 + D, together with
a complete cover. The method limit also stands: the square bodies of both Z are needed. The
addenda still need master inspection before any certified exclusion depends on them.

(c) **Proposed next decision.**
- The spawner issues a versioned correction to the gdef-audit ledger: ENDPOINT-01 wording,
  GAC-BA-01, GAC-Er-01 and DC'.
- The master inspects and admits S', BA, BJ, NE, LB, CAP and E_r in the scopes stated here.
- The r = 2 pilot proceeds only as a bounded mechanism pilot.

## What an r = 2 pilot may rely on (after master inspection of the addenda)

From the draft:
- Lemma 1 (sufficient chord direction only);
- joint compatibility, one family at a time;
- the Deficit-and-saturation theorem with fixed jointly compatible anchors;
- the explicit rectangles;
- the Line-deficit theorem with certified weights;
- full-line containment of B_i;
- the true-angle combined point.

From the addenda:
- S';
- BA, only after an exact C ≠ ∅ chain test per coordinate (same-index boxes intersected; closed
  sets at a shared index);
- BJ;
- NE (point anchors only);
- LB;
- CAP, per orientation, optionally on a certified subset of O;
- E_r with overlap meaning R^t ∩ R^t' ≠ ∅, a complete cover of [-t_1, t_1], and uniformity over
  each cell.

Forbidden: P1, P2, PB, DC, DC', WA, TC, the reverse chord direction, closure points as anchors,
and replacing Z1 or Z2 by a disk.
