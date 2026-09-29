# Handover checker: Step 2c residual node → SEMI-E1 (A3a, 29 Sep 2026)

For the cloud session (frame programme, Step 2c). This checker decides **exactly** whether a residual node of
the untied class B&B (`bnb2.py`) can be closed by SEMI-E1 Theorem C(i) (r = 3/100) or Theorem x(i)
(r = 17/500). The mathematics is in `tex/handover_semi.tex`. The interface draft is
`phase2/SCHNITTSTELLE_2c_E1.md`. All numbers below are exact or enclosed; status labels as in the programme.

## 1. What PASS means (exact statement)

**Theorem (handover).** Status: BEWIESEN modulo the inputs listed under "Hypotheses".

Let N be a node, with its classes at side T = 4675530093604551/10^15. The node claim is the following. After
scaling to side T, a packing P contains distinct squares Q_k with Q_k in class k (n_k of them per class k).
The scaling multiplies centres by T/L about the origin and keeps angles (FRAMEWORK §0).

The checker is given:

- an injective map κ from the 13 core labels C = {0,1,3,5,6,7,8,10,11,12,14,15,16} to classes of N with n = 1;
- a frame element g ∈ D4;
- r ∈ {3/100, 17/500};
- L_min ≤ 466001/100000.

It returns PASS if and only if both implementations certify the following for every i ∈ C:

- **(P) Position.** Let [X0,X1]×[Y0,Y1] be the g-image (acting on [0,T]²) of the centre box of κ(i). Then for
  X ∈ {X0, X1} and L ∈ {L_min, U}, |X·L/T + (U−L)/2 − a_i,x| ≤ r. The same holds for Y and a_i,y.
- **(A) Angle.** The g-image of the class angle set lies within r of θ_i^E1 modulo π/2. The test uses exact
  half-angle tangents:
  - if ψ_i = 0: b ≤ tan(r/2);
  - otherwise: det(g)·signs = {sign ψ_i}, tan((|ψ_i|−r)/2) ≤ a and b ≤ tan((|ψ_i|+r)/2).

  Here [a, b] = [a_k0, b_(k1−1)] is the chain range of the class.

**Conclusion.** Then **no packing of 17 unit squares in a square of side L < U realises N.**

**Hypotheses (all used, nothing else).**

1. SEMI-E1 Theorem C(i) for r = 3/100, or Theorem x(i) for r = 17/500
   (`phase2/S1/s13-semi/tex/semi_e1.tex`).
   - Both are BEWIESEN modulo VERIFIZIERT-EXAKT.
   - SLIDE-4 is discharged; STRUT-4 is an input.
   - Theorem x was reviewed (rv-semi-e1).
2. The E1 data `phase1/shared/e1_exact.json` (LOCAL-E1 Prop. 3.3, VERIFIZIERT-EXAKT).
3. Kleddamag: no packing with L ≤ 4.66001 (external; exactly replayed by the cloud session and by Astra).
4. The node semantics of FRAMEWORK §5 and the scaling of §0 (c^T = (T/L)·c, angles unchanged).

**Proof sketch.** See `tex/handover_semi.tex`, Theorem 6 (handover).

1. **Wall-touch lemma (VERIFIZIERT-EXAKT, `code/wall_touch.py`).** The E1 core touches all four walls:
   - x = 0: 1, 6, 15;
   - x = U: 5, 11, 14, 16;
   - y = 0: 11, 12;
   - y = U: 1, 10, 14.

   So every member of Fam touches all four walls.
2. **Translation lemma.** For L < U and t ∈ [0, U−L]², P + t is a packing in [0,U]² with δ(P+t) > r. If
   δ(P+t) ≤ r, then Theorem C(i)/x(i) would put g′(P+t) in Fam, and Fam touches all walls, but P + t misses
   one wall of each pair.
3. **Centred placement.** Use t_L = ((U−L)/2, (U−L)/2) and Φ_L(x) = x·L/T + (U−L)/2. Then
   Φ_L∘g_T = g_U∘Φ_L: the frame element commutes with the centred placement.
4. **Corner test suffices.** e(X, L) is affine in X and affine in L, so |e| is maximal at a corner of
   [X0,X1] × [L_min, U].
5. **Conclusion.** (P) and (A) give δ_{g,π}(P + t_L) ≤ r, which contradicts step 2. L ∈ [L_min, U) by
   Kleddamag.

**What PASS does NOT mean.**

- The node is not claimed empty for L ∈ [U, T]. E1 itself realises E1-centred boxes; nothing needs to be shown
  there, because the target is s17 ≥ U.
- It says nothing about the B&B cover. It does not show that the residual nodes plus the certified leaves
  cover all packings with the E1 frame pattern; tree replay stays with `bnb_certify.py`.
- It says nothing about squares 2, 4, 9 and 13. Their classes may be anything, including n ≥ 2.
- It is not unconditional. It inherits the status of SEMI-E1 C(i)/x(i) and of Kleddamag's bound.
- It does not mean that P itself (anchored) has δ(P) ≤ r. Only the centred placement P + t_L is measured.
- A FAIL only means that this (g, κ, r) does not certify the node. Use `--search` to try all g and all
  labellings.

## 2. Files

| file | content |
|---|---|
| `code/check_semi_handover.py` | the checker: shared structural front end, PATH A (python-flint/arb), PATH B (fractions only), search, batch, CLI |
| `code/bnb2_adapter.py` | bnb2 node (in memory or `events.jsonl`, status `residual`) → handover node JSON |
| `code/e1a.py`, `code/e1b.py` | E1 data, path A (flint: t0 isolated by flint, arb at 400 bits) and path B (Fraction K-arithmetic, rational interval Horner) |
| `code/wall_touch.py` | exact wall-touch lemma, two paths, 4 negative controls |
| `code/allowance.py` | exact uniform radii and per-square allowance table, two paths |
| `code/testnodes.py` | synthetic nodes around E1 and its D4 images |
| `tests/run_tests.py` | test suite (513 tests) |
| `tests/float_crosscheck.py` | FLOAT cross-check against direct evaluation |
| `tests/js/check_handover.mjs`, `tests/js_crosscheck.py` | third implementation (Node.js, BigInt rationals) and its cross-check over all suite requests |
| `tests/native_bnb2_node.py` | native bnb2 nodes via copies of the cloud's split/match code |
| `schema/handover_request.schema.json` | JSON schema of the request |
| `tex/handover_semi.tex`, `tex/tab_allowance.tex` | lemma, proofs, theorem, tables (LaTeX; not compiled here, no offline TeX) |
| `logs/*.json` | wall_touch, allowance, target_regions (.json/.md), tests, float_crosscheck, native_bnb2, js_crosscheck; `run_*.out/.time` = console output and CPU of the final runs |
| `tests/requests/*.json` | example requests/results (PASS, FAIL, input error, search, batch) |

## 3. Input format (`a3a-semi-handover/1`)

```json
{
 "format": "a3a-semi-handover/1",
 "node": {
   "id": "r.0.3.1",
   "side_T": "4675530093604551/1000000000000000",
   "chain": {"t_lo": "0", "t_hi": "20711/50000", "width": "1/6000", "n": 2486},
   "classes": [
     {"name": "int.x0.y1.t0", "n": 1, "box": ["x0","x1","y0","y1"], "k0": 2113, "k1": 2232, "signs": [-1]},
     ...
   ]
 },
 "labels": {"0": "int.x0.y1.t0", "1": "cTL", "3": "#7", ...},
 "g": "id",
 "r": "17/500",
 "L_min": "466001/100000"
}
```

**Class.** Each class is a bnb2 class dict unchanged:

- `box` is the closed **centre** box at side T (rational strings);
- `k0`, `k1` select the chain slice FULL[k0:k1], so the tangent range is [k0/6000, min(k1/6000, 20711/50000)];
- `signs` is a subset of {+1, −1}; the angle θ ∈ (−45°, 45°] with tan(|θ|/2) in the range and sign(θ) in
  `signs`, and θ = 0 counts for both signs.

**Optional fields.**

- `chain` may describe any `make_intervals(0, t_hi, width)`. The default is FULL. If a coarser chain is used,
  it must be declared, otherwise the indices are misread; test T9 shows that this misreading FAILs.
- `side_T`, if present, must equal T.

**Labels.** Labels are E1 numbers mapped to class names (unique in the node) or to `#index`. Labels 2, 4, 9
and 13 are ignored.

**Frame element g.** g acts on the node in [0,T]² and brings it to the E1 chart:

| g | image of (x, y) |
|---|---|
| id | (x, y) |
| r90 | (T−y, x) |
| r180 | (T−x, T−y) |
| r270 | (y, T−x) |
| mx | (T−x, y) |
| my | (x, T−y) |
| md | (y, x) |
| ma | (T−y, T−x) |

Reflections negate angles mod 90°. If a node shows E1 rotated by r90, the handover element is r270 (test T2).
The same convention as `basin_match.d4_images` is used: rotation (L−y, x), reflection (L−x, y, −θ).

**Adapter.** `bnb2_adapter.node_from_bnb2(node_dict)` converts bnb2's in-memory node.
`bnb2_adapter.residual_nodes(RUNDIR)` reads `root.json` and `events.jsonl` and returns all leaves with status
`residual`.

## 4. Calls

Use any Python with python-flint ≥ 0.9, sympy and mpmath. Here that is
`phase1/venv/bin/python`, run under `nice -n 15`.

```bash
# one request (exit 0 PASS, 1 FAIL, 2 input error, 3 paths disagree)
python code/check_semi_handover.py REQUEST.json --out RESULT.json
# find (g, labels) for a node, then verify with both paths
python code/check_semi_handover.py --search NODE.json --r 17/500 --out RESULT.json
# all residual leaves of a bnb2 run directory
python code/check_semi_handover.py --batch RUNDIR --r 17/500 --out BATCH.json
# evidence
python code/wall_touch.py; python code/allowance.py; python code/allowance.py --regions
python tests/run_tests.py; python tests/float_crosscheck.py 1200; python tests/native_bnb2_node.py; python tests/js_crosscheck.py
```

**Python API.**

- `check(request)` returns the verdict, per-square details for both paths and the failing core squares.
- `search(node, r)` returns the list of (g, labels, verdict, request).
- **Search.** For every g it runs a float prefilter, which only skips a pair when it clearly fails and never
  accepts one. It then runs the path-A test for each (label, class) with n = 1 and a bipartite matching. Every
  candidate is re-verified by `check` with both paths.
- **Batch results.** `--batch` writes the certificate request for every PASS node, so each PASS can be
  re-checked on its own.

## 5. Numbers

**Exact uniform radii.** `code/allowance.py` computes them with both paths (VERIFIZIERT-EXAKT). Take the
reference c_i = T·a_i/U, which is E1 scaled to side T. A box with every coordinate within ρ of c_i passes (P)
for **all** core squares iff ρ ≤ ρ_unif(r):

| r | theorem | ρ_unif(r) = (r − κ_max)·T/L_min | interface draft |
|---|---|---|---|
| 3/100 | C(i) | **0.0239792655506304** | 0.02389 (valid, not sharp) |
| 17/500 | x(i) | **0.0279925874908018** | 0.02789 (valid, not sharp) |

- **Constants.** κ_max = (U − L_min)(U/2 − 1/2)/U = 0.0061003319363846 and T/L_min = 1.0033304850.
- **Why the draft is not sharp.** The draft's estimate |e| ≤ δ_pos + κ_max drops the factor L/T < 1 in d·L/T.
- **Other reference.** With the unscaled a_i as reference, the radii change by 4·10⁻¹⁷.
- **Angle windows.** They are ±r: 1.718873° for 3/100 and 1.948057° for 17/500.
- **Axis squares.** k1 ≤ 90 (3/100) or k1 ≤ 102 (17/500).
- **Tilted squares.** For squares 0, 3, 5, 8 (ψ = −39.80496°, sign −1) the condition is k0 ≥ 2072 and
  k1 ≤ 2274 (or k0 ≥ 2058 and k1 ≤ 2288 for 17/500). For square 7 (ψ = +36.62379°, sign +1) it is k0 ≥ 1887
  and k1 ≤ 2086 (or 1874 and 2099). Here k1 is exclusive, as in bnb2, and both are for g = id.

**Per-square allowances.** `logs/allowance.json` and `tex/tab_allowance.tex` list ρ⁻ and ρ⁺ per coordinate.

- Squares near the middle keep r·T/U, which binds at L = U. Example: square 8 has x: −0.029936 / +0.030000.
- Wall squares have 0.023979 toward the inside and 0.030000 toward the wall (r = 3/100).

**Exact target regions (g = id).** Condition (P) is separable per coordinate. For square i it holds iff the
g-image of the class box lies inside the rectangle [c_x − ρ⁻_x, c_x + ρ⁺_x] × [c_y − ρ⁻_y, c_y + ρ⁺_y].
Condition (A) holds iff K0 ≤ k0, k1 ≤ K1 and the sign condition is met (FULL chain).

In the table the rectangles come from the exact enclosures, rounded inward to 1e−6, so they are safe for
float pre-selection; the exact checker decides. The same data is in `logs/target_regions.json`, produced by
`code/allowance.py --regions`, and test T10 checks it.

| i | x-region r=3/100 | y-region r=3/100 | x-region r=17/500 | y-region r=17/500 | chain k-window (3/100; 17/500), sign |
|---|---|---|---|---|---|
| 0 | [3.212390, 3.269486] | [3.361442, 3.418043] | [3.208377, 3.273486] | [3.357429, 3.422043] | [2072,2274]; [2058,2288], -1 |
| 1 | [0.470001, 0.523979] | [4.151551, 4.205530] | [0.466001, 0.527992] | [4.147538, 4.209530] | [0,90]; [0,102], any |
| 3 | [1.618403, 1.676206] | [2.080525, 2.139867] | [1.614403, 1.680219] | [2.076525, 2.143881] | [2072,2274]; [2058,2288], -1 |
| 5 | [3.946669, 4.001327] | [2.675323, 2.734202] | [3.942656, 4.005327] | [2.671310, 2.738202] | [2072,2274]; [2058,2288], -1 |
| 6 | [0.470001, 0.523979] | [1.470001, 1.527309] | [0.466001, 0.527992] | [1.466001, 1.531323] | [0,90]; [0,102], any |
| 7 | [1.400457, 1.457534] | [3.345841, 3.402493] | [1.396457, 1.461547] | [3.341827, 3.406493] | [1887,2086]; [1874,2099], +1 |
| 8 | [2.357016, 2.416951] | [2.768206, 2.826777] | [2.353003, 2.420951] | [2.764193, 2.830777] | [2072,2274]; [2058,2288], -1 |
| 10 | [2.298206, 2.358205] | [4.151551, 4.205530] | [2.294206, 2.362205] | [4.147538, 4.209530] | [0,90]; [0,102], any |
| 11 | [4.151551, 4.205530] | [0.470001, 0.523979] | [4.147538, 4.209530] | [0.466001, 0.527992] | [0,90]; [0,102], any |
| 12 | [3.148221, 3.205530] | [0.470001, 0.523979] | [3.144208, 3.209530] | [0.466001, 0.527992] | [0,90]; [0,102], any |
| 14 | [4.151551, 4.205530] | [4.151551, 4.205530] | [4.147538, 4.209530] | [4.147538, 4.209530] | [0,90]; [0,102], any |
| 15 | [0.470001, 0.523979] | [2.584279, 2.643460] | [0.466001, 0.527992] | [2.580266, 2.647460] | [0,90]; [0,102], any |
| 16 | [4.151551, 4.205530] | [1.470001, 1.527309] | [4.147538, 4.209530] | [1.466001, 1.531323] | [0,90]; [0,102], any |

**Maximal passable width.** It is ρ⁺ + ρ⁻, between 0.053979 (wall squares) and 0.06 for r = 3/100, and
between 0.061992 and 0.068 for r = 17/500. The draft's "at most 0.048 wide" holds only for boxes centred at
c_i: a box of width 0.05 can pass if it is placed inside the target rectangle.

**Resolution.** A class passes if its position box contains c_i with width ≤ ρ_unif in each coordinate, and
its angle range contains θ_i^E1 with width ≤ r.

- `res_pos = 0.02` is therefore enough.
- `res_deg = 2°` is **not** guaranteed to be enough: 2° > 1.7189°. A 2° range with θ_i^E1 near one end fails.
  Use res_deg ≤ 1.7° (r = 3/100) or ≤ 1.9° (r = 17/500), or keep 2° ranges roughly centred.
- The exact test is always decisive.

## 6. Evidence (29 Sep 2026)

**Wall-touch lemma.** VERIFIZIERT-EXAKT: `code/wall_touch.py`, exit 0.

- The two paths are flint half-extent and Fraction vertex-based; they agree on all 68 (square, wall) pairs.
- The core has 12 zero gaps and 40 positive gaps; the smallest positive gap is 0.58328.
- All 68 JSON vertices are reproduced exactly.
- All 4 negative controls are detected: container U − 1e−9, square 1 shifted by 1e−9, wrong half-extent,
  corrupted vertex.

**Checker.** VERIFIZIERT-EXAKT on the suite: `tests/run_tests.py`, 513/513, exit 0.

| group | tests | what they check |
|---|---|---|
| T1 | 2 | E1 poses at side T pass (both r) |
| T2 | 64 | all 8 D4 images: only the inverse element passes |
| T3 | 16 | 0.02 / 2° boxes centred on E1 pass |
| T4 | 208 | position thresholds ρ± − 0.01: pass at −1e−9, fail at +1e−9, only the shifted square fails |
| T4 | 62 | chain thresholds K0 − 1 and K1 + 1 fail |
| T5 | 30 | negative controls: wrong labels, missing squares, wrong g, r too large, n = 2, non-injective, wrong signs, oversized box, wrong side/chain |
| T5 | 3 | positive controls for the ignored squares |
| T6 | 5 | search |
| T7 | 4 | adapter |
| T8 | 4 | CLI exit codes |
| T9 | 9 | batch, chains, malformed input |
| T10 | 106 | the published target rectangles pass as a whole; widening any side by 2e−6 fails for exactly that square |

The paths never disagree.

**Third path, Node.js/BigInt.** `tests/js/check_handover.mjs` via `tests/js_crosscheck.py`, exit 0. It is
independent of both Python paths:

- own rationals and K-reduction;
- D4 as matrices about the midpoint;
- the E1 angle identities re-proved in K;
- dyadic outward rounding.

All 495 requests evaluated by the suite were re-evaluated: 163 PASS, 323 FAIL and 9 input errors, and
495/495 verdicts agree, including the failing squares. This path is a cross-check only; the verdict of
`check_semi_handover.py` is paths A+B.

**FLOAT cross-check.** `tests/float_crosscheck.py`, 1200 random nodes near D4 images of E1, 593 PASS and
607 FAIL.

- The float verdict comes from direct evaluation: placement in [0,U]² with g acting there, without the
  commuting lemma.
- 1200/1200 verdicts agree; none lies within 1e−9 of the threshold.
- 4744 interior samples of PASS boxes, 0 with δ > r.

**Native bnb2 nodes.** `tests/native_bnb2_node.py`, exit 0. It uses unchanged copies of the cloud's
`make_pattern_root.py`, `bnb.split_children` and `basin_match.match` in `code/cloud_copy/`; the sha256 hashes
are in STATE.md.

- For 4 D4 images of E1 (id, r90, mx, ma) it runs 83 E1-guided splits each from the E1-pattern root: 4 corners,
  sides (B,R,T,L) = (2,2,1,2), int with n = 6.
- The cloud's own `basin_match.match` confirms after every split that E1 lies in the kept child.
- The leaf has 17 classes. The non-core squares 2, 9, 13 and 4 stay in large classes.
- `--batch` finds the labelling and the inverse frame element (id, r270, mx, ma) and gives PASS for both r.
- The last 6 siblings of each run FAIL.

**Cost.** Search takes about 0.05 s per node and the exact two-path check about 0.014 s per request, on one
core at nice 15.

**Status of real nodes.** No real `bnb2_e1p` residual node exists yet (29.09.). All nodes above are synthetic
or native-by-construction.

## 7. Recommendation for bnb2 in the E1 region

- **Use the handover test as a leaf test.** In `evaluate`, before an LP, call `search(node, r)` or `check` on
  a stored (g, κ). If it gives PASS, close the node with status `handover` and store the certificate request.
  A node that FAILs is split further; the LP or the next handover test decides it.
- **Why res_pos/res_deg alone is not enough.** Boxes close to E1 that do not contain c_i can fail at 0.02 and
  need finer splits. The rule "res_pos/res_deg reached ⇒ residual" is therefore not enough by itself.
- **Which radius.** Prefer r = 17/500 (Theorem x(i), reviewed) for more slack. r = 3/100 is the more
  conservative dependency.
- **Centred placement.** The centred placement is optimal for E1-centred boxes: with t = λ(U−L) per
  coordinate, the deviation contains (U−L)(λ − a_i/U), and λ = 1/2 minimises the maximum over the core.
