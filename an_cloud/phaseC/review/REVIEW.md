# REVIEW rv-leaves — adversarial review of the two proposed Step-2c leaf types (30 Sep 2026, 00:51–~02:00 CEST)

Reviewer: a different model than the authors (a3a, b2-crossover, g10). Dir: `phase2/R/rv-leaves`.
Everything below was re-run or re-derived here; status labels as in the programme. No packing below U was found
or computed (no ALERT).

**Verdicts.** (A) SEMI-E1 handover: **ACCEPT with repairs** (documentation / integration; no mathematical defect
found). (B) g10 node test: **ACCEPT with repairs** (one hard integration rule, two asserts, stronger negative
controls; no mathematical defect found). Findings: fatal 0, serious 2 (one shared), minor 6, doc 6.

---

## 0. Method

- Read the theorem texts (`handover_semi.tex`, `SCHNITTSTELLE_2c_E1.md`, `local_tables.tex`), the exact statements they
  rely on (`semi_e1.tex` Theorems C(i)/x(i), `local_e1_v2.tex` Def. 4.1 / Def. 5.1), the frame-programme semantics
  (FRAMEWORK §0, §5, §8, `make_pattern_root.py`, `bnb.py`, `bnb2.py`, `basin_match.py`, `pair_overlap.py`,
  `interval_lp.make_intervals`) and all checker code (`check_semi_handover.py`, `e1a/e1b.py`, `bnb2_adapter.py`,
  `g10_nodebox.py`, `g10_contain_exact.py`, `check_chain.py`, `check_node.py`).
- Re-ran the authors' evidence (Section 4) and wrote two independent spot-checkers (Section 5):
  `own_semi_check.py` (mpmath.iv, direct angle-interval test, D4 built from generators) and `own_g10_check.py`
  (containment + full re-derivation of a chain certificate from the tex lemmas). Adversarial inputs were generated
  by `make_semi_adv.py` and by hand-edited g10 certificates (`runs/nc/`).
- CPU used: about 0.09 CPU-h at nice 15 (Section 4), far below the 2 CPU-h cap.

---

## 1. Leaf type (A): SEMI-E1 handover (a3a)

### 1.1 Claim and hypotheses, as stated
"If a residual node passes (P) and (A) for some injective κ: core → classes with n = 1, some g ∈ D4 and
r ∈ {3/100, 17/500}, then no packing of 17 unit squares in [0,L]² with L < U realises the node."
Inputs used: SEMI-E1 Theorem C(i) (r = 3/100) or x(i) (r = 17/500), LOCAL-E1 Prop. 3.3 (E1 data), Kleddamag
s17 > 4.66001 (EXTERN), FRAMEWORK §0/§5 (scaling and node semantics).

### 1.2 Check of the mathematical chain (task bullets)

**Wall-touch lemma, incl. exact zero gaps in K.** Re-run: `wall_touch.py` exit 0, 12 zero / 40 positive core
gaps, 4/4 negative controls (1.6 CPU-s). Logic checked: the gap is a Q-linear combination of the JSON K-elements
(degree ≤ 17); "zero polynomial ⇒ zero at t0" needs no irreducibility, and the 40 positive gaps are decided by
enclosures that exclude 0 — so the lemma is sound even without Prop. 3.3(a) (the a3a text cites irreducibility, which
is only needed for the converse, not used). Path B recomputes all 68 vertices in K and compares coefficientwise. The
statement coincides with LOCAL-E1 Prop. 3.3(e), which SEMI-E1's own proof of Theorem C already uses for its
"smaller container" clause. Status: VERIFIZIERT-EXAKT (re-run) — accepted.

**Translation lemma (P + t ∉ Fam for L < U).** Proof checked: P + t ⊂ [t1, t1+L] × [t2, t2+L] misses one wall of
each pair; if δ(P+t) ≤ r then, for a minimising (g*, π*) — which exists since the minimum is over a finite set —
Theorem C(i)/x(i) gives g*(P+t) ∈ Fam, Fam touches all four walls of [0,U]² (Def. 5.1: core exactly at E1 poses),
g* permutes walls, contradiction. Note that Theorem C's statement already contains the anchored special case t = 0
("no packing in a square of side L < U has δ ≤ 3/100, D4 acting on [0,L]² or on [0,U]²"); the a3a lemma is the
same argument with a general t ∈ [0, U−L]². BEWIESEN given C(i)/x(i) — accepted.

**Use of Theorem C(i)/x(i) and Def. 4.1.** Exact statements quoted from `semi_e1.tex` (lines 118–125, 437–445):
"Let P be a packing of 17 closed unit squares in [0,U]² with δ(P) ≤ 3/100 (D4 acting on [0,U]²) and let (g,π) attain
δ(P). Then gP ∈ Fam." No further hypothesis on P (no tightness, no wall contact, non-core squares free). Def. 4.1:
sup-norm on centres, |·|_{π/2} on angles, D4 acting on the container, π injective, container never rescaled.
The handover applies the theorem to P' = P + t_L ⊂ [0,U]² with the container [0,U]² — exactly the theorem's setting;
the anchoring is respected because P' is measured in [0,U]² without rescaling. Only part (i) is used. Status
inherited: BEWIESEN modulo VERIFIZIERT-EXAKT, with STRUT-4 (VERIFIZIERT-EXAKT, [S4]) and SLIDE-4 (discharged) —
not re-reviewed here (rv-semi-e1 covered Theorem x). Accepted.

**Frame element commuting with the centred placement.** Φ_L(T − x) = U − Φ_L(x) and Φ_L commutes with the swap;
checked algebraically. The D4 tables of path A (matrices), path B (swap/flip flags) and the README were compared
element by element, including det: identical. My own D4 (compositions of S: (x,y)→(y,x) and F: (x,y)→(T−x,y),
det = (−1)^#generators) reproduces all 8 elements and passes/fails the same requests (Section 5). Accepted.

**Affine-in-X-and-L corner argument.** e(X,L) = XL/T + (U−L)/2 − a is bilinear, hence convex in each variable
separately; the maximum of |e| over [X0,X1] × [L_min, U] is attained at one of the four vertices. The true range is
L ∈ (4.66001, U), covered by the closed [L_min, U] with L_min = 466001/100000; nothing is needed for L ≥ U. The
endpoint L_min is Kleddamag's bound (EXTERN) — see finding S1. Accepted.

**13-core restriction, labelling, injectivity.** π(i) := the square whose scaled image is the (unique, n = 1)
square of class κ(i); distinct classes give distinct squares by the node semantics ("alle verschieden"), so π is
injective; squares 2, 4, 9, 13 never enter δ. FRAMEWORK §5 says "genau n_k Quadrate"; the handover only uses
"at least n_k, distinct", which is weaker, so the leaf conclusion is at least as strong as needed. Accepted.

**Angle representative, sign sets, half-angle chain semantics.** Verified against the frame programme itself:
`interval_lp.make_intervals(0, 20711/50000, 1/6000)` gives exactly 2486 intervals with a_k = k/6000 and
b_k = min((k+1)/6000, THI) (re-computed here, exact); slice [k0:k1] ⇒ tan(|θ|/2) ∈ [k0/6000, min(k1/6000, THI)],
k1 exclusive, as both leaf types assume. `basin_match.in_class` reduces θ to (−45°, 45°] and takes sign(θ), θ = 0 in
both signs (FRAMEWORK §5). Sign convention: `pair_overlap.angle_boxes` negates sin for sign −1 with normals
(c, s), (−s, c), i.e. u = (cos θ, sin θ) — the same convention as `e1_exact.json` ('square': u = (cos, sin),
v = (−sin, cos)) and as g10's `ratgeom.py`. A mirrored convention would have been fatal for both leaves; it is
excluded. Since (A) forces b < tan(π/8), every square in a passing class has |θ| < 45°, the representative is unique
and g maps it to det(g)·θ. Accepted.

**The two checker paths and negative controls.** Re-run: `run_tests.py` 513/513, exit 0 (15.4 CPU-s); JS third path
`js_crosscheck.py` exit 0 (86 CPU-s); FLOAT cross-check 300 nodes (see STATE.md). Path A's arb comparisons were
tested: they return True only when certain and False when undecided (ball [1 ± 0.05] vs 1.02: both `<=` and `>=`
False), so an undecided position test fails conservatively. Path B's tangent windows are monotone in the safe
direction (checked: (τ−ρ)/(1+τρ) decreasing in ρ, increasing in τ; tan lower bound x + x³/3 + 2x⁵/15). Both paths
share `normalize()` (structural checks, label→class mapping) and `chain_a/chain_b`; the JS path and my checker do
not. Accepted.

### 1.3 Findings (A)

- **A-S1 (serious, structural — shared with B).** The leaf needs Kleddamag's L > 4.66001; without a lower bound near
  U the centring term (U−L)(U/2−1/2)/U exceeds r (with the trivial L > 4 it is 0.27 ≫ 0.03; the leaf needs
  L_min ≳ 4.6). FRAMEWORK §0 states that Kleddamag's theorem is *not* needed by the frame programme. Either the final
  theorem declares "s17 ≥ U modulo Kleddamag's bound (certificate SHA-256 280af3d4…, exactly replayed by the cloud and
  by Astra)", or the frame programme supplies its own bound (FRAMEWORK §8 item 4: a class B&B at a target T' < U).
  Not a defect of the leaf; it changes the dependency list of the whole proof.
- **A-M1 (minor, integration).** `bnb2_adapter.residual_nodes` selects `status == 'residual'`. A live `bnb2.py` run
  directory (`b2-crossover/runs/dyn_burns`: 90 nodes, results only `split`) yields 0 nodes and `--batch` reports
  VERDICT FAIL with "residual_nodes 0" — silently checking nothing. The bnb_certify replay directory
  (`dyn_burns_replay`) does carry `residual` (12 leaves, all FAIL here, as they must). The leaf type must be wired
  into `bnb_certify` (replay) and must treat "0 nodes" as an error, not as a verdict.
- **A-M2 (minor).** Paths A and B share the structural front end and the chain-endpoint helpers; a bug there would
  affect both. Mitigated by the JS path (495/495) and by my checker (25/25 agree). Recommend that the JS path
  becomes part of the leaf's acceptance (three verdicts), or that the structural part is duplicated.
- **A-M3 (minor).** `--batch` aggregates: VERDICT FAIL if any residual leaf fails, PASS certificates only for
  passing leaves. Fine for a leaf type, but the cloud must consume the per-node `certificate_request`, not the
  batch verdict.
- **A-D1 (doc).** FRAMEWORK §8 (handover to SEMI-E1 with the anchored estimate and the factor 2.34) is superseded
  by the centred placement; the SCHNITTSTELLE radii 0.02389/0.02789 are valid but not sharp (a3a's correction is
  right: I re-derived the square-1 threshold X1 = 0.52397926555063042… = T/(2U) + 0.0239792655506304). §0
  ("about the origin") and §8 ("about the centre") describe the same map λc = λ(c − L/2) + T/2; no discrepancy.
- **A-D2 (doc).** res_deg = 2° does not guarantee (A) (windows ±1.7189° / ±1.9481°); B2's recommended 1° is fine.
- **A-D3 (doc).** The README's "no other hypotheses" list should also name the FULL chain and T as inputs of the
  node semantics, and state that any L_min ≤ 466001/100000 is accepted (smaller L_min = stricter test; verified:
  L_min = 4.62 is accepted and then fails the wall squares, both checkers agree).

### 1.4 Verdict (A): ACCEPT with repairs (A-S1 declaration; A-M1 integration; A-M2 optional).

---

## 2. Leaf type (B): g10 node test (b2-crossover on the g10 engine)

### 2.1 What a g10 chain certificate proves
Theorem CHAIN (`local_tables.tex`, with Lemma TIGHT): for a labelled box B0 — for each of the n squares a centre
box [X_i ± rx_i] × [Y_i ± ry_i] in the *absolute* coordinates of [0,L]², an angle window
[φ_i0 + elo_i, φ_i0 + ehi_i] of length ≤ 3/2 < π/2 around a Pythagorean reference, a square belonging to the window
if *some* representative of its angle mod π/2 lies in it — no packing of the n squares with side L ≤ T_g has all
its squares in B0. Rows: WALL (both walls per axis, the far walls through the LP variable L) for all squares,
PAIR-LIN / PAR2 for forced pairs (other options re-proved impossible by the interval FORCE test), branching over
the options of unforced pairs; leaves closed by exact weak-duality bounds > T_g or Farkas values > 0; box reductions
by the same duals with L ∈ [0, T_g]. All 17 squares are present (rattlers just have larger boxes); no D4 normal
form is applied by the certificate (the "one D4 normal form" remark in the conventions only says that squares are
not folded individually) — the node test uses g = id and the identity labelling class i ↔ square i, which is
legitimate because B0 is built *from* the node. I re-read Lemmas OCT, WALL, CHORD, PAIR-LIN, PAR2, FORCE, TIGHT
and the CHAIN theorem: the proofs are correct (PAIR-LIN: cos e·X ≤ X + (w²/2)max(0,−X_L), sin e·Y ≤ eY + |e|³|Y|/6,
McCormick; PAR2: H(δ) ≥ 1 + |δ|/2 − δ²/4 − |δ|³/12 on |δ| ≤ π/2, needs D ≤ 3/2). All rows are valid relaxations,
so infeasibility of the relaxation excludes every packing in B0 with L ≤ T_g.

**Target.** T_g = U_hi = 6516737830346070288263373431971037812025159 / 2^140 is exactly the upper end of the
U isolating interval in `e1_exact.json`; P_L(U_hi) > 0 and P_L(cU) < 0 (exact), so U < U_hi (strictly), and
U_hi < T (T − U_hi = 4.8·10⁻¹⁷). VERIFIZIERT-EXAKT (own computation). Hence a certificate with target U_hi excludes
every packing of the node with L ≤ U_hi, in particular every L < U: the conclusion L > U_hi > U is strict.

### 2.2 Containment and back-scaling
A packing at side L realising the node has centres c = c^T·L/T with c^T in the class box and, by Kleddamag,
L ∈ (4.66001, T]. `g10_nodebox.node_box` and `g10_contain_exact.py` use [x0·L_min/T, x1] ⊂ [X − rx, X + rx]; this is
the exact union over L ∈ [L_min, T] provided x0, y0 ≥ 0 (true for every bnb2 box, which lies in [0,T]², but not
asserted: B-M2). Boxes are closed on both sides and compared with ≤ in exact rationals (two paths: Fractions vs
integer cross-multiplication). Angles: each sign gives the piece s·[2 atan a, 2 atan b]; the piece, shifted by some
multiple of π/2, must lie in the window, decided with certain comparisons in arb (200 bits) and in mpmath.iv
(256 bits); the wrap-45 case (both signs, k1 = 2486, k0 > 0) is handled by shifting the negative piece by +π/2 —
I checked that this makes [2 atan a, 90° − 2 atan a] contiguous, and my own checker searches all shifts
m ∈ {−3..3} without a special case and agrees. Both signs with k0 > 0 and k1 < 2486 give two pieces; the window is
their hull (a superset, sound). The same scaling c^T = (T/L)c as in (A) (FRAMEWORK §0) is used. Accepted.

### 2.3 Rattlers and the 3/2 rad limit
A free rattler class (both signs, k0 = 0, k1 = 2486) has the angle set (−45°, 45°] = the whole period; its window
is 90.0013° = 1.5710 rad > 3/2. The checker rejects such a certificate ("B0 angle range of 7 too long"), and PAR2
would need D ≤ 3/2. **The primary does not enforce the limit**: `runs/g10_rattler.jsonl` records `ok: true` for
`rat_Burns_R0.15_A45` and `rat_M2_R0.15_A45` (windows 45.0006°), and `g10_nodebox.certify` wrote their certificates;
`check_chain.py` rejects both (re-run here). B2's report correctly presents the two-piece solution instead: pieces
[0, 2306) and [2301, 2486) (both signs) — I verified that they cover FULL exactly with an overlap of 5 chain
intervals, that each piece's certificate is accepted by `check_chain.py` and by my own checker, and that the second
piece is the wrap-45 case. Integration consequence: a node with a full-period class cannot be certified as is; one
bnb2 split (a sign split gives two single-sign classes [0°, 45°] of width 0.785 rad, or a chain split at an index
k ∈ [≈2100, 2361]) is required first, and the B2 rules "no sign split for k0 = 0" and "do not split beyond res"
must not block it (B-S1, B-M4). "Rattler angles > 85°" listed as open in B2 is therefore closed by the piece
construction, provided the split is made by bnb2 and replayed by bnb_certify.

### 2.4 Checker independence and what it re-derives
`check_chain.py`/`check_node.py` import nothing from `src/`; they take from the certificate only the stored lines,
the forced groups, the tree structure and the multipliers, and re-derive: line validity (CHORD: endpoints + kinks),
impossibility of every non-chosen option (own interval FORCE test), the LP rows from the lemma formulas, every
tightening bound, Farkas value and leaf bound by exact weak duality with L ∈ [0, T], the box chain (next box ⊇
proven ranges, same reference angles), the option cover at every branch, and `target`/`Lmax` ≥ requested target;
root certificates with `choices` are rejected. Multipliers are floats in the files and are converted exactly; any
y ≥ 0 gives a valid bound, so this is harmless. Shared with the primary: the tex lemmas, the row-naming convention,
`e1_exact.json` (localised leaves only, unused by the node test). Both are Python (arb vs mpmath.iv). My
`own_g10_check.py` is a third implementation written from the tex; it agrees on 8/8 certificates and rejects all
negative controls (Section 5). Independence: adequate.

### 2.5 Negative controls
B2's "target T + 0.01 rejected 37/37" is rejected by the format line `certificate target below requested target`
only; the dual arithmetic is never exercised (B-M1). Strong NC done here: certificate `target` and final `Lmax`
raised to T + 1/100 and the checker run with that target → rejected by 225 / 96 / 712 arithmetic failures
(tightening bounds no longer certify; my checker: "next box misses proven range"). Corrupted wall-line intercept
(+1/1000) → rejected ("final: wall line 0"; own checker "wall line 0/0 invalid"). L_min = 4.6198 → containment
fails for all 17 squares in 16/16 certificates (both paths; own checker agrees). B2's "enlarged node p + 0.02"
NC (36/36) was not re-run; the L_min NC covers the same mechanism.

### 2.6 Findings (B)

- **B-S1 (serious, integration).** The primary's `ok` flag is not the certificate: the primary accepted
  full-period windows (> 3/2 rad) that the checker rejects. The leaf type must be defined as
  "`check_chain.py` exit 0 on the stored certificate AND `g10_contain_exact.py` exit 0 (both paths) on the replayed
  node classes, with the same L_min and target recorded in the leaf record"; the primary's result is never
  sufficient. B2 recommends this; it must be a hard rule in `bnb_certify`.
- **B-S2 (serious, structural — same as A-S1).** Kleddamag's bound enters through L_min in the back-scaling; with
  L_min = 4 the back-scaled boxes are ~14% wide and no chain closes. Declare or replace.
- **B-M1 (minor).** Weak negative control (format only); use the strong NC above (raise `target` and `Lmax` inside
  the certificate) and a multiplier/line corruption NC in `verify_nodecerts.py`.
- **B-M2 (minor).** `g10_contain_exact.py` should assert x0, y0 ≥ 0 (the formula [x0·L_min/T, x1] is wrong for
  negative coordinates) and `len(classes) == 17` (it checks `== cert['n']` only; n < 17 would still be sound but
  n ≠ 17 indicates a broken node).
- **B-M3 (minor).** The node ↔ certificate link is by file name; the certificate should carry a hash of the node's
  classes, L_min and T so that a replayed leaf can be matched unambiguously (the checker prints `B0_sha256` only).
- **B-M4 (minor, integration).** Full-period classes need one split before the node test (Section 2.3); this
  interacts with B2's "no sign splits at k0 = 0" rule.
- **B-D1 (doc).** "one D4 normal form" in the conventions should be reworded: the certificate applies no
  symmetry reduction; the node test uses g = id.
- **B-D2 (doc).** State in B2_FUER_CLOUD that U_hi is the upper end of the U isolating interval and that the
  conclusion is L > U_hi > U (already in the tex).
- **B-D3 (doc).** The 12 residual leaves of `dyn_burns_replay` are closed via containment in the *root's*
  certificate (verified 12/12, both paths, and one leaf with my checker); this "inherit the ancestor's certificate"
  step should be an explicit leaf rule (containment of the leaf's classes in the ancestor's B0), not a remark.

### 2.7 Verdict (B): ACCEPT with repairs (B-S1 hard rule; B-M1/M2/M3/M4; declaration B-S2).

---

## 3. Cross-cutting remarks
- Both leaf types are *per-node* statements. Tree coverage, exact split replay and the D4 handling of the frame
  patterns stay with `bnb_certify`; nothing here certifies that the residual nodes plus certified leaves cover all
  E1-pattern packings.
- Both leaves conclude "no packing with L < U realises the node"; (B) even gives L > U_hi. Neither needs anything for
  L ∈ [U, T]. E1-containing nodes are correctly never closed by either (SEMI: E1 boxes pass but that is not a
  contradiction for L = U; g10: E1 0/7).
- B2's recommended order (empty/Lemma C → SEMI for all-n=1 E1/L3 nodes → g10 node test → library → capped LP) is
  consistent with both leaves' preconditions (SEMI: 13 core classes n = 1; g10: all 17 classes n = 1 and every
  angle window ≤ 3/2 rad).

---

## 4. Re-runs (all `nice -n 15`, one process at a time, CPU from `/usr/bin/time`)

| what | result | CPU |
|---|---|---|
| a3a `tests/run_tests.py` | 513/513, exit 0 | 15.4 s |
| a3a `code/wall_touch.py` | exit 0, 12 zero / 40 positive, NC 4/4 | 1.6 s |
| a3a `code/allowance.py` | exit 0, ρ_unif(17/500) = 0.0279925874908018 | 0.6 s |
| a3a `tests/js_crosscheck.py` (Node.js path) | JS_CROSSCHECK PASS, exit 0 | 86 s |
| a3a `tests/float_crosscheck.py 300` | 300/300 agree (137 PASS / 163 FAIL), 1096 interior samples, 0 violations, exit 0 | 7.5 s |
| g10 containment boundary probe (class 0 of `syn_Burns_p0.05_a1_c` sits exactly on the B0 edge, slack 0) | at the edge PASS; edge + 10⁻¹² FAIL{0} — both paths and own checker | ~3 s |
| a3a `--batch` on the 4 native bnb2 runs (r = 3/100) | each: 7 residual leaves, 1 PASS (g = id/ma/mx/r270), 6 FAIL | 3.5 s |
| a3a `--batch` on `dyn_burns_replay` (12 real residual leaves, r = 17/500) | 0/12 PASS (correct: Burns is not E1) | 0.5 s |
| a3a `--batch` on live `dyn_burns` | 0 residual nodes found (A-M1) | 0.1 s |
| g10 `check_chain.py` on 16 node certificates | 15 accepted, `rat_Burns_R0.15_A45` rejected (angle range > 3/2) | 73 s (with NCs) |
| g10 `g10_contain_exact.py` on the 16 | 16/16 PASS both paths; NC L_min 4.6198: 16/16 FAIL (all 17 squares) | incl. |
| g10 NC target T+0.01 (B2 style) | 16/16 rejected, by the format line only | incl. |
| g10 strong NC (target + Lmax raised inside the cert), 3 certs | 3/3 rejected: 225 / 96 / 712 failures | ~8 s |
| g10 NC corrupted wall line, 3 certs | 3/3 rejected | ~6 s |
| 12 residual leaves of `dyn_burns_replay` ⊂ root certificate B0 | 12/12 both paths | ~3 s |
| exact: U_hi vs U vs T; `make_intervals` | U < U_hi < T; 2486 intervals, endpoints as assumed | <1 s |

## 5. Own spot-checkers

**`own_semi_check.py`** (mpmath.iv 300 bits; E1 K-elements by interval Horner on the t0 isolating interval whose
sign change is re-checked exactly; D4 from generators; positions at 4 corners × {L_min, U}; angles by the direct
test det(g)·s·[2 atan a, 2 atan b] ⊂ [ψ_i − r, ψ_i + r] with 2 atan t = atan2(2t, 1 − t²)). Results, all
consistent with `check_semi_handover.py` (same verdict and same failing squares):
- a3a requests: `pass_e1_box` PASS, `fail_wrong_g` FAIL on {0,1,3,5,6,7,8,11,12,14,15,16}, `inputerr_r` error;
  the 4 native bnb2 PASS certificates (g = id, ma, mx, r270): PASS.
- 16 adversarial cases (`runs/semi_adv/`): base PASS; the published target rectangles for r = 3/100 and 17/500 as
  class boxes PASS; square 1 x-upper +2·10⁻⁶ FAIL{1}; square 8 x-lower −2·10⁻⁶ FAIL{8}; K0−1 FAIL{0}; K1+1 FAIL{7};
  sign +1 / both signs on square 0 FAIL{0}; g = mx on the E1 node FAIL; the mx-mirrored node with g = mx PASS;
  L_min = 4.65 FAIL (wall squares); L_min = 4.62 accepted and FAIL; non-injective labelling FAIL/ERROR; n = 2
  FAIL/ERROR; the 17/500 rectangles at r = 3/100 FAIL. 16/16 agree.
- Exact threshold of square 1 (a_x = 1/2 exactly): X1 = 0.52397926555063042… computed with 60 digits; at
  X1 ∓ 10⁻¹² both checkers give PASS / FAIL{1}.

**`own_g10_check.py`** (containment with Fractions + mpmath.iv and shift search; certificate: CHORD line checks,
FORCE tests, WALL/PAIR-LIN/PAR2 rows rebuilt from the lemma statements, weak-duality bounds and Farkas values in
exact rationals, chain steps, final tree). Results: `syn_Burns_p0.05_a1_c`, `dyn_burns_root`, `syn_M2_p0.05_a1_c`
(min leaf bound 4.675815), `syn_Burns_p0.05_a2_c` (10 steps, min leaf bound 4.675709 — the tightest margin,
1.8·10⁻⁴ above U_hi), `syn_Cantrell_p0.1_a1_c`, `allvar_BA001`, `rat_Burns_R0.15_A42_O0`, `rat_Burns_R0.15_A3_O45`:
8/8 containment and certificate OK (0.7–7 CPU-s each); residual leaf `resid__0_0_1_0…` vs root certificate OK.
NCs: strong target → rejected; corrupted wall line → rejected; L_min 4.6198 → containment fails; node box
enlarged by 10⁻¹² beyond the B0 edge → containment fails (the unperturbed box touches the edge exactly and passes). 4/4.

## 6. Files
`REVIEW.md` (this), `STATE.md`, `RESULT.md`, `own_semi_check.py`, `own_g10_check.py`, `make_semi_adv.py`,
`runs/` (logs, `g10_rerun.jsonl`, `semi_batch_*.json`, `semi_req/`, `semi_adv/` with `_expected.json` and
`_results.json`, `nc/`).
