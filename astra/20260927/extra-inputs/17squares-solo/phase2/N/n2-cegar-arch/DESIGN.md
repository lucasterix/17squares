# CEGAR proof architecture for s17 >= U — design (strand n2-cegar-arch)

Status labels as in the programme: BEWIESEN, VERIFIZIERT-EXAKT, FLOAT, VERMUTUNG, WIDERLEGT, OFFEN.
Measurements and the cost model are in sections 5-7; the verdict is in section 8.

## 1. Question

Can a SAT/SMT-style architecture (abstraction + lazy geometric oracle + clause learning + proof logging + verified
checker), in the style of the large SAT proofs of the last decade, close the gap from the counting front
(4.640020, Kleddamag v1.1.0, replayed by S8) to U = 4.675530... for 17 squares with free rotations? What does it cost,
and what would an 80-core server change?

## 2. Precedents: what transfers and what does not

| result | method | scale | verification |
|---|---|---|---|
| Boolean Pythagorean triples (Heule, Kullmann, Marek 2016) | cube-and-conquer: look-ahead splitting, CDCL on the cubes | 800 cores x ~2 days (~3.5e4 CPU-h) | DRAT proof ~200 TB, compressed certificate 68 GB; later formally verified checker |
| Keller's conjecture, dimension 7 (Brakensiek, Heule, Mackey, Narvaez 2020) | clique encoding, heavy symmetry breaking, CaDiCaL | cluster of 40 machines | ~200 GB of proofs, verified checker |
| Empty hexagon, h(6) = 30 (Heule, Scheucher 2024) | orientation-variable encoding (O(n^4) clauses), cube-and-conquer, 312,418 cubes | 17,300 CPU-h | LRAT 180 TB checked on the fly by cake_lpr; the encoding verified in Lean (ITP 2024) |
| Streaming LRAT into Lean (2026) | lrat-catcher | 174 TB of certificates imported into Lean | Lean kernel |
| Kepler conjecture / Flyspeck (Hales et al. 2017) | finite type list (tame graphs) + per-type LP over interval-certified nonlinear inequalities | ~5,000 processor-h nonlinear part; 43,078 LPs | HOL Light / Isabelle |
| PBLean (2026) | VeriPB pseudo-Boolean proofs (cutting planes, symmetry breaking) into Lean 4 | tens of thousands of steps | Lean kernel |
| lean-smt (2025) | cvc5 proofs (incl. linear arithmetic) reconstructed in Lean | 71% of cvc5 proofs of a benchmark set | Lean kernel |

Lessons that transfer:
1. **The encoding must be finite and its soundness proved once** (empty hexagon: the geometry-to-CNF step verified in Lean). Our analogue: the soundness lemmas of the abstraction (tex/cegar_lemmas.tex) plus an exact checker.
2. **Cube-and-conquer**: a cheap global split into 1e5-1e6 cubes, each conquered in seconds by a learning solver, is what made 1e4-1e5 CPU-h proofs possible. Every successful precedent had a *finite* Boolean search space of a few thousand variables in which CDCL learning compresses the search by many orders of magnitude.
3. **Symmetry breaking is decisive** (Keller: the problem only became feasible after it).
4. **Proof logging with a verified checker** (DRAT/LRAT + cake_lpr; VeriPB for PB; Farkas certificates for LP) makes 1e2-TB proofs acceptable.

What does not transfer directly:
- Our problem is continuous (3 degrees of freedom per square, 51 in total). There is no finite encoding; the Boolean layer is only an *abstraction* (predicates on centres and angles), so a theory solver (LP) and a refinement loop are unavoidable. This is SMT(LRA) plus CEGAR over the nonlinear angle dependence, not SAT.
- Near an optimum that is tight in all 16 non-rattler squares (E1; g11 ceilings), every refutation involves all 16 squares; learned clauses there are global and do not compress. SAT precedents had no such "almost feasible continuum" at the boundary.

## 3. Architecture

### 3.1 Layers (abstract variables in bold)

- **A0 occupancy.** 6x6 closed tiles of [1/2, L-1/2]^2 (at most one centre per tile for every L < 1+3 sqrt2; g8, BEWIESEN). Variables **y_t** (tile t occupied), cardinality sum y_t = 17; D4 lex-leader symmetry breaking; the 74 minimal infeasible tile sets as clauses (g8, VERIFIZIERT-EXAKT).
- **A1 orientation.** For each occupied tile a hierarchical interval of t = tan(theta/2), theta in the normal form [-45, 45] deg, from a dyadic tree over [-T0, T0] (T0 = 4143/10000 > sqrt2-1). Literals **o_{t,I}** with the hierarchy clauses o_{t,I} <-> o_{t,I0} v o_{t,I1}; coarse layer = the four classes c0..c3 of g9.
- **A2 pseudo-Boolean constraints** (sound, exact integer tables): charge budgets sum_{t,I} w_{t,I} o_{t,I} <= M per bundle (g9 tables per (cell, interval); a library of bundles = several PB constraints); class-count theorems A-G of g9 as cardinality constraints (<= 14 in c0, <= 16 in c1, c2, <= 15 in c3); FOUR-TILT (g2) as a cardinality constraint.
- **A3 geometric oracle (theory solver).** For a cell (tiles or sub-boxes, t-intervals): a disjunctive LP with one disjunction per pair (sections 4.1-4.2), container bounds and exact Farkas certificates. Answer INF (with a refutation tree) or a relaxed point.
- **A4 concretisation and refinement (CEGAR).** At a relaxed point: fixed-angle oracle at the midpoint and snapped angles. A real packing is verified exactly and, below U, triggers the ALERT rule. Otherwise refine the abstraction: split the widest t-interval among the squares involved in violations, or a centre box if the inner search exceeds its node budget.
- **A5 endgame windows (theory lemmas).** A cell contained, up to D4 and relabelling, in the certified window of a word theorem (LOCAL-E1, SEMI-E1 radius 0.034, E1 pocket, Burns open type 0.1 deg, L3, M2/h-family, Cantrell) is closed by citing the theorem as a lemma clause. Requirement: the window must be stated as a box/interval condition on centres and angles of all 17 squares. **This is the handover point and the dominant cost driver (section 7).**

### 3.2 Loop (CDCL(T) with CEGAR)

```
repeat
  cube <- SAT/PB solver over A0-A2 (+ learned clauses)      # cube-and-conquer: enumerate or split
  if none: UNSAT -> write proof, run checker(s)
  cell <- root cell of the cube (tiles, coarse intervals)
  DFS over cells of the cube:
     if a learned nogood (any D4 image) contains the cell: close (log reference)
     if a PB constraint is violated by the cell's (tile, interval) values: close (log PB witness)
     if the cell lies in an endgame window: close (log window id + containment)
     r <- oracle(cell)
     INF:  nogood <- support squares of the refutation (conflict analysis);
           optional: widen the nogood's boxes/intervals while the certificate still verifies (generalisation);
           add all 8 D4 images; close
     FEAS: concretise; real packing -> verify exactly -> ALERT if L < U
           else split the widest interval among violating squares (CEGAR refinement)
     UNK:  split the widest interval (> 45 deg) or the largest centre box
```

### 3.3 Soundness (tex/cegar_lemmas.tex, BEWIESEN)

- tile lemma: at most one centre per closed tile; injective assignment;
- container lemma: r(theta) = omega(theta)/2 >= r_min(interval), since omega is concave between multiples of 90 deg;
- separating face (octagon) lemma: n.(c_j - c_i) >= (1 + omega(theta_i - theta_j))/2 for a face normal n of i or j;
- h_min lemma (lower bound of the offset over a cell);
- chord cover lemma: a normal arc is covered by its two tangents and K chords;
- **tangent-pair lemma**: if B_max = max(P_hi s_b, P_lo s_a) < H on the offset box, the arc is covered by the two half-planes Q + P s_a >= H and Q + P s_b >= H. The loss is second order (Q(1 - cos delta)), and there are only 1-2 disjuncts per arc.
- Farkas lemma with box bounds;
- soundness theorem of the certificate format: cube coverage mod D4, cell-tree partition, nogood containment with D4 images, inner refutation trees.

Remaining first-order loss: the offset H = h_min is taken over the whole cell, which decouples the owner's normal from the relative angle. The loss is ~|omega'(phi)| (w_i + w_j)/2. It vanishes at phi = 45 deg (flat omega) and is maximal for nearly aligned pairs (the kink of omega at 0). Section 5 measures it; section 9 proposes coupling the offset to angle variables.

### 3.4 Clause learning and generalisation

- Conflict analysis is free. The squares that occur in the refutation tree (branched pairs, rows with y > 0) already form an infeasible subproblem, so the nogood is {(tile, box, t-interval)} of these squares. Its proof is the same tree, renumbered.
- All 8 D4 images are stored and matched by containment (same tile, box and interval contained).
- Generalisation (proposed, not implemented): widen the members' intervals and boxes to their ancestors while the Farkas certificate still verifies. This is the analogue of clause minimisation (IC3/PDR "inductive generalisation") and is cheap: one LP per attempt.

### 3.5 Proof format and checkers

- JSONL (gzip). Records:
  - header (n, L, k, T0, CW);
  - cubes;
  - cells (id, parent, boxes and intervals as exact rationals, split record or nogood reference with D4 element);
  - nogoods (members + refutation tree).
- A tree node is B (pair, 8 family codes, children indexed by disjunct), L (float multipliers, converted exactly), E (pair with all disjuncts box-infeasible) or X (square with empty container-tightened box).
- **Checker 1** (`src/check_proof.py`, independent code path, Python Fractions):
  1. regenerates all geometry;
  2. re-proves the validity of every recorded family code (tangent-pair condition B_max < H, inclusion rules);
  3. checks every Farkas leaf with a strictly positive exact margin, the cell-tree partition, nogood containment under D4 and cube coverage mod D4.
- **Checker 2** (planned): C++/Rust with GMP rationals, 50-200x faster; a different author/model for independence.
- **Lean path** (as in the empty-hexagon and LRAT-streaming precedents):
  1. formalise the lemmas of 3.3 in Lean 4 / Mathlib. They are elementary: support functions of squares, concavity of omega, the separating axis theorem for convex polygons, Farkas with boxes, D4 action.
  2. write a checker function in Lean over rationals that consumes the proof log. Prove it sound once (reflection), run it with `native_decide`, or compile it (a LeanCert-style verified evaluator).
  3. The leaves are linear arithmetic over Q, so no nonlinear verification is needed. All nonlinearity sits in the lemmas (rational trig via t = tan(theta/2)).
  The size estimate is in section 7: every Farkas leaf is ~1 row-combination check.
- PB constraints (charges) would be logged as exact integer witnesses: per square the table entry and the chain interval. The table itself needs its own certificate, which is S8/g9 path A + path B. In a Lean formalisation these tables are the hardest part to trust, because each entry is a minimum over a region. They need an interval/region certificate per entry, as in Kleddamag's receipts.

### 3.6 Parallelisation (cube-and-conquer)

- Cubes (occupancy pattern x coarse class vector) are independent. Workers share only short nogoods (<= 4 squares) through a periodic merge.
- Proof logs are per cube, and the checkers run per cube (embarrassingly parallel).
- An 80-core server is therefore a plain x80 in throughput. It does not change any exponent.

## 4. Prototype (src/cegar.py, src/check_proof.py)

What is implemented (Python + HiGHS, single thread):
- **A0.** Occupancy cubes: all n-subsets of the k x k tiles, one representative per D4 orbit (k = 3 for n = 5, 6).
- **A1.** Orientation cells: dyadic splits of rational t-intervals; box splits of centre boxes (sub-tiles).
- **A3.** Oracle:
  - container tightening;
  - per-pair family covers (tangent pair where valid, else chord cover; point intervals give the exact octagon);
  - box pruning;
  - DFS over pair disjuncts with FBBT-guided fail-first;
  - phase-1 LP (min sigma) whose row duals are the Farkas multipliers;
  - an inner node budget (UNK -> refine).
- **A4.** Concretisation at midpoint angles and at "snapped" angles (0 / +-45 deg when contained). A fixed-angle oracle call gives an exact LP packing, and certify_packing re-checks it in rationals.
- **Learning.** Support-based nogoods, D4 images, containment matching, reuse statistics.
- **Proof log** (gzip JSONL) and an **independent exact checker** with negative controls (src/tamper.py).
- **A2 pilot.** Charge PB layer from g9-format exact tables (ChargeTable), used in the n = 17 pilot.

Not implemented:
- a real SAT solver on top (cubes are enumerated; with <= 126 subsets this is equivalent);
- nogood generalisation;
- angle variables in the LP (section 9);
- endgame windows;
- parallel workers.

## 5. Small-n validation with free angles (gate A)

All runs: Python 3.14 + HiGHS, one thread, k = 3 tiles per side, node budget 2000 per oracle call. Proofs are
gzip JSONL in `proofs/`. "exact" means the independent checker `src/check_proof.py` accepted the log in rational
arithmetic (0 fails).

| instance | L (eps = s - L) | status | cubes (subsets) | cells | nogoods (sizes 2/3/4/5) | reuse hits | inner LPs | CPU search / check | exact check |
|---|---|---|---|---|---|---|---|---|---|
| n=5, s = 2+1/sqrt2 | 5/2 (0.207) | CLOSED | 23 (126) | 2,537 | 540 | 740 | 0.33M | 22 s / - | tamper base: 9/9 tampers rejected, untouched accepted |
| n=5 | 2657/1000 (0.0501) | CLOSED | 23 (126) | 25,027 | 46/100/559/3,403 | 8,417 (1,232 cross-cube) | 2.81M | 314 s / 248 s | PASS: 1,129,744 Farkas leaves, min margin 1.6e-6 |
| n=5 | 2687/1000 (0.0201) | CLOSED | 23 (126) | 46,263 | 51/189/826/6,115 | 15,962 (2,258) | 5.46M | 681 s / 406 s | PASS: 2,082,094 leaves, min margin 2.9e-7 |
| n=5 | 2697/1000 (0.0101) | CLOSED | 23 (126) | 57,209 | 47/197/944/7,338 | 20,090 (2,787) | 6.42M | 999 s / ~490 s | PASS: 2,430,983 leaves, min margin 9.5e-7 |
| n=5 (control) | 2717/1000 (s + 0.0099) | FOUND | optimal cube | 2,901 | - | - | 0.15M | 19 s | packing verified exactly (rational centres, margin 0.0029): corners 0 deg, middle -45 deg |
| n=6, s = 3 (control) | 301/100 (s + 0.01) | FOUND | cube 0 | 1 | - | - | 16 | 0.006 s | 2x3 axis packing verified exactly (margin 0.0025) |
| n=6 | 14/5 (0.2) | CLOSED | 16 (84) | 56,508 | 73/324/816/1,396 (+9,424 of size 6) | 16,229 (10,097 cross-cube) | 32.2M | 2,228 s / 1246 s | PASS (exit 0): 6,698,297 leaves, min margin 2.1e-7 |

**5.1 n = 6 notes.**
- The eps = 0.1 run (L = 29/10) was stopped after ~1,000 CPU-s. At ~2-6k cells and 4-5 min per cube it would have exceeded its budget; the partial log is kept.
- At eps = 0.2 the aligned configurations dominate. The offset term of omega has a kink at relative angle 0, so the loss is first order in the interval width. The run shows the highest UNK share (11,153 of 74,449 oracle calls) and the most box splits.
- Cross-cube reuse is larger than at n = 5: 62% of the hits come from nogoods learned in other cubes.

Abstraction size (distinct (tile, box, t-interval) atoms in learned clauses): 224 / 305 / 342 for eps = 0.05 / 0.02 / 0.01. Learned clauses: 4,108 / 7,181 / 8,526. Refinements (splits): 12,502 / 23,120 / 28,593 (angle splits 12,055 / 22,192 / 27,481, box splits 447 / 928 / 1,112).
The optimal pattern (4 corners + centre) carries 54% / 60% / 63% of all cells; the median cube needs 287 / 447 / 461 cells.

Scaling (FLOAT): n = 5 cells grow like eps^-0.5 (25k -> 57k for eps 0.05 -> 0.01), CPU like eps^-0.7.
The mild exponent comes from the tangent-pair covers: the tight contacts of s(5) are at relative angle 45 deg, where omega is flat, so the loss is second order.

**Learning (measured, FLOAT).**
- n = 5, L = 2657/1000 without learning: 25,151 cells, 248.5 CPU-s. With learning: 25,027 cells, 313.8 CPU-s. That is 0.5% fewer cells and 17% fewer oracle calls, at a higher CPU cost in Python.
- With generalisation (widening boxes and intervals to dyadic ancestors while the subset stays refuted), n = 5, L = 5/2: 2,525 cells against 2,537 without (433 successful widenings, 1,567 extra oracle calls).
- **Reason (structural):** every split is caused by the parent cell being relaxed-feasible. A nogood can therefore never be widened above the split level of the square that was just split, and widened nogoods only replace oracle calls at the same depth.
- **Consequence:** in the outer refinement over continuous angles, CDCL-style learning does not compress the tree (lambda_outer ~ 1). Learning pays in the inner disjunctive search: n1-smt-bench measures cvc5 with ~1000x fewer conflicts than S2 nodes at n = 11 with fixed angles (FLOAT, their STATE.md, preliminary).

## 6. n = 17 pilots at the ladder rung T = 4.645 (> 4.640020) — FLOAT

### 6.1 Top layer (occupancy x charge PB)

- Geometric occupancy survivors: 1,151,659,340 17-subsets (143,966,966 mod D4). This is g8's exact histogram at T_U, and by g8's monotonicity lemma a superset at every T <= T_U.
- Frozen Kleddamag v1.1.0 weights, split-transported to T = 929/200 (M = 16,978,369,232), exact 6x6 tables (path A, 93 CPU-s). Per-type minima x M/17: corner 1.00127, e1 1.0, e2 0.875, diag 1.00007, ring 0.934, centre 0.829. **Kill rate 0%** (minimum type-vector sum 0.901 M). The split transport stretches the interior, so interior cells lose charge. Frozen weights do not carry over from 4.640020 to 4.645.
- LP-optimised bundle at 4.645 (g9 lpopt copy, focus all, 118 CPU-s; exact table 41 CPU-s). Per-type x M/17: corner 0.655, e1 0.875, e2 0.978, diag 1.080, ring 1.187, centre 1.355. **Kills 41.9%**: 669,131,176 raw survivors, ~8.4e7 mod D4. The minimal sum is 0.859 M, at type vector (4,8,4,1,0,0), all on the boundary ring.
- The KKT-basin cubes (E1, Burns x3, L3, M2) sum to 0.949 M at the root and 0.963-0.965 M at their own angles. **Charges do not see near-optimal cubes**, as g9's budget lemma predicts.

### 6.2 Geometric conquer cost per cube (Knuth dives on the refinement tree, no learning)

| cube | T | dives | leaf depth min / median / max | Knuth mean (cells) | ms per oracle call | UNK share |
|---|---|---|---|---|---|---|
| E1 pattern | 4.55 | 203 | 29 / 36 / 47 | 6.3e12 | 41 | 15% |
| E1 pattern | 4.60 | 176 | 29 / 36 / 49 | 3.0e13 | 46 | 13% |
| E1 pattern | 4.645 | 376 | 29 / 37 / 55 | 7.6e14 | 41 | 13% |
| E1 pattern + PB | 4.645 | 400 | 29 / 37 / 56 | 1.1e15 | 38 | 13% |
| E1 pattern | 4.665 | 176 | 29 / 38 / 54 | 7.0e14 | 43 | 12% |
| Burns pattern + PB | 4.645 | 290 | 24 / 40 / 63 | 6.5e16 (one depth-63 dive dominates) | 53 | 16% |
| random survivor #0 + PB | 4.645 | 142 | 20 / 21 / 39 | 6.3e10 | 112 | 41% |
| random survivor #1 + PB | 4.645 | 110 | 22 / 24 / 40 | 3.4e10 | 137 | 53% |
| random survivor #4 + PB | 4.645 | 150 | 23 / 34 / 47 | 1.0e13 | 76 | 30% |

Additional runs:
- E1 DFS with learning and PB, 900 s: 8,394 cells, closed tree volume 9.2e-12. The naive extrapolation gives 9.1e14 cells, consistent with Knuth.
- Random survivors come from rejection sampling: the g8 tile nogoods accept 10.8% (exact rate 13.4%), and the PB constraint then accepts 66.7% (exact 58.1%).

**Findings.**
1. **Floor.** Every sampled dive in a near-optimal cube needs >= 29 splits, the same at T = 4.55 as at 4.665. With all orientations unknown the relaxation of a square is at best its inscribed disc, and occupancy survivors are disc-feasible by construction. Every square's orientation must therefore be localised (about 2 halvings of 90 deg) before the LP bites. That floor is >= 2^20 cells even for random survivors, and ~2^29 for near-optimal cubes (VERMUTUNG, supported by all dives).
2. **Tail.** The tail grows toward U: the Knuth mean rises from 6e12 at 4.55 to ~1e15 at 4.645/4.665. It is heavy-tailed, and S2's validation shows Knuth under-estimates in this regime, so these are likely lower estimates.
3. **Learning.** In the DFS pilot, nogoods have 1-17 members (many 10-16). That DFS was dominated by UNK-driven box splits.
4. **Where the dives close** (`src/closure_widths.py`, E1 cube, 4.645, 80 dives, 154 CPU-s).
   - At closure every square's angle interval is ~22 deg wide: median 21.6 deg, q10-q90 21.6-23.4 deg. That is two halvings of 90 deg, at the class resolution. No square is still at full width, and the median number of box splits is 2.
   - The refutation support has median **4 squares**.
   - So the 2^29 floor is an artefact of *per-cube DFS that splits one square at a time*: the tree must localise all 17 squares to class resolution, although each leaf is refuted by ~4 of them.
   - A master that assigns classes to all squares at once and learns the 4-square conflicts as clauses avoids this product. That is exactly the class-level CEGAR of 6.4. **The floor applies to cube-wise DFS, not to the class-level SAT/MIP architecture.** The cost of the latter is set by the number of local clauses and by the survivors (6.4, 7).

## 7. Cost model (explicit assumptions)

CPU(T) = N_cube(T) x E[C_cube(T)] x kappa / lambda_outer + checking (n = 5: checker 0.5-0.8 x search).

| symbol | meaning | measured / assumed | status |
|---|---|---|---|
| N_cube(4.645) | cubes after tile nogoods + orientation-unknown PB | 8.4e7 (mod D4) with the LP-all bundle | exact table + exact histogram (path A only) |
| E[C] typical | cells per random surviving cube | 3.4e10 - 1.0e13 (3 cubes) | FLOAT |
| C hard | E1 / Burns-type cubes | ~1e15 - 6e16; floor 2^29 = 5.4e8 | FLOAT |
| kappa | CPU per cell (Python + HiGHS) | 0.05-0.18 s (1-1.5 oracle calls x 38-137 ms) | FLOAT |
| kappa_opt | optimistic C++ port x20 and CDCL(T) inner search x10..1000 (n1: ~1000x at n = 11, fixed angles) | 3e-6 - 3e-4 s | assumption |
| lambda_outer | compression of the cell tree by nogood learning / generalisation | 1.005 (n = 5) | FLOAT |
| slack exponent | C_hard vs slack to U (T-scan) | median depth +2 from slack 0.126 -> 0.0105; Knuth x100 | FLOAT, noisy |

**Rung T = 4.645 (would be a new record):**
- Typical cubes: 8.4e7 x 4e11 (geometric mean of the 3 samples) ~ 3e19 cells.
- At kappa_opt = 3e-6 s: ~1e14 CPU-s ~ 2.8e10 CPU-h. At kappa_opt = 3e-4 s: ~2.8e12 CPU-h.
- Near-optimal cubes add ~1e15 cells each, and there are >= 1e2-1e3 of them (the 235 types <= U + 0.02 of g4a and their perturbations).
- An 80-core server gives 80 x 8,760 = 7.0e5 CPU-h per year. **The gap is ~4e4-4e6 server-years, i.e. hopeless by 5-7 orders of magnitude.** The best SAT-scale precedents used 1.7e4-3.5e4 CPU-h.

**Class-level SAT/MIP variant (section 6.4).** It removes the per-cube product.
- Its cost is N_loc x 1.2 s + N_surv x C_surv.
- N_loc is the number of distinct local (tile, class) nogoods of 2-6 squares. The upper bound is ~1e6-1e7 mod D4 from the neighbourhood combinatorics, i.e. 300-3,000 CPU-h in Python. That part would be affordable on an 80-core server.
- N_surv is unknown: 2.7% of master solutions so far. C_surv is the sub-class refinement of a mixed-class, near-budget configuration; the E1-cube dives deeper than depth ~40 are this regime.
- **This variant is not refuted by the measurements.** Its go/no-go is gate G-S: after >= 1e4 master iterations at 4.645, the survivor rate must fall below 1e-3 per iteration, or the survivors must close at <= 1e4 cells each. Neither was tested (OFFEN).

**Full proof (U - eps with endgame windows):**
- The windows cover only neighbourhoods (SEMI-E1 radius 0.034). Cells just outside must be refuted with slack about g(r) ~ 5.4e-4 (S1 FLOAT) instead of 0.03.
- With the observed tail growth this adds at least another 1e2-1e6 per hard cube (VERMUTUNG).
- Transit configurations between words need the same resolution (g1).
- **CPU-only exhaustive covering is therefore not a hardware question.** An 80-core server (x8-80 over our share of the 10-core machine) changes nothing in the verdict. It would, however, make every *local* certification (word windows, L3 valley 203 cells, arch core 80 pairs, the n1 SMT runs) a matter of hours.

## 8. Go/no-go gates

| gate | criterion | result | status |
|---|---|---|---|
| G-A validity (small n) | free-angle proofs of s(5), s(6) at s - eps accepted by the exact checker; packings found at s + eps and verified exactly; tampered certificates rejected | n = 5: eps = 0.0501 / 0.0201 / 0.0101 PASS (0 fails); s + 0.0099 packing found; 9/9 tampers rejected. n = 6: s + 0.01 packing found; s(6) > 2.8 PASS (6.7M leaves, exit 0); eps = 0.1 stopped (budget) | PASSED |
| G-B outer learning | lambda_outer >= 10 at n = 5 | 1.005 (cells 25,027 vs 25,151); generalisation 1.005 | FAILED |
| G-C hard cube (per-cube DFS) | E1-pattern cube at T = 4.645 closes with <= 1e7 cells | floor 2^29 = 5.4e8 on every sampled path; Knuth ~1e15 | FAILED by >= 1e2 (floor) - 1e8 (Knuth) |
| G-D typical cube (per-cube DFS) | random surviving cube closes with <= 1e4 cells | floor 2^20; Knuth 3e10 - 1e13 | FAILED |
| G-E cube count | <= 1e6 cubes after the PB layer at 4.645 | 8.4e7 with one bundle; multi-bundle PB ladder: section 6.3 | FAILED (one bundle) |
| G-F endgame handover | word windows expressible and reached at the needed resolution | not attempted (blocked by G-C) | OFFEN |
| G-S class-level master | after >= 1e4 master iterations at 4.645: survivor rate < 1e-3 per iteration, or survivors close at <= 1e4 cells each | 1,933 iterations: 1,880 local/full clauses, 53 survivors (2.7%), no saturation | OFFEN (not decided) |
| G-P PB cutting-plane ladder | MIP infeasible at some T > 4.640020 after <= 50 bundle iterations | deepest survivor 0.860 -> 0.954 M after 1 targeted bundle; iteration 2: section 6.5 | OFFEN (promising) |

**Re-open criteria** (any one suffices for a new pilot, each measurable with the tools of this strand):
- **R1.** A coarse bound that is not disc-limited closes >= 99.99% of the (cube x class-vector) cells without geometry. Test: `src/pb_ladder.py` returns INFEASIBLE, or <= 1e4 survivors, at some T > 4.640020.
- **R2.** A second-order relaxation (angles as LP variables, McCormick envelopes, box refinement) reduces the n = 5 cells at eps = 0.01 by >= 5x, and the E1-cube median leaf depth at 4.645 to <= 25.
- **R3.** A type-forcing top layer (gx K3) that localises every packing with L <= U into word windows. This is research, not CPU.

## 9. Verification plan and the path to Lean

1. **Now (done).** Proof format plus independent exact checker (Python Fractions) with 9 negative controls. Soundness lemmas in tex/cegar_lemmas.tex (BEWIESEN, human-checkable).
2. **Checker 2.** A C++ or Rust re-implementation with GMP, written by a different model or author. Estimated speed-up 50-200x. It should share only the JSON format, not code. Acceptance criterion: both checkers accept all certificates, and all tampers are rejected by both.
3. **Lean 4 / Mathlib.**
   - (a) Formalise the lemmas of 3.3. This is elementary geometry and linear algebra: support functions of squares, concavity of omega between multiples of 90 deg, the separating axis theorem for two convex quadrilaterals, the chord and tangent-pair covers, Farkas with boxes, and the D4 action on (tile, t).
   - (b) Write the checker as a Lean function on ℚ data, prove it sound against (a), and evaluate it by `native_decide` or compiled code. Precedents: the Lean-verified empty-hexagon encoding (ITP 2024), LRAT streaming into Lean (174 TB, 2026), PBLean for VeriPB (2026), lean-smt for cvc5 linear arithmetic.
   - (c) Proof size. The n = 5 certificate (eps 0.01) has 2.4e6 Farkas leaves with 1-10 rows each, i.e. ~3e7 rational operations. That is well within Lean's reach with a reflective checker.
   - (d) An n = 17 certificate of the type measured here would have >= 1e15 leaves and is out of reach for any checker. This is another face of the NO-GO.
4. **PB layer** (if R1 succeeds). Solve with a PB solver that emits VeriPB proofs (e.g. RoundingSat) and check them with VeriPB and PBLean. The charge tables themselves need their own exact certificates (S8/g9 path A + path B) and are the hardest part to formalise, because each entry is a minimum over a region.

**Inner-budget check.** For the E1 cube at 4.645 with a 10x larger inner node budget (20,000): 21 dives, depths 29-52 (median 39), UNK share 12% instead of 13%, 355 ms per call. The depth of the refinement tree is set by the relaxation's resolution (FEAS-driven angle splits), not by the inner search. A faster inner solver (C++, CDCL(T) as in n1) lowers kappa but not C.

### 6.3 PB top layer alone: ladder test by counting x occupancy x classes (FLOAT)

Model (`src/pb_ladder.py`, HiGHS MIP, 288 binaries). Variables: tile x signed orientation class (the 4 classes of g9 x 2 signs). Constraints:
- 5,082 translated g8 tile nogoods;
- the g9 class-count theorems (<= 14 in c0, <= 16 in c1 and c2, <= 15 in c3; valid for T <= T_U);
- one PB constraint per bundle, for 5 LP-optimised bundles at T = 4.645 (focus all, c0, c1, c2, c3). Tables are exact, path A; the design and tables cost 118 + 41 CPU-s and 4 x ~150 + ~50 CPU-s.

Results:
- One bundle: feasible (max ratio 0.9986). The class-focused bundles alone kill 14-27% of the geometric survivors (orientation unknown).
- Five bundles: **feasible**. The deepest survivor (minimising the maximum charge ratio) has ratio **0.8596**. Its pattern has 16 tiles on the boundary ring, with class counts 4 c0, 4 c2, 9 c3 (e.g. tiles 0,1,3,4,5,6,11,12,17,24,25,29,30,31,32,34,35).
- With these bundles, **counting x occupancy x classes is ~14% short of closing the rung 4.645**. The weak spots are corner/edge cells: corner values 0.55-0.69 M/17 at 4.645.
- **One cutting-plane iteration (survivor-targeted bundle).** An LP hinge objective over the 400 lowest-sum surviving type vectors (g9 lpopt copy, ~150 CPU-s plus the table) gives a flat profile: corner 0.999, e1 1.012, e2 1.024, diag 0.889, ring 0.897, centre 0.949 (x M/17).
  - Alone it kills only 0.02% (minimum 0.942 M).
  - Together with the five others, the **deepest survivor rises from 0.8596 to 0.9543 M**: tiles 0,1,4,5,6,7,9,10,19,22,25,26,28,30,31,34,35; classes 9 c0 / 6 c1 / 0 c2 / 2 c3.
  - A second iteration (targets = the 40 deepest survivors) follows in section 6.5.
- The loop "MIP finds the deepest survivor -> LP designs a bundle against it -> add it -> repeat" is **the route where SAT/PB technology can plausibly move the lower bound**. Each iteration costs ~5 CPU-min, and bundles can be designed in parallel. If it closes (MIP infeasible at some T > 4.640020), the proof is:
  - the exact tables (path A + B);
  - a PB refutation with VeriPB logging;
  - g8's exact tile nogoods and g9's class-count theorems.
  No geometric covering is needed.

## 10. Verdict and recommendation

**Verdict (VERMUTUNG, supported by measurements).** CEGAR / cube-and-conquer with per-cube geometric refinement is a **NO-GO as the global architecture for s17 = U**, and also for the ladder rung 4.645. One variant remains OFFEN: the class-level SAT/MIP master with learned local geometric clauses (6.4, gate G-S). It avoids the per-cube floor, but its survivors are exactly the near-budget mixed-class configurations. For the full proof at U, survivors include every near-optimal type, which needs the endgame anyway.

1. **The floor (per-cube DFS).** Orientation-free relaxations are disc-limited, and occupancy survivors are disc-feasible. Every cube therefore needs orientation localisation of all squares before any bound bites: >= 2^20 cells for random survivors, ~2^29 for near-optimal cubes. This holds even at T = 4.55, where the counting certificate alone proves the bound.
2. **Learning.** It does not compress the outer refinement over continuous parameters (lambda_outer ~ 1, n = 5). It compresses only the inner disjunctive search (n1). Learned clauses near optima have 10-16 squares.
3. **Scale.** ~1e8 cubes after the PB layer. The cost of per-cube covering at T = 4.645 is >= 1e10 CPU-h even with a 20x C++ and 1000x CDCL(T) speed-up, i.e. >= 4e4 years on an 80-core server. The class-level master (OFFEN, gate G-S) avoids the per-cube product, but not the near-budget survivors.
4. **Endgame.** The handover to the word windows adds a resolution factor, because the window-boundary slack is 5e-4 instead of 0.03.

**What the strand delivers (GO):**
- a sound, checkable certificate format for free-rotation packing proofs;
- an independent exact checker with negative controls;
- the soundness lemmas (tex);
- a validated free-angle prover: s(5) > 2.697, VERIFIZIERT-EXAKT;
- a concrete Lean path.

This is the right standard for all *local* certificates of the programme (SEMI-E1, pocket window, Burns/L3/M2 open types, arch core, L3 valley). Those are exactly the tasks an 80-core server accelerates from days to hours.

**Where SAT technology can still matter.** The pure PB layer (charges x occupancy x classes) is finite and needs no geometry. If a bundle library at some T > 4.640020 makes `pb_ladder.py` infeasible (R1), the rung is proved by a PB certificate: VeriPB / PBLean, plus the exact tables. At 4.645 the current five bundles are 14% short (deepest survivor 0.86 M). The deficit sits in boundary-ring patterns with many tilted squares near walls. Two ways forward: (i) bundles with more wall/corner sites (the collapse is in corner cores; S8, g9); (ii) orientation-aware geometric wall clauses. The class-level CEGAR (section 6.4) measures how far lazy geometric clauses go.

**Answer to "what if we had an 80-core server?"** 80 cores = 7.0e5 CPU-h per year: roughly x8 on the whole shared machine and x50-100 on our usual share. That is the scale of the largest SAT proofs (1.7e4-3.5e4 CPU-h in weeks). The exhaustive geometric covering measured here needs 1e10-1e12+ CPU-h for the rung 4.645 alone, so the server does not make a CPU-only optimality proof reachable. The shortfall is 5-7 orders of magnitude. It is set by the structure of the problem (disc floor x 1e8 cubes x global conflicts near optima), not by hardware. The server is valuable for: (a) all local/endgame certificates; (b) massive PB/charge-bundle design for the counting ladder (h7), each LP about 2-4 CPU-min, so thousands of bundles per day; (c) the cvc5 / CDCL(T) fixed-profile runs of n1.

## 11. Files

- `src/cegar.py`: CEGAR prover (oracle, covers, learning, generalisation, concretisation, proof log, charge PB layer).
- `src/check_proof.py`: independent exact checker.
- `src/tamper.py`: negative controls.
- `src/analyze_log.py`: statistics of proof logs.
- `src/pilot17.py`: n = 17 Knuth/DFS pilots.
- `src/sample_cubes.py`: random surviving cubes.
- `src/charge_ladder.py`: frozen-bundle build and survivor count.
- `src/pb_ladder.py`: PB top layer as a MIP.
- `src/class_cegar.py`: MIP master + lazy geometric clauses.
- `src/make_manifest.py`: SHA-256 manifest.
- `tex/cegar_lemmas.tex` / `.pdf`: soundness lemmas and the n = 5 theorem.
- `proofs/*.jsonl(.gz)`: certificates (n5_L2657, n5_L2687, n5_L2697, n5_L250, n6_L280; plus the killed partial n6_L290 run).
- `out/*.json`: run summaries, tables, pilots, MIP results.
- `ext/g9/`: unmodified copy of g9's src + data (Kleddamag v1.1.0 data under MIT licence, Copyright (c) 2026 Kleddamag and contributors). One patch in `lpopt.py`, marked `n2-cegar-arch patch`: `--T` accepts a rational.
- `ext/vec17_TU_hist.json`: g8's exact type-vector histogram.

### 6.4 Class-level CEGAR: PB master with lazy geometric clauses (FLOAT, `src/class_cegar.py`)

Setup:
- The master is the MIP of 6.3 (5 bundles, 4 signed classes).
- Each master solution is checked by the free-angle oracle, first on every 3x3-tile neighbourhood, then on all 17 squares. The class ranges are used as outward-rounded t-intervals.
- An INF answer yields a clause over the support literals, added with all 8 D4 images. A non-INF answer on all 17 squares is a class-level survivor and is excluded by an exact no-good.

Results in 2,400 CPU-s:
- 1,933 iterations.
- 1,857 assignments refuted by local clauses (sizes 2: 8, 3: 550, 4: 833, 5: 419, 6: 47).
- 23 refuted by full-oracle clauses (sizes 9-17).
- **53 survivors**, all UNK at class resolution, with charge ratios 0.97-0.999 and mixed class vectors (e.g. 4/5/4/4).
- The master was still feasible at the end, and clause production did not slow down (~1.2 s per iteration).

Local geometric clauses are cheap and plentiful, and the local clause space is finite (~1e5-1e7 neighbourhood configurations). But about 2.7% of the assignments survive every local and charge test and need sub-class refinement. That brings back the floor of 6.2 for each of them.

**Conclusion (VERMUTUNG).** The class-level abstraction does not converge on its own at 4.645. The survivors are the near-budget, mixed-class configurations where both charges and local geometry are blind.

This is nevertheless the right SAT-style structure. It avoids the per-cube floor (6.2, finding 4), learns local clauses shared across all patterns (D4-closed), and costs ~1.2 s per clause in Python. What decides feasibility is (a) the size of the local clause space and (b) the number and depth of the survivors. Neither was measured to saturation in 40 CPU-min (OFFEN).

### 6.5 PB cutting-plane ladder: two iterations at T = 4.645 (FLOAT)

| bundles in the MIP | deepest survivor (max over bundles of sum/M) | its pattern / class counts (c0..c3) |
|---|---|---|
| all + c0..c3 (5) | 0.8596 | 16 boundary-ring tiles; 4/0/4/9 |
| + hinge over the 400 lowest type vectors (6) | 0.9543 | tiles 0,1,4,5,6,7,9,10,19,22,25,26,28,30,31,34,35; 9/6/0/2 |
| + hinge2 over the 40 deepest 6-bundle survivors (7) | 0.9693 | tiles 0,2,4,5,6,7,9,10,19,24,25,28,29,30,31,34,35; 10/3/4/0 |
| the same 7 bundles with 3x finer classes (sub = 3) | 0.9693 | classes are not the bottleneck; the bundles are |

Notes:
- The 40 deepest 6-bundle survivors share a single type vector.
- hinge2 alone: corner 0.793, e1 0.927, e2 0.917, diag 1.114, ring 1.166, centre 1.204; it kills 47.0% alone.
- Gains per iteration: +0.094, then +0.015. The loop is decelerating at a 3.1% deficit.
- The g9 LP design family (Kleddamag sites + lattice orbits, 6x6 cells, orientation-unknown hinge targets) may be near its ceiling at 4.645 (VERMUTUNG).
- Next levers:
  - class-aware targets (the deepest survivors are class-specific);
  - finer sites near walls and corners;
  - 8x8 or 16x16 cells;
  - lower rungs, e.g. T = 4.642, where the sliver width is larger.
