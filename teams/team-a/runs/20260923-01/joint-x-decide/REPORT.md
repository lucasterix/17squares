# Claim or experiment — joint-x-decide (family A-JX)

- Claim ID / approach family: **TEAM-A-R02-JX** (candidate) / A-JX joint budgets plus full-square insets.
  Secondary (reported, not assigned): **TEAM-A-R02-JX-R** (same LP with family C's classical components, no STRUCT;
  same conclusion from audited inputs plus SC1 for 920 slivers in `F > D`) — see "R-mode", `claim_R.json`.
- Producer and immutable base commit: Team A worker `joint-x-decide`, run 20260923-01; inputs read at `70ac1e4`
  (verified unchanged in the worktree). Output not yet committed (the spawner commits).
- Status: **candidate, exact-replayed** (verifier by the same worker on a different code path; NOT independently audited).
- Exact domain and quantifiers: all admissible packings of seventeen unit squares in `[0,L]^2`, `L <= V = 11689/2500`
  (container enlarged to `V`), unrestricted rotations, interiors pairwise disjoint, boundary contact allowed, with at
  least fifteen squares of unsigned tilt `<= 1/64` rad (the fifteen-core class). Both regimes `F <= D` and `F > D`.
- Exact statement (CONDITIONAL on TEAM-A-R01-STRUCT, Lemma W1-W5): **no packing of the fifteen-core class exists at
  `L <= V`.** Equivalently: every admissible packing with `L <= V` has at least three squares of unsigned tilt `> 1/64`.
  Proof = JX.md (type reduction, component bounds from W, LP rows with proofs of direction) + a complete certified tiling
  of the whole tilt domain for all 36 classes (20,844 leaf box pairs (128 of them empty-box leaves in SW), 755,924 Farkas leaves), re-checked by `jx_verify.py`.
- Dependencies (named): audited — TKPG (cor:packing, lem:gaps with repair, cor:pin), TA1 typing (cor:unique /
  thm:twoparameter proof), family C's `R` derivability (xaudit-C §1), type reduction T1 (xaudit-C C-T).
  Candidate — **TEAM-A-R01-STRUCT W1-W5** (re-derived in JX.md §1; every X-mode result is CONDITIONAL on it).
  NOT used: SC1 (no `F <= D` filter in X-mode), RP3, RP4, MP6, MP7, TEAM-A-R01-RP4O1, Corollary K, STRUCT's Prop G case list.
  Disclosed code import: the float/exact simplex routines in `jx_lp.py` are adapted from run-01
  `joint-budget-relaxation/joint_lp.py` (same team); everything else is new; `jx_verify.py` imports nothing from `jx_lp.py`.

## Proof or certified construction

Full text: `JX.md`. Chain (direction always "actual packing ⟹ condition"):

1. Class structure (audited): after transposition the missing row `r` is constant; each remaining square `Q_j` has its
   fat interval `A_j` meeting exactly one band `C_{k_j}` with `kappa = k_j` there, and `A'_j ⊂ [rs, (r+1)s+d]` (TA1).
2. Type list (JX §3.1-3.3): `{kappa = k_j}` is an initial segment, a final segment or all of `I` (T1); boundary columns
   force constant `kappa` (own proof: `(w+f)/2 >= 1 > s`); hence 9 column types (C0, C1c, C2c, C3, C1i, C1f, C2i, C2f,
   SW) x `r in {0,1,2,3}` = 36 classes. Corollary K is not needed (skips do not change the cores used).
3. Components (JX §3.4, from W1-W4, W5): e.g. `A_j ⊂ [s + iota, 2s + d - iota - delta_0]` for C1c, `[s + iota, s + b]`
   for C1i (`b` = jump phase), rows `[E_L(r), E_R(r)]`; each end has an adjacent open part of `X_4` (resp. `Y_4`) on
   whose lines four near-axis chords `>= 1` force the windows and the budget `gamma` (Theorem X(1),(3),(4)).
4. Proposition G re-derived (JX §2): two cases, `kappa(s^-) >= k` gives `X_4 ⊇ (ks, ks + iota + (k-1)delta_0)`,
   `kappa(s^-) <= k-1` gives `X_4 ⊇ (ks + d - iota - (3-k)delta_0, ks + d)`; no case list, no Corollary K. No failing
   case found; `jx_propG.py`: 8775 + 374 exact consistency checks per scale, 0 failures.
5. LP relaxation (JX §4): container, fat containment, per crossed component end a window disjunction (`np` or window
   `m in 0..4`), poke sums at shared ends, 8-way separating-axis disjunction; conservative linearisation on tilt boxes
   (own enclosures; `w` is unimodal — corrects the inherited `w_lo` bug). Each row is proved implied by the packing.
6. Certificates (JX §4.4-4.5): per box pair a complete case tree with Farkas multipliers at every leaf. The verifier
   re-derives all rows with its own interval code and checks `min over box and coefficient intervals of sum_j c_j delta_j
   > (sum_i y_i R_i).hi` (no linearisation trusted), completeness of every split, the active-row discipline, and quadtree
   coverage of every initial cell pair (symmetric classes: `key1 <= key2`; the mirror is the relabelled packing).

## Reproduction

From this directory, `/opt/homebrew/bin/python3` (3.14, standard library), no network.

| command | output | expected |
|---|---|---|
| `python3 jx_controls.py` | `controls.json` | `ALL CONTROLS REJECTED BY R AND X: True` |
| `python3 jx_e1.py` | `e1_control.json` | `E1 OUTSIDE the fifteen-core class` |
| `python3 jx_propG.py` | `propG_check.json` | `PROPG PASS` |
| `python3 jx_selftest.py 400` | `selftest.json` (log `selftest.log`) | `SELFTEST PASS` |
| `python3 jx_tile.py --classes all --noF --N 8 --depth 6 --procs 4 --out certs` | `certs/*.jsonl.gz` (12 MB), `certs/tiling_summary.json` | 36 lines, all `open=0` (~50 min, 4 loaded cores; log `tile_X.log`) |
| `python3 jx_verify.py certs --mode X` | `certs/verify_X.json` (log `verify_X.log`) | 36 lines `OK`, `VERIFY PASS` (~25 min) |
| `python3 jx_tile.py --classes all --mode R --noF --N 8 --depth 6 --procs 3 --out certs_R` | `certs_R/` (log `tile_R.log`) | see R-mode |
| `python3 jx_verify.py certs_R --mode R --sc1` | `certs_R/verify_R.json` | see R-mode |
| `python3 jx_tile.py --classes all --scale alt --noF --N 8 --depth 6 --procs 2 --out certs_alt` | `certs_alt/` (log `tile_alt.log`) | see "Scale s'" |

Scope: CONTINUUM coverage of the tilt domain (boxes, not samples) for the stated LP relaxation; exact rational
arithmetic for every inequality; floats only inside the simplex that proposes multipliers, every multiplier set
re-checked exactly (in `jx_lp.lp` and again in `jx_verify.farkas_ok`). Enclosure directions: JX §4.1 and §4.3. The
certificate files are deterministic up to the timing field `secs` (checked on C0:r0); `verify_*.json` records a canonical
SHA-256 per class (records without `secs`, sorted keys).

X-mode result (`certs/verify_X.json`): all 36 classes `OK`, coverage fraction 1.0 (136 initial cell pairs per symmetric
class, 256 for SW), 0 open, 0 outF. Leaf box pairs: C0/C3 at r0,r3: 469; C0/C3 at r1,r2 and C1c/C2c at r0,r3: 1069;
C1c/C2c at r1,r2: 1546; C1i, C1f, C2i, C2f: 136 each; SW r0,r3: 304; SW r1,r2: 724 (the exact x/y reflection
symmetry of the counts was not used). Smallest normalised Farkas slack per class `(lhs - rhs)/sum y`: from `2.7e-6`
(C0/C1c/C2c/C3, interior rows) to `5.5e-3` (C1f r0); this is a property of the multipliers, not a geometric margin;
every leaf is an exact strict inequality. No box was ever LP-feasible at depth 6, so no R∧X witness candidate arose
(task 4's witness branch was never triggered).

## Adversarial checks

- Negative controls with the own exact evaluator `jx_geom.evaluate_RX` (full R∧X: container, SAT, Corollary K atoms,
  W4 feasibility, `X_4` windows+sums, `X_3` sums `<= gamma+1`, `Y_4` windows+sums, row-`r` sum): PAIR-WITNESS, N1, the
  s' witness (at s') and NCORE_r1 are all rejected; STRUCT §4 margins reproduced exactly (Log).
- E1 (actual packing at `U < V`): 10 near-axis squares, outside the class; nothing here excludes it.
- LP soundness (`jx_selftest.py`): (1) the s' witness (exact `R` witness, untyped: fat interval in the gap
  `[3s', 3s'+d']`) satisfies every row of the R-mode LP and that LP is feasible; (2) PAIR-WITNESS violates exactly one
  R-mode row, `psum:B` (its only violated `R` atom is the row-`C_2` sum at `y -> 3s`); (3) randomised exact-premise test
  of every row group (400 single-square, 10,630 poke-sum, 1,016 separation configurations; all window options hit):
  0 failures; (4) positive control: with a larger container (`V' = 4.8`, `s = 0.98`) the same typed LP is feasible at
  many point tilts (not vacuous; feasibility thins out as `V' -> 4.7`); (5) the VERIFIER's own rows against exact
  geometry (exact rows hold on premise-satisfying configurations; exact coefficients lie inside its intervals): 0 failures.
- The verifier is a second implementation and a different check, by the same worker: arithmetic/implementation
  evidence, not an independent analytic audit. A non-author adversary is required (stage 2).
- Vulnerable steps: (a) component table JX §3.4 (Pin step, adjacency intervals); (b) the window row at a component end
  (limit of chords from the adjacent full set; two-edge chord formula needs `p <= gamma K < min(a,c)`); (c) poke sums
  with a non-positive poke; (d) enclosures near 45 degrees (`w_hi = 141421357/10^8` when `m1 > 0.4142`); (e) the mirror
  argument for symmetric classes and `MMAX = 0.41422 > sqrt2 - 1`; (f) TA1 typing (audited; the result stands on it);
  (g) STRUCT W2 (separating axis) and W4(i) (order of row-`r` cores = order of probe indices).

## R-mode (secondary result TEAM-A-R02-JX-R, not assigned; overlaps with `joint-lp-decide`)

Same LP and verifier with family C's classical components (`iota = delta_0 = 0`, JX §3.5): uses only the audited chain
(TKPG, TA1, family C's `R`, T1) and NOT STRUCT; `claim_R.json`.
Result (`jx_tile.py ... --mode R --out certs_R`, log `tile_R.log`; `jx_verify.py certs_R --mode R --sc1` -> `VERIFY PASS`,
`certs_R/verify_R.json`, log `verify_R.log`): 36/36 classes complete; 60,358 LP-infeasible leaf pairs (128 empty-box),
2,494,612 Farkas leaves; 920 LP-open leaves (230 in each of C1c r1, C1c r2, C2c r1, C2c r2), every one lying ENTIRELY in
`F > D` (checked exactly by the verifier), hence covered by SC1 (audited). Refining the C1c r1 open leaves to depth 9
leaves 420 open, all with one square at `m <= 2e-4` (a 16th near-axis square; the poke-sum rows degenerate as `K -> 0`),
so SC1 is genuinely used there. Min normalised Farkas slack `1.8e-9` (exact strict inequalities regardless).
Statement if audited: the fifteen-core class is empty at `L <= V` from audited inputs only (TKPG, TA1, R, T1, SC1).
This is much stronger than the assignment's conditional statement; it needs its own non-author audit and should be
cross-checked against `joint-lp-decide` (independent implementation of the same relaxation).

## Scale s' (`s' = 12303/12500`, BRIEF task 5)

X-mode tiling at `s'` with the same 36 typed classes. Under STRUCT this class list is complete at `s'` too (Prop G'
remark: gap components of `[0,V] \ X_4` have length `<= d' - iota' < sqrt2 - gamma`), although family C's `R` has an
exact UNTYPED witness at `s'`. Result (COMPUTED_RIGOROUS for the LP, CONDITIONAL on STRUCT for the class list):
all 36 classes closed, 20,844 leaf box pairs (128 empty-box), 756,004 Farkas leaves, 0 open, `jx_verify.py certs_alt --mode X --scale
12303/12500` -> `VERIFY PASS` (log `verify_alt.log`, `certs_alt/verify_X.json`). Honest reading: `R ∧ X` (typed LP) is
INFEASIBLE at `s'` as well; the X mechanism does not need `gamma + d < sqrt2`. This is consistent: `s` and `s'` are two
admissible core sides for the same class, so both computations prove the same (conditional) statement;
the s' control of the LP machinery is therefore the R-mode acceptance of the exact s' witness (Adversarial checks (1)),
not an `R ∧ X` feasibility at `s'`.

## Coverage gained and exact remaining gap

- **Conditional (on TEAM-A-R01-STRUCT W1-W5):** the whole fifteen-core class is empty at `L <= V`, in both regimes
  (`F <= D`, the target of the brief, and `F > D`, where it re-proves SC1's conclusion by a different mechanism).
  Consequence: every admissible packing with `L <= V` has at least three squares of unsigned tilt `> 1/64` (M1 had two).
- New mechanism (not a renamed optimisation): the TYPED decision problem. The `eps = sqrt2 - gamma - d` barrier of
  family C and core-row-geometry is a property of excess minimisation over UNTYPED configurations (fat interval in a gap
  or across two bands), which the exact type reduction removes before any LP is solved; inside the typed classes the
  infeasibility is macroscopic (depth <= 6 boxes, width `MMAX/512`, suffice). STRUCT's insets shrink every component by
  `iota`-scale amounts and remove the LP-open slivers that R-mode leaves in `F > D` (see R-mode).
- What still separates this from G: every packing with at most fourteen squares of tilt `<= 1/64` (at least three
  tilts `> 1/64`), which includes E1 (ten near-axis squares, `U < V`); the unrestricted lower bound `L >= U` there is
  untouched. The final Lean objective is untouched.
- **Without STRUCT (R-mode, TEAM-A-R02-JX-R):** the same conclusion from audited inputs only (TKPG, TA1, R, T1) plus
  SC1 for 920 LP-open slivers in `F > D`; all 36 classes verified. If this survives a non-author audit, the fifteen-core
  class is closed independently of STRUCT, and the X-mode result becomes a second, STRUCT-based proof.
- Reopening/blocking criteria: if the STRUCT adversary refutes W2, W3, W4(i)/(ii) or W5 as used in JX §1, the X-mode
  claim falls back to the R-mode result; if a non-author audit finds a row of JX §4.2 not implied by the packing, the
  certificates of both modes are void and must be regenerated without that row (the drivers are deterministic).
- Proposed registry note (spawner's decision): family A-JX "complete certified tiling, CONDITIONAL on STRUCT; stage-2
  adversary required"; the premise of PLAN.md that A-JX/A-JOINT face an `eps` barrier is not borne out for the typed LP.

## Log

- [start] Read WORKER_RULES, AGENTS, PROBLEM, STATUS, PROTOCOL, claims.json, templates, PLAN, FAMILIES,
  OBJECTION_LEDGER, BRIEF. Inputs verified unchanged since 70ac1e4 (`git diff --stat 70ac1e4 HEAD` empty on
  structural-alternative/, joint-budget-relaxation/, core-row-geometry/). Read STRUCT.md, family-C REPORT §1-8,
  xaudit-family-C REPORT, TOKEN_STRUCTURE.tex (cor:packing, lem:gaps, cor:pin, thm:anisotropic, cor:unique,
  thm:twoparameter), CORE_ROW.md, joint_lp.py / myR.py (run-01, same team; copied and modified with disclosure).
- [plan] (1) jx_geom.py: exact W3/W4/W5 bounds, X_3, X_4, Y_4 for (r, kappa), exact R∧X evaluator; (2) own proof of
  Prop G (JX.md); (3) class list with component bounds (9 column types x 4 rows); (4) jx_lp.py LP relaxation over
  tilt boxes + branch tree with Farkas leaves; (5) jx_verify.py independent interval-Farkas verifier; (6) tiling driver.
- [bug noticed in inherited code, disclosed] joint_lp.py `Tilt` uses `w_lo = w(m0)`; w(m) is unimodal with maximum at
  m = sqrt2-1 < MMAX, so on a box [m0, MMAX] with m0 near sqrt2-1 the minimum is w(MMAX) < w(m0) (deficits ~9e-11 vs
  ~6e-13). My code uses w_lo = min(w(m0), w(m1)) (endpoint minimum of a unimodal function).
- [controls, COMPUTED_RIGOROUS] `jx_geom.py` (own exact R∧X evaluator) + `jx_controls.py` -> `controls.json`: PAIR-WITNESS,
  N1, the s' witness (at s') and NCORE_r1 are all REJECTED by R∧X. STRUCT §4 margins reproduced exactly:
  |A_j ∩ X_4| = 47563/6728000 (PAIR-WITNESS), 306160099/38809000000 (N1 Q2), 5179048971/659181620000 (s' Q2);
  NCORE_r1 |A_1 ∩ X_4| = 25519182071/2109381184000. R-only regressions reproduced: PAIR-WITNESS fails exactly one R atom
  (5157563/8400000), N1 four R atoms (max 611393793/13524936500000), s' witness passes R.
- [E1, COMPUTED_RIGOROUS] `jx_e1.py`: E1 has exactly 10 squares of tilt <= 1/64 (indices 1,2,6,9,10,11,12,14,15,16); 7 are
  certified above (x/(1-x^2/2) bound). E1 is OUTSIDE the fifteen-core class; nothing here can exclude it.
- [Prop G, PROVED conditional on W1-W4] own two-case proof (JX.md §2), uses neither Cor K nor STRUCT's case list.
- [type list] 9 column types x 4 rows; Cor K is NOT needed for the type list (JX.md §3).
- [LP] `jx_lp.py`: typed LP relaxation over tilt boxes, branch tree with Farkas leaves. Prototype: coarse boxes suffice.
- [SURPRISE, to be scrutinised] the same LP with family C's classical components (R-mode, no STRUCT) also closes the
  tested classes on coarse boxes, with and without the F <= D filter. Reason (analysis in JX.md §7): the eps barrier
  concerns UNTYPED near-misses (fat interval in a gap), which the exact type reduction (f >= sqrt2 - gamma > d) removes
  before any LP is solved; family C's own heuristic infimum on typed ('proper') configurations was 3.1e-2.
- [soundness controls] `jx_selftest.py`: s' witness accepted by the R-mode LP (all rows, LP feasible); PAIR-WITNESS
  rejected by the R-mode LP through exactly one row, psum:B (its violated R atom is the row-C_2 sum at y -> 3s);
  randomised per-row-group soundness test (exact premises vs linearised rows): 0 failures. thm:negative square passes
  every R-mode single-square row and fails X-mode fat containment (as STRUCT §4 predicts).
- [verifier] `jx_verify.py` (imports nothing from jx_lp): interval-Farkas check at every leaf, tree completeness,
  quadtree coverage. Passes on test tilings of C0:r0, SW:r1, C1c:r1 (no F filter).
- [X-mode tiling DONE, COMPUTED_RIGOROUS pending verifier] `jx_tile.py --classes all --noF --N 8 --depth 6 --procs 4
  --out certs` (log `tile_X.log`): all 36 classes (9 column types x r = 0..3), whole tilt domain m in [0, MMAX] for
  both signs and both squares, NO F <= D filter: 20,844 leaf box pairs, every one LP-infeasible with a certificate
  tree; 0 open boxes, 0 outF. Certificates `certs/*.jsonl.gz` (12 MB total). Leaf counts show the exact x/y
  reflection symmetry (C0<->C3, C1c<->C2c, r<->3-r), which was NOT used. Independent verification running.
- [launched] R-mode tiling (`certs_R`, family C's R only, no STRUCT) and X-mode tiling at s' (`certs_alt`).
- [X-mode verification DONE, COMPUTED_RIGOROUS] `jx_verify.py certs --mode X` -> `VERIFY PASS`: 36/36 classes OK,
  20,844 leaf box pairs (128 of them empty-box leaves in SW), 755,924 Farkas leaves, complete quadtrees, 0 open; min normalised slack 2.7e-6.
- [R-mode partial] 9 classes done (C0 r0-3, C1c r0-3, C2c r0); C1c r1, r2: 230 open leaves each, all entirely in F > D.
- [incident] both background tilings (R-mode, s') deadlocked after a pool worker vanished mid-task (idle workers
  blocked in read, parent waiting). Killed; `jx_tile.py` now uses ProcessPoolExecutor and resubmits the jobs of a
  broken pool (jobs are deterministic); unfinished classes restarted. X-mode was unaffected (completed and verified).
- [s' DONE, COMPUTED_RIGOROUS] X-mode tiling at s' = 12303/12500: 36/36 classes closed (20,844 leaf pairs, 756,004 Farkas
  leaves after the verifier fix), `VERIFY PASS`. R ∧ X is infeasible at s' too (the s' R-witness is untyped and violates X by 7.86e-3).
- [refine test] `jx_refine.py certs_R C1c:1 --mode R --extra 3` launched on the 230 R-mode open leaves (all in F > D).
- [refine test result, COMPUTED] refining the 230 open R-mode leaves of C1c:r1 to depth 9 gives 2,888 leaves of which
  420 remain LP-open; every one has one square with m <= 0.0002 (tilt < 0.023 degrees; 256 touch m = 0), i.e. a 16th
  near-axis square in F > D, where the R-mode poke-sum rows degenerate (K -> 0). These slivers are NOT closed by
  refinement; R-mode relies on SC1 there. X-mode (STRUCT insets) closes the same region at depth <= 6. The depth-9 file
  was moved out of the deliverable (depth-6 file kept, so all R-mode classes use the same depth limit).
- [R-mode tiling DONE] 36/36 classes; 0 open except C1c r1, C1c r2, C2c r1, C2c r2 (230 each, all entirely in F > D).
  `certs_R` is 38 MB.
- [VERIFIER BUG found and fixed] first R-mode verification: SW r0-r3 FAILED the Farkas check on 16+ leaves. Cause:
  for tilt boxes near 0 the variable box itself is EMPTY (Q2 of SW needs f <= s - (b - d), impossible when f ~ 1);
  the producer's LP correctly derives infeasibility from the bound rows, but the verifier minimised over an inverted
  box (meaningless; there it returned slack exactly 0 -> fail, elsewhere it could "pass" by accident — the conclusion
  is true either way because an empty box is itself a contradiction of the fat rows). Fix: the verifier now
  recognises an empty variable box explicitly (check (E), counted as "empty box") and asserts a non-empty box before
  any Farkas evaluation. ALL verifications (X, s', R) were re-run with the fixed verifier; earlier PASS lines above
  are superseded by the re-run numbers below.
- [FINAL verification with the fixed verifier, COMPUTED_RIGOROUS] X-mode `certs`: 36/36 OK, 20,844 leaf pairs (128 empty
  box), 755,924 Farkas leaves, VERIFY PASS. s': 36/36 OK, 756,004 Farkas leaves, VERIFY PASS. R-mode `certs_R` with
  `--sc1`: 36/36 OK, 60,358 LP-infeasible leaf pairs, 920 SC1 leaves (all F > D), 2,494,612 Farkas leaves, VERIFY PASS.
- [FINAL self-test] `jx_selftest.py 400`: SELFTEST PASS (5 tests; verifier rows 13,056 checks, 0 failures; positive
  control feasible at V' = 4.8 in 14/24 and at V' = 4.7 in 6/24 point-tilt LPs).
- [sizes] certs 11 MB, certs_alt 12 MB, certs_R 38 MB (gzipped JSONL). Suggestion to the spawner: commit `certs/`
  (the claim's evidence) and the summaries/verify JSONs of `certs_alt/` and `certs_R/`; those certificate files are
  regenerable deterministically (canonical SHA-256 per class in the verify JSONs).
