# CHECK — q4-sw-audit-check: non-author check of the q4-sw-audit (B-20260924-010 rev 2)

- **Checked:** `../q4-sw-audit/`, specifically its AUDIT.md (sha256 `997f62be…`) and code. This checker wrote neither the audit nor the master object.
- **Object:** `research/master/free-square-q4-20260924/`. At `origin/main` `7acccd2e` it is unchanged since `c73df17`. Byte copies are in `inputs/`, with sha256 values in `INPUTS.json`:
  - solver.py `81d4ea3d`
  - rational_poly.py `67f6bb1e`
  - controls.py `a6d46e1e`
- **Theorem pinned:** ROTATION_ARCS.tex Thm `thm:quartic` at `a0ae5580`. Its hypotheses are rational L, rational a, and fixed squares with rational centres, sides and frames. The obstacles do not need to lie in the container.
- **Evidence level:** Team B non-author check, using own stdlib code with Fractions and Q(√d), explicit raises, no `-O`, and LF line endings. This is not master acceptance.

## Verdicts

| Finding | Audit | Check |
|---|---|---|
| R1: controls.py does not stop after a cap (item 5, runner) | SOUND-WITH-REPAIR | **CONFIRMED.** The defect is genuine and the repair is correct and sufficient within a run |
| Item 3: full 8-axis OR retained, no pruning (spot-check) | SOUND | **CONFIRMED** |
| Item 4, Sturm and endpoint-root handling (spot-check) | SOUND | **CONFIRMED** |
| No duplicate general solver; oracles do not import solver.py or rational_poly.py | – | **CONFIRMED** |
| X1–X5 analytic expected answers | SOUND | **CONFIRMED**, 5/5, by own proofs below |
| Emitted witnesses and equality with the committed results | SOUND | **CONFIRMED**, 12/12 |
| N1, N2, N3, N5, N6 (not load-bearing) | notes | CONFIRMED. N6 is only an arithmetic estimate |
| N4 "committed files contain CRLF" (not load-bearing) | note | **REJECTED.** All 32 committed files contain 0 CR bytes, so the MANIFEST hashes are of LF bytes |

No finding of the audit was FALSE or INCOMPLETE. R1 is the only non-SOUND load-bearing item.

## R1 (`r1_check.py` → `R1_CHECK.json`, `r1_logs/`)

- **Method.**
  - controls.py (the committed byte string) was executed in a sandbox.
  - `subprocess.run` was replaced by a stub, so the master solver never ran.
  - The stub raises `TimeoutExpired` for one chosen case and otherwise writes that case's expected status.
  - This was done for a cap at each of the 7 controls and for a no-cap baseline, for the original file and for the audit's verbatim repair `summary['controls'][name]={'status':'inconclusive','complete':False};break`.
- **Original file.**
  - After a cap at any of the first six controls, every later case is still launched. This includes the cases with more obstacles, which GATE.md forbids.
  - For example, a cap at `orientation_lens` (2 obstacles) is followed by `E1V_missing15` (16 obstacles). A cap at `four_square_block` (1 obstacle) is followed by `isolated_quadratic`, `orientation_lens` and E1V.
  - Every call passes `timeout=60`, and the capped case is recorded as `inconclusive`, never as infeasible.
- **Repaired file.**
  - Nothing is launched after a cap, in 7 of 7 cap positions.
  - The capped case is recorded as `inconclusive`, and CONTROL_SUMMARY.json is written.
- **Scope.** The master's committed run had no cap: all 7 cases are `complete: true`. No result is affected.
- **Remark (not part of R1).** controls.py keeps no persistent record of a cap. Re-invoking it would therefore rerun a capped case, so "never rerun a capped case" stays an operator rule.

## Spot-check: item 3 (`spot_rows.py` → `SPOT_ROWS.json`, one process, hard 60 s cap, 7 s, run once)

- **Code reading.**
  - Each obstacle gets the rows −u_o, +u_o, −Ju_o, +Ju_o (fixed-owned) and u, v, −u, −v (moving-owned), all with group i.
  - `geometry_predicate` ANDs the walls and the box and ORs each group.
  - Both the endpoint test and the interior test evaluate every row at every candidate. The only skip is for pairs that are identically parallel, and the only early exit is on a feasible witness.
- **Stronger than the audit's OR probe: value identity per row.**
  - Tested on 36 random instances with 89 sectors. Frames lie in all quadrants, the sides are unequal, a ≠ 1, and boxes include points and segments.
  - At every sample, `slack_row == (1+q²)·own_gap`, where own_gap comes from the checker's own vertex-projection gap for each wall, box side and directed axis, in the solver's row order.
  - Totals: 129,240 checks, including 2,477 exact zeros and 954 endpoint samples evaluated with the rows of both adjacent sectors.
  - Each sector has at least 3 interior q and 3 affinely independent centres. For these instances this proves the row identities on every closed sector.
- **Sector breaks.** The sector breaks were taken from the real `solve()`, with `make_rows` stubbed to return no rows, and are not a transcription. They equal the checker's own zeros of n·u(θ(q)).
- **Power check.** Rows taken from a wrong sector mismatch in 3,132 of 3,132 samples.
- **Predicate.** `geometry_predicate` equals the checker's AND/OR on 7,893 slack patterns, including every single-branch pattern.

## Spot-check: item 4, Sturm and endpoint roots (`spot_kernel.py` → `SPOT_KERNEL.json`)

- **Code reading.**
  - `roots` works in this order:
    1. It takes the squarefree part.
    2. It divides out any root that lies at an endpoint.
    3. It computes a Sturm count on the open interval.
    4. If a bisection midpoint is itself a root, it returns that midpoint exactly and continues on the cofactor.
  - As a result, isolating-interval ends are never roots of `Root.p`. An end can still be a root of the original p, either because it is a caller endpoint or because it is a midpoint root returned separately. This is correct because the intervals are open.
  - `sign_at` and `cmp` use a gcd plus a Sturm count on the overlap, and exact interval Horner evaluation.
- **Tests against expected values from the checker's own construction.** The polynomials are products of linear factors, quadratic-irrational factors (√2, √79, √862) and the irreducible 8q⁴−1. The endpoints tested include 1/3, 2/7 and 215159/650128, with root multiplicities 1–3.
  - 2,394 `roots` calls, 386 of them with a root at an endpoint, yielding 2,161 roots.
  - 12,966 `sign_at` checks, of which 4,631 are zeros.
  - 5,434 `cmp` checks, including 289 equalities of the same root taken from different polynomials.
  - 5,134 `between` checks and 60 sort-and-dedup checks.
  - `count` raises at a root endpoint.
  - All pass. Three early aborts came from over-strict conditions in my own test, not from kernel errors, and were corrected.

## Independence (task 3)

- **No duplicate general solver.** own_exact.py is a SAT checker and witness parser. oracle.py contains instance-specific certificates. The row and kernel probes test master functions. None of these decides feasibility over angles or pairs.
- **No shared code in the oracles.** oracle.py imports only own_exact, and own_exact imports only `fractions` and `math`. oracle.py reads only the control inputs, never the master's results or expected list.
- **Witness re-check.** `witness_check.py` re-verifies every emitted witness with the checker's own Q(√d) code: the 4 witnesses in the committed master results and the 8 in the audit reruns, all admissible. The audit's reruns equal the committed status, witness and stats.

## Extra instances (`extras_check.py` → `EXTRAS_CHECK.json`; own proofs, exact landmarks, labelled sanity grids)

Let t = |cos(θ−β)| + |sin(θ−β)|. Then t ≥ 1, and the width of a side-a square along any unit normal is a·t.

- **X1 and X4 (strip).**
  - Every container point lies within 2√2 of c = (2,2), and 8 < 10² = (K/2)².
  - So inside [0,4]², int B± = {±u_β·(z−c) > r−10}. The set int P is open and misses int B±. Together with P = cl(int P), this gives |u_β·(z−c)| ≤ r−10 on P.
  - **X4:** a·t ≥ 1 > 999/1000, so the instance is INFEASIBLE.
  - **X1:** 2(r−10) = 3/4 = a forces t = 1, so q = s/(1+c) = 1/2, and the centre lies on the midline. Containment gives |τ| ≤ (2−21/40)·5/4 = 59/32.
- **X2.**
  - For unit squares, every branch requires n·(p₁−z) ≥ (1+t)/2 ≥ 1, where p₁−z = (9/10, 14/5−y).
  - The ±x branches, −y, −u and −Ju are impossible. The branches +y and +Ju force y ≤ 9/5.
  - For y ≥ 2, the +u branch implies 0.4c + 0.3s − 1/2 ≥ 0. But (1+q²)(0.4c+0.3s−1/2) = −(3q−1)²/10, so equality must hold, which gives q = 1/3 and y = 2.
  - The point reflection through (2,2) swaps O1 and O2, so the pose (2,2), q = 1/3 is unique.
  - At that pose the tight rows are box_left, box_right, O1(+u) and O2(−u). The only nonparallel pairs among them are FR pairs.
- **X3.** int P ⊂ (0,2)² misses the closed tiles, so P ⊂ [2/3,4/3]². Since P has side 2/3, this forces t = 1 and P equal to the hole: unique pose (1,1), q ≡ 0.
- **X5.**
  - O1 is compatible iff t ≤ 4/3. The face at x = 5/2 gives that condition. A moving-owned axis would need |n_x| ≥ 3/8 + t/2 > 1.
  - O2 is compatible iff t ≥ 4/3. Its faces need 17/32 ≥ 5/8, which fails. The −u axis gives exactly t ≥ 4/3. The ±Ju axes need 9s−25c ≥ 12 or 9c−25s ≥ 12, and both sides are at most 9.
  - Hence t = 4/3, i.e. 7q²−6q+1 = 0. Both roots are admissible, checked in Q(√2).

## Result review

- **Validity stage.** The audit's conclusions are confirmed as a non-author checked candidate.
- **Category.** Verification of an implementation, which is a proof ingredient. Recommendation: "Verifikation (Software-Audit bestätigt); keine Schranken-/Bereichsänderung." Bounds are unchanged, k=7 is untouched, and there is no gain against accepted scopes.
- **Remaining gap.** Unchanged from AUDIT.md: R1 still has to be applied, N5 (coverage) and N6 (cost at m=16, unmeasured) remain open, and there is no localisation for moving obstacles.
- **Correction.** N4 should be corrected.
- **Proposed decision.** Master may admit solver.py and rational_poly.py as the audited fixed-obstacle one-body decider once R1 is applied. The per-consumer relevance decision is still required.

## Replay (from this directory, Python 3.12 stdlib)

- `python witness_check.py` prints `WITNESS CHECK PASS`.
- `python r1_check.py` prints `R1 CHECK DONE`. It uses a stub; no solver runs.
- `python extras_check.py` prints `EXTRAS CHECK PASS`.
- `python spot_rows.py` prints `SPOT ROWS PASS`. Run it under a hard 60 s cap.
- `python spot_kernel.py` prints `SPOT KERNEL PASS`.
