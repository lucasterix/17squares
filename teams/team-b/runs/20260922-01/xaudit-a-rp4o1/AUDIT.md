# Cross-audit xaudit-a-rp4o1 (Team B) of TEAM-A-R01-RP4O1 and TEAM-A-R01-RP4REPLAY

- Auditor: Team B worker `xaudit-a-rp4o1`, 2026-09-23. Not an author of either object.
- Producer commit audited: `dc6dba0d6b6c5929398ae0808f5cb23f92909d7e` (Team A handoff at `479b329`), read from the
  detached review worktree; no file written there. Dependency text: `research/master/reflected-probes-20260922/CHORD_CORE_THEOREM.tex`,
  byte-identical at `c91f22d4` and `dc6dba0d` (sha256 `0bb38b66d42f28b9...`).
- Inputs (sha256 of committed bytes, `git show dc6dba0d:<path> | sha256sum`, first 16 hex digits), under `teams/team-a/runs/20260922-01/`:
  `rp4-audit-adversary/O1_reflected_wall_count.md` `9c1d93e4c33d7af3`, `.../reflected_wall_count_certificate.py` `a9c79c110122012a`,
  `.../reflected_wall_count_certificate.json` `b34337e9aaa0e90c`, `.../claim.json` `c3339d7c0c3ce953`, `.../trig_kernel.py` `677bab1878a372ac`,
  `.../abstract_config_search.py` `e90ccf669d240ace`; `rp4-audit-replay/my_kernel.py` `cbf3590cff6bf20d`, `.../replay_rp.py` `8e47b49adce8432b`,
  `.../replay_rp.json` `8a500513bbfe1ad5`, `.../threshold_scan.py` `c84d393677eabece`, `.../e1_control.py` `3cac46ad50d55656`, `.../claim.json` `20198a4f7ce82095`.
- Independence disclosure: I READ Team A's O1 note, claim, certificate script, `trig_kernel.py`, `abstract_config_search.py` (row tables and
  check functions) and `my_kernel.py`/`replay_rp.py`/`threshold_scan.py`/`e1_control.py`. I imported none of them into my certificate.
  My checker `xa_o1_check.py` uses different formulas (Euler's arctan formula for pi; Taylor/Lagrange for sin/cos of 2t; widths via
  `w^2 = 1 + sin 2t` with squared comparisons, no square roots). Row constants were transcribed from the tex and machine-cross-checked
  against it. `my_kernel.py` is imported only in the probe `xa_kernel_probe.py`, as the object under test.

## Verdicts

| Object | Verdict |
|---|---|
| TEAM-A-R01-RP4O1 (Theorem O1 and its twelve C-row instances, including "all tilts <= 7.46 deg at L <= V forces at least five tilts > 5 deg") | **SOUND** |
| TEAM-A-R01-RP4REPLAY: enclosure directions and outward rounding of `my_kernel.py` on the operations used, and the derived enclosures in `replay_rp.py`/`threshold_scan.py` | **SOUND** (one cosmetic remark, R2 below) |
| thm:main / lem:chain / lem:chord, as far as O1 uses them | no defect found (re-derived below) |

## 1. TEAM-A-R01-RP4O1

### 1.1 Statement audited

V = 11689/2500. Closed unit squares, pairwise disjoint interiors, boundary contact allowed, contained in [0,L]^2 with L <= V.
Unsigned tilts are taken modulo quarter turns in [0, pi/4]. Type A means tilt <= delta; type T means delta < tilt <= beta. Chords are
open interior chords. **O1:** if (H,a,b,S,Z,E) satisfy thm:main's (eq:bounds1)-(eq:zonecond) and `max(L1,L2) < (V-3S)/2`, then no such
packing has all tilts <= beta and at most four tilts > delta. Instances: rows C1-C12 of the tex.

### 1.2 Independent re-derivation (from the tex definitions)

- **lem:chain (re-proved).** The centred axis-parallel box of side 1/w(t) lies in the square because every corner has
  |corner . n| <= (cos t + sin t)/(2w) = 1/2. Box interiors are open products, so two boxes whose open x-projections meet have disjoint
  open y-projections. The interval graph of open x-projections is perfect. Either it has a 5-clique, giving five boxes with pairwise
  disjoint y-projections, or it is 4-colourable and some colour class has at least ceil(17/4) = 5 members. Ordered disjoint open
  intervals give p_{j+1} - p_j >= (h_j + h_{j+1})/2. Container inclusion gives p_1 >= w_1/2 and p_5 <= V - w_5/2. Every inequality is non-strict.
- **lem:chord (re-proved).** At offset u >= 0 the chord of a square of tilt t in (0, pi/4] is 1/cos t for u <= (c-q)/2 and
  (w/2-u)/(cq) up to w/2. Since 2cq = w^2 - 1, and 1/c >= 1 >= H, u < l_H(w)/2 gives a chord >= H. For 0 < R < 1, u < l_R(w)/2 gives
  a chord > R. At t = 0 the chord is 1 on |u| < 1/2. Also p >= w/2 implies alpha = p - l/2 >= 0, because l <= w. The right endpoint is
  p + l/2 >= (w + l_H(w))/2 = 1 - e_H(w).
- **Step 1 (chain, pins).** If an interior chain member were type A, then V >= 2 + a + 2b > V. So positions 2-4 are T, whatever
  the end types are. The pins are p_2 >= 1 + b/2, ..., p_4 <= V - 1 - b/2, and they match (eq:pins).
- **Steps 2-3 (phase, coverage, capacities).** Choose c in W' = (max(L1,L2), min(U1,U2,(V-3S)/2)). The window is open and nonempty.
  Also choose c generic for the finitely many K_H endpoints, which is possible. Each type-A K_H has length >= S, left end in
  [0, V-1+E], and meets some q_j with 0 <= j <= 3 (c - S < 0 <= alpha; q_3 > V-1+E). The line x = q_k lies within Z of
  p_{k+1} for every admissible p_{k+1}, so the pinned T square has a chord > R there. Chords on one line are disjoint open segments in
  a segment of length V. Hence n_0 <= 4 (5H > V) and n_k <= 3 (4H + R = V, plus a strict pinned chord). Also sum n_j >= #A >= 13.
- **Step 4 (reflected pin).** No reflection is needed; this step is pure algebra. The exact identity
  V - P_1^+ = 1 + 5b/2 = P_3^- and V - P_1^- = V - 1 - b/2 = P_3^+ gives V - p_2 in [P_3^-, P_3^+]. Then pin constraint k = 3,
  P_3^+ - Z < q_3 < P_3^- + Z, gives |(V - q_3) - p_2| < Z <= l_R(w(beta))/2 <= l_R(w_2)/2. The position-2 square (type T,
  tilt <= beta) therefore has an open chord > R on x = V - q_3. At most three type-A squares have K_H containing V - q_3.
- **Step 5 (wall containment).** If alpha < q_0 = c, then q_0 < V - q_3 (from 2c + 3S < V) and V - q_3 < 1 - E (from c > L1).
  Also 1 - E <= 1 - e_H(w) <= alpha + l, because e_H is convex with e_H(1) = 0 and e_H(w(delta)) <= E. So V - q_3 lies strictly
  inside the open interval K_H. Step 6: n_0 <= 3, so 13 <= 3+3+3+3 = 12. Contradiction.

### 1.3 Attacks on the listed vulnerable steps

1. **Endpoint strictness (Step 5).** Both inequalities are strict (c > L1 and 2c + 3S < V hold strictly inside the open window). The
   bound omega >= 1 - E is non-strict but sits on the correct side. So V - q_3 is an interior point of K_H and its chord is >= H
   (lem:chord's open interval). No genericity for the reflected lattice is needed; Team A's claim that it is not used is correct.
   The right-endpoint bound uses only p >= w/2 (left wall) and convexity of e_H on [1, w(delta)], which I also derived as convexity in
   s = sin 2t on [0, sin 2 delta].
2. **Reflected pin identity.** It holds exactly: V - [P_{4-k}^-, P_{4-k}^+] = [P_k^-, P_k^+] for k = 1,2,3. `xa_o1_check.py`
   asserts the k=1 case as a Fraction equality per row. My checker also computes the O1 window directly from the constraints
   `P_1^+ - Z < V - c - 3S < P_1^- + Z`, independently of the identity; those constraints coincide with pin-3 constraints in every row.
   The same-packing concern disappears because Step 4 applies the one fixed chain's pin p_2 to a second line of the same packing.
3. **Chord > R on x = V - q_3 with thm:main's Z.** This is valid. thm:main's single Z satisfies Z <= l_R(w(beta))/2. For every T
   tilt in (delta, beta], l_R(w)/2 >= min(1, l_R(w(beta)))/2 >= Z (concavity in s; 2Z <= 1 checked). The distance is strictly < Z,
   and 0 < R < 1 holds (R = V - 4H is in [0.6756, 0.8876] on the C rows).
4. **Open supporting edges (STATUS correction 9).** Every counted chord is taken on a line strictly inside a square's open
   projection. The pinned and position-2 squares are within Z < w/2 of their centre, the A squares are within open K_H, and generic c
   keeps the q_j off all K_H endpoints. A supporting edge line gives chord 0 and is never counted. The capacity inequalities use only
   disjointness of open chords.
5. **thm:main itself** (the parts O1 uses, plus its window algebra): the identities L2 < 1-E-S < S and L2 - U2 = V + 2 + 2S - 2C < 0
   check out, and the monotone pin sequences (S >= b) check out. No defect found. O1's soundness depends only on lem:chain and
   lem:chord, which are re-proved above. It does not depend on the truth of thm:main or thm:four, only on their hypothesis list.

### 1.4 Exact certificate (own kernel, `xa_o1_check.py`)

For every C row, each thm:main hypothesis as displayed passes, including 0 <= delta < beta <= pi/4. So do the O1-specific facts
(0 < R < 1, 4H + R = V, 2Z <= 1, the pin identity), O1-extra, and the chain q0 < V-q3 < 1-E at the exact midpoint c. The directly
computed window equals `(max(L1,L2), min(U1,U2,(V-3S)/2))` exactly. Its widths equal Team A's certificate JSON and the tex's
thm:main widths, so O1-extra never binds; its slack is >= 0.039 in every row.

| Row | delta, beta (deg) | width | binding upper | O1-extra slack |
|---|---|---|---|---|
| C1 | 1/64 rad, 8.28 | 1.82707e-4 | pin 3 (=U2) | 0.1385 |
| C2 | 0.5, 8.28 | 2.65123e-4 | pin 3 | 0.1490 |
| C3 | 2, 8.27 | 4.13735e-5 | pin 3 | 0.1084 |
| C4 | 3, 8.24 | 3.10614e-4 | pin 3 | 0.0806 |
| C5 | 4, 8.21 | 3.246255e-4 | pin 3 | 0.0522 |
| C6 | 4.4, 8.20 | 1.9689e-4 | pin 3 | 0.0407 |
| C7 | 4.5, 8.14 | 1.14554e-4 | pin 3 | 0.0390 |
| C8 | 4.6, 7.99 | 1.12023e-4 | c < S (=U1) | 0.0395 |
| C9 | 4.7, 7.85 | 9.8842e-5 | c < S | 0.0399 |
| C10 | 4.8, 7.73 | 8.463e-5 | c < S | 0.0403 |
| C11 | 4.9, 7.60 | 9.1164e-5 | c < S | 0.0406 |
| C12 | 5, 7.46 | 2.2464e-5 | c < S | 0.0406 |

The binding lower bound is the coverage bound V-1+E-3S (= L1) in every row. `xa_selftest.py` confirms the kernel at exactly known
values (sin 30, 60 deg; tan 22.5 deg). It also runs a mutation test. Every displayed a, b, S, Z moved up by 10^-9, and every nonzero
E moved down by 10^-9, is REJECTED. So the checks are sharp and correctly oriented, and the tex constants are the 10^-9 roundings in
the safe direction. Bonus: all 13 F rows satisfy thm:four's hypotheses under my kernel (a fourth kernel for the replay record). Every
F row also has 2c_+ + 3S < V. Under thm:four's hypotheses the O1 argument goes through verbatim (Z_H pins give chords >= H > R; the
Z_R pin supplies Step 4), so Team A's side remark that the Q* step is redundant inside thm:four's windows is correct.

### 1.5 Numeric corollary and rounding (STATUS correction 8)

The corollary "all tilts <= 7.46 deg at L <= V forces at least five tilts > 5 deg" is row C12 with delta = 5 deg and beta = 373/50 deg,
both exact. Likewise "<= 8.14 deg forces five > 4.5 deg" is C7. No rounding occurs, so no upward-rounded bound is being claimed. The
strict "> 5 deg" is the type-T definition, and the non-strict "<= 7.46 deg" is the hypothesis. Context (float discovery, not a
certificate): FC1 already forces a tilt above about 7.4516 deg at L <= V. The C12 domain therefore only has content for maximal tilt
in (7.4516, 7.46] deg. The larger gains are C8-C11 and C6-C7 against F10-F13.

### 1.6 E1 negative control

E1 (`archive/legacy_workspace/candidate_data.json`, L = U < V) has seven squares with tan(folded tilt) >= 0.7433, which is about
36.6 deg. My kernel bounds tan(8.28 deg) <= 0.14553. So seven tilts exceed every beta (<= 8.28 deg), and E1 violates "all tilts
<= beta". It also has 7 > 4 tilts above every delta. Rotations and reflections preserve the unsigned tilt multiset. Hence E1 and all
its images lie outside every O1 domain, as they must, since E1 is an actual packing at L < V. The margin 0.74 vs 0.146 dwarfs the
10^-60 data rounding.

### 1.7 Remarks (non-blocking)

- R1: `rp4-audit-adversary/claim.json` gives `producer_commit: c91f22d4`, which is the tex's commit. The O1 files first appear at
  `dc6dba0d`, as the handoff states. The claim record should cite `dc6dba0d`.
- O1 is new with Team A. It is not in the master tex. Promotion should add it as a named theorem next to thm:four, with the
  one-line hypothesis `2c + 3S < V` and Steps 4-5 as written above.

## 2. TEAM-A-R01-RP4REPLAY: enclosure directions of `my_kernel.py`

Operations actually used: `w_enclosure` (in `replay_rp.py` and `threshold_scan.py`), `tan_enclosure` (in `e1_control.py`),
`rdown`/`rup` (`tight`), and internally `pi_enclosure`, `sqrt_enclosure` and `sincos_enclosure`.

- **sqrt_enclosure (P3):** z = isqrt(p q M^2) gives z/(qM) <= sqrt(p/q) < (z+1)/(qM). Correct, and asserted.
- **pi_enclosure (P1, P2):** the half-angle recursion is valid for 0 < t <= pi/2. The directions are right: sin(t/2)_lo uses
  cos t_hi, sin(t/2)_hi uses cos t_lo, and cos(t/2) is monotone in cos t. c_hi < 1 is preserved inductively, because 1 - r >= 1/q
  implies 1 - sqrt r > 1/(qM), so every radicand is >= 0. n sin(pi/n) < pi < n tan(pi/n) <= n s_hi / c_lo, with c_lo > 0 asserted.
  No rounding is needed beyond the sqrt enclosures.
- **sincos_enclosure (P4, P5):** the four integration bounds are correct for y >= 0. The doubling bounds are correct given
  s_lo, c_lo >= 0, which is asserted at every step; all intermediate angles are < pi/2. Every new bound is rounded with `rdown` for
  lower bounds and `rup` for upper bounds. `rdown` is floor and `rup` = -floor(-x) is ceil. Correct.
- **sin/cos/tan/w wrappers:** they use monotonicity on [0, pi/2] (sin increasing, cos decreasing) and on [0, pi/4] (w increasing),
  with the correct endpoint for each side. tan uses s_lo/c_hi and s_hi/c_lo. Correct.
- **Derived enclosures (`replay_rp.py`, `threshold_scan.py`):** a = 1/w uses 1/w_hi as the lower bound. l_t decreases for w >= 1
  when t > 1/2 (asserted). e_t is convex, so its max is at the endpoints and its lower bound is min - t d^2/8 (chord-gap bound). The
  SAFE classification (lower constant <= enclosure low end; upper constant >= enclosure high end) is correctly oriented. For F rows,
  using 2 Z_R in place of l_R(w(beta)) is conservative. threshold_scan's certified betas are rounded down and its non-certification
  thresholds are rounded up.
- **Computational corroboration (`xa_kernel_probe.py`, my kernel as reference):** the enclosures are valid at every argument
  checked. These are Team A's pi, 177 width enclosures (all 30 row/control angles, the 101-point threshold grid, 40 random angles),
  63 sin/cos points, 34 tan arguments (all E1 brackets plus random), 200 sqrt and 200 rounding cases. `replay_rp.py` and
  `reflected_wall_count_certificate.py` re-run in a temp copy of the committed bytes and give JSON identical to the committed files
  (25/25 rows PASS, 6/6 controls rejected).
- **R2 (cosmetic):** the `w_enclosure` docstring calls `x_hi <= PI_HI/4` an "exact guard". It is not exact: it admits x_hi slightly
  above pi/4, where w is decreasing. Nothing breaks. No replay angle exceeds 9 deg, and even at 45 deg the returned upper end
  satisfies hi^2 - 2 = 2.66e-30 > 0, because the elementary-bound width (about 1e-30) dwarfs the deficit (about 1e-54). Repair if
  wanted: guard with `x_hi <= PI_LO/4`, or cap the upper end by a certified sqrt(2) upper bound.
- Scope: I did not re-audit `chord_geometry_check.py`, `capacity_enum.py` or `tex_consistency_check.py` beyond noting that they use
  exact rational rotations and no trig kernel.

## Reproduction (Python 3.12 stdlib; run from this directory)

```
python xa_o1_check.py <review-worktree>/research/master/reflected-probes-20260922/CHORD_CORE_THEOREM.tex
   # expected: "tex transcription cross-check mismatches: []", C1..C12 CERTIFIED, F1..F13 True/True,
   # E1 control n_tilts_above_8.28deg 7, last lines "ALL C ROWS CERTIFIED (O1, m=4): True" and "... F ROWS ...: True"  (~15 s)
python xa_selftest.py                      # expected last line: SELFTEST PASS  (~1 min)
python xa_kernel_probe.py <dir holding my_kernel.py and e1_control.json from dc6dba0d> <that dir>/e1_control.json
   # expected: ALL_VALID_AT_USED_ARGUMENTS : True  (~1 min; use a copy of the committed bytes, e.g. via git show)
```
Outputs: `xa_o1_check.json`, `xa_kernel_probe.json`. The certificate scope is whole orientation intervals, with no angle sampling.
The probe's list of arguments is corroboration only; validity for all arguments rests on the analytic review in section 2.

## Remaining gap

O1 extends the m = 4 exclusion to the twelve C domains only. m = 5 (five T squares) is untouched: the two-grid capacities (3,3,3,3)
are exactly saturable, per Team A's REPORT (a), which I did not re-audit. Every domain with beta above the C/F thresholds is also
untouched, and so are G and the unrestricted bound 4.5625. Note that the mirror of Step 5 at the right wall (A squares on q_3 also
containing V - q_0) needs 2c + 3S > V. That is the opposite of O1's condition, so the two wall counts cannot both be used at one
phase c.
