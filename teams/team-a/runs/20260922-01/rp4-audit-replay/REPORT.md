# Claim or experiment — rp4-audit-replay (family A-RP, adversary: exact replay and geometry)

- Claim ID / approach family: `TEAM-A-R01-RP4REPLAY` / A-RP (third independent arithmetic + geometric replay of master RP3/RP4).
- Producer and immutable base commit: master, `research/master/reflected-probes-20260922/` at `c91f22d4ed1227e7af2fe79fa63b3b7825bcfff6` (files `CHORD_CORE_THEOREM.tex`, `chord_core_certificate.json`, `four_tilted_certificate.json`; producer scripts read for layout only, nothing imported).
- Status: **exact-replayed (arithmetic and geometry)**. NOT an analytic acceptance of thm:main / thm:four; the proof-logic audit belongs to `rp4-audit-analytic` and `rp4-audit-adversary`. RP3/RP4 remain `master-proof-audit-pending`; nothing here uses them as accepted.
- Exact domain and quantifiers audited: seventeen closed unit squares with pairwise disjoint interiors in `[0,L]^2`, `L <= V = 11689/2500`, unsigned tilts folded modulo quarter turns to `[0, pi/4]`; a row `(delta, beta, H)` targets D = {all tilts `<= beta`, at most m tilts `> delta`}, m = 3 (thm:main, C1-C12) or m = 4 (thm:four, F1-F13). Boundary conventions as in the theorem file: boundary contact allowed, chords are OPEN interior chords, generic phases avoid all interval endpoints on both lattices `c+S*Z` and `V-c+S*Z`.
- Exact statement replayed: for every row the producer's rational constants are valid bounds for the transcendental quantities they stand for (lower bounds for `a,b,S,Z,Z_H,Z_R`, upper bound for `E`) and every hypothesis of the instantiated theorem holds as an exact rational inequality; the five parameter controls and the oversized-spacing control fail; lem:chord's formula and interval semantics are exact; criterion thresholds in `beta` are as below; E1 lies outside every excluded domain.
- Dependencies: none accepted. Own kernel `my_kernel.py`; producer JSONs read as data.

## Summary of verdicts

| Task (BRIEF) | Result | Label |
|---|---|---|
| 1 Own kernel | Archimedes doubling pi (26 correct digits; contains the producer's Machin interval); sin/cos by halving + elementary bounds + exact double-angle; self-tests pass | PROVED (enclosure proofs in docstring) |
| 2 Replay 25 rows | **25/25 PASS**; all producer constants SAFE (slack 6e-12..1e-10; exactly 0 where E = 0); all windows recomputed EXACTLY equal to the producer's; 6/6 controls rejected, binding inequality named | COMPUTED_RIGOROUS (exact rationals; whole tilt intervals via monotone/convex enclosures) |
| 3 lem:chord geometry | 38 rational rotations 0.50°..43.60°, both signs, vertical and horizontal lines, t = 0 separately: 171,808 exact polygon-vs-formula equalities, 1,288,560 threshold-semantics checks, 1,170 wall-inset identities, 0 failures | COMPUTED_RIGOROUS per tested rotation (piecewise-linear argument makes it a continuum identity in the offset); general formula proved analytically below |
| 4 Threshold sharpness | thm:four (1/64 rad, H=1): certified for beta <= **8.285599°**, impossible for beta >= 8.285600°; thm:four (4°, 1249/1250): **8.207789°** / 8.207790°; thm:main (1/64 rad, 1): **8.285599°** / 8.285600° | COMPUTED_RIGOROUS (safe and optimistic enclosures agree to 1e-9°) |
| 5 E1 control | `L_E1 < V` (by 6.99e-5); tilts: ten exactly 0°, one 36.6238°, six 39.8050°; 7 tilts > 1/64 rad; E1 outside all 25 row domains and all 6 corollary items | COMPUTED_RIGOROUS |
| 6 Capacity enumeration | 38,340 (Vis, n) configurations per H, 15 H values: unique feasible configuration Vis = {3}, n = (4,3,3,3) | PROVED (finite exhaustive) |
| extra: tex vs JSON | LaTeX structurally balanced (no engine installed; checked environments, labels, braces); all 251 table constants equal the JSON rationals exactly | COMPUTED |

Overall (arithmetic/geometry only): thm:main rows **SOUND as certificates**; thm:four rows **SOUND as certificates**. Any remaining risk is analytic (proof logic), not arithmetic.

## Work log

- Read WORKER_RULES, AGENTS, PROBLEM, STATUS (ten corrections), PROTOCOL, claims.json, templates, PLAN, FAMILIES, APPROACHES, spawner prompt, BRIEF, CHORD_CORE_THEOREM.tex, both JSONs, AUDIT_PROMPT, producer REPORT; producer scripts read for layout only.
- `my_kernel.py` self-test PASS. `replay_rp.py`: 25/25 PASS, 6/6 controls rejected.
- `chord_geometry_check.py` PASS (a primitive-triple filter first dropped the (229,1) rotation at 0.5004°; removed, non-primitive triples are still exact rotations).
- `threshold_scan.py`, `e1_control.py` (fixed the exact-zero-tilt case: E1 has ten axis-parallel squares with sin = 0 exactly), `capacity_enum.py`, `tex_consistency_check.py`: all PASS.

## Proof or certified construction

### Kernel (Task 1) — `my_kernel.py`

pi: for n = 2^k, `n sin(pi/n) < pi < n tan(pi/n)` (from `sin t < t < tan t` on (0, pi/2): `d/dt (t - sin t) = 1 - cos t > 0`, `d/dt (tan t - t) = tan^2 t > 0`). `sin(pi/2^k), cos(pi/2^k)` from `sqrt(1/2)` by exact half-angle formulas, each square root enclosed with `math.isqrt` (`isqrt(z)^2 <= z < (isqrt(z)+1)^2`). k = 45, denominators 10^90. Result `3.14159265358979323846264337910.. < pi < 3.14159265358979323846264339162..` (width 1.25e-26), inside the brief's bracket and containing the producer's interval.

sin/cos of rational `x in [0, 6/5]`: `y = x/2^48`; `y - y^3/6 <= sin y <= y`, `1 - y^2/2 <= cos y <= 1 - y^2/2 + y^4/24` (four integrations of `cos <= 1`); then 48 exact doublings `sin 2y = 2 sin y cos y`, `cos 2y = cos^2 y - sin^2 y`, outward rounding to 10^-70, non-negativity asserted at every step. Widths ~1e-28 (radian arguments), ~5e-28 (degree arguments, limited by pi). Degrees: `x in [d*pi_lo/180, d*pi_hi/180]`; `w = cos + sin` increasing on `[0, pi/4]` (`w' = cos - sin >= 0`), so `w(t) in [w(t_lo), w(t_hi)]`.

### Enclosure directions in the replay (Task 2)

- `ell_t(w) = w - t(w^2-1)`: `ell_t' = 1 - 2tw < 0` for `w >= 1, t > 1/2` (both `H` and `R = V-4H > V-4 > 1/2`): decreasing; lower bounds for `S_A = ell_H(w(delta))`, `2Z = ell_R(w(beta))`, `2Z_H = ell_H(w(beta))`, `2Z_R = ell_R(w(beta))` are the values at the upper enclosure end.
- `e_t(w) = 1 - w + t(w^2-1)/2` convex (`e_t'' = t`): max at an endpoint; min at least `min(endpoints) - t (w_hi-w_lo)^2/8`. `E >= max(0, e_H(w(delta)) [, e_R(w(beta))])` checked against the endpoint maximum. In every F row `e_R(w(beta)) < 0` (recorded), so `E` is determined by `e_H(w(delta))`.
- `a = 1/w(delta) >= 1/w_hi`, `b = 1/w(beta) >= 1/w_hi`. Then all theorem inequalities are rational comparisons; margins recorded with the producer's constants and with my tightest safe constants (enclosure ends rounded outward to 10^-40).

Producer constants vs my enclosures (`replay_rp.json` -> `constants`): every lower-bound constant <= my lower end, every `E` >= my upper end. Minimal slacks: `b` 5.9e-12 (F13), `Z` 1.4e-11 (C3), `ZR` 1.2e-11 (F11), `ZH` 1.8e-11 (F13), `S` 4.4e-11 (C5), `A_core_lower` 3.9e-11 (F7), `A` 5.0e-11 (C11), `a` 9.1e-11 (F4), `B` 7.6e-11 (C3); `E` slack exactly 0 for C11, C12 (`E = 0`, `e_H(w(delta)) < 0`), otherwise 6e-12..1e-9. `R = V - 4H` exact in all rows.

Windows: every C row's `(max(L1,L2), min(U1,U2))` from the producer's constants equals `(window_lower, window_upper)` exactly; every F row's `(c_-, c_+)` equals `(cmin, cmax)` exactly and the S-interval `(spacing_lower, spacing_upper)` is reproduced exactly. Widths (decimal display of exact rationals; producer constants / my tight constants):

| row | producer | mine | row | producer | mine |
|---|---|---|---|---|---|
| C1 | 0.000182707 | 0.00018271047 | F1 | 0.000182707 | 0.00018271047 |
| C2 | 0.000265123 | 0.00026512641 | F2 | 0.000265123 | 0.00026512641 |
| C3 | 0.0000413735 | 0.00004137456 | F3 | 0.0000413735 | 0.00004137456 |
| C4 | 0.000310614 | 0.00031061601 | F4 | 0.000310614 | 0.00031061601 |
| C5 | 0.0003246255 | 0.00032462896 | F5 | 0.0001849825 | 0.00018498577 |
| C6 | 0.00019689 | 0.00019689084 | F6 | 0.000103713 | 0.00010371450 |
| C7 | 0.000114554 | 0.00011455733 | F7 | 0.000107657 | 0.00010765774 |
| C8 | 0.000112023 | 0.00011202374 | F8 | 0.0001036585 | 0.00010366130 |
| C9 | 0.000098842 | 0.00009884444 | F9 | 0.0001274085 | 0.00012741111 |
| C10 | 0.00008463 | 0.00008463313 | F10 | 0.0001428015 | 0.00014280325 |
| C11 | 0.000091164 | 0.00009116590 | F11 | 0.00005346 | 0.00005346206 |
| C12 | 0.000022464 | 0.00002246636 | F12 | 0.0000883365 | 0.00008833702 |
|  |  |  | F13 | 0.000012672 | 0.00001267217 |

Smallest margins over all rows (producer constants): `S <= ell_H(w(delta))` 3.17e-6 (F13); `W` nonempty 1.27e-5 (F13); covercond 2.25e-5 (C12); zonecond 4.14e-5 (C3); `S <= ell_R(w(beta))` 1.16e-4 (F13); pins ordered `2+3b <= V` 3.0e-4 (C12); chain `2+a+2b > V` 2.18e-2 (C7). Exactly-zero margins are binding window endpoints (`c_+ = S` in F13, `c_- = V-1+E-3S` in F1); `c < S` and `q_3 > V-1+E` still hold strictly because `c` is interior to `W`. Every condition and margin is in `replay_rp.json`.

Controls (all rejected; binding inequality, identical with my constants):
- thm:main N1 (1/64 rad, 8.29°, H=1): zonecond `2+5b/2+Z > V+E` fails (-1.44e-4).
- thm:main N2 (4.5°, 8.14°, H=1): covercond `4S > V-1+E` fails (-2.67e-3).
- thm:main N3 (5°, 7.46°, H=473/500): zonecond fails (-2.79e-4).
- thm:four N1 (1/64 rad, 8.29°, H=1): S-independent pair `V-1+E-3S < P_3^- + Z_R - 3S`, i.e. `2+5b/2+Z_R > V+E`, fails (same inequality as thm:main's zonecond).
- thm:four N2 (4.4°, 8.20°, H=1): S-interval empty: `S > V-2+E-3b/2-Z_H` (from `V-1+E-3S < P_2^- + Z_H - 2S`) exceeds `S <= ell_H(w(delta))`.
- F1 with `S = A_core_lower`: `S <= ell_R(w(beta))` (eq:visibility) fails: 0.984257382 > 0.941027886.

### lem:chord (Task 3) — analytic derivation and exact check

Square `{|x cos t + y sin t| <= 1/2, |-x sin t + y cos t| <= 1/2}`, `c = cos t >= q = sin t > 0`. At `x = u` the two constraints give y-intervals of lengths `1/q`, `1/c`; the second is inside the first iff `(1/2+uq)/c <= (1/2-uc)/q`, i.e. `u <= (c-q)/2` (chord `1/c`); for `(c-q)/2 <= u < w/2` the chord is `(1/2-uc)/q - (-1/2+uq)/c = (w/2-u)/(cq)`; for `u >= w/2` the line misses the interior. `chord >= H` on the sloped piece iff `u <= w/2 - Hcq = ell_H(w)/2` (using `2cq = w^2-1`); the flat piece qualifies as `H <= 1 <= 1/c`, and the threshold offset lies in the sloped piece since `H <= 1/c`. Strict `> R` iff `u < ell_R(w)/2`. `t = 0`: interior chord 1 for `u < 1/2`, EMPTY on the edge lines `u = 1/2` (correction 9); `ell_H(1) = 1`, so `K` is exactly the superlevel set and open. Wall inset `V - w/2 - ell_t(w)/2 = V - 1 + e_t(w)` (identity); `0 < ell_t(w) <= w` for `1 <= w <= sqrt2, t <= 1`.

Exact check (`chord_geometry_check.py`): open interior chord of vertical AND horizontal lines by exact rational intersection with the four edges (0 when the line does not meet the open square), 38 Pythagorean rotations (0.5004°..43.6028°), both signs, four centres (incl. `(V/2,V/2)`), offsets: breakpoints `0, (c-q)/2, w/2`, midpoints, `ell_t(w)/2` and `±1e-15` for all 30 thresholds `t in {H,R}` of the rows, `1/2 ± 1e-12`, 40 random rationals; `t = 0` through the same machinery. Both the polygon chord and the formula are piecewise linear in `u` with the same breakpoints, so agreement at breakpoints and interior points is a continuum identity per rotation. 0 failures.

### Threshold sharpness (Task 4) — `threshold_scan.py`

Best admissible constants (`a = 1/w(delta)`, `b = 1/w(beta)`, `Z_H = ell_H(w(beta))/2`, `Z_R = ell_R(w(beta))/2`, `E = max(0, e_H(w(delta)), e_R(w(beta)))`; thm:four: `S` free in `(0, min(1, ell_H(w(delta)), ell_R(w(beta)))]` — an exact one-variable rational LP; thm:main: `S = ell_H(w(delta))`, the largest allowed, all S-conditions monotone). Safe and optimistic enclosure variants give identical bisections to 1e-9°; a 0.01° grid confirms monotonicity in `beta`.

| scenario | certified for all beta <= (rounded DOWN) | cannot certify for beta >= (rounded up) | binding inequality at failure | table row |
|---|---|---|---|---|
| thm:four, 1/64 rad, H = 1 | **8.285599°** | 8.285600° | `2+5b/2+Z_R > V+E` (S-independent pair `V-1+E-3S < P_3^- + Z_R - 3S`) | F1: 8.28° (slack 0.0056°) |
| thm:four, 4°, H = 1249/1250 | **8.207789°** | 8.207790° | S-interval closes: `S > V-2+E-3b/2-Z_H` vs `S <= ell_H(w(delta))` | F6: 8.20° (slack 0.0078°) |
| thm:main, 1/64 rad, H = 1 | **8.285599°** | 8.285600° | zonecond `2+5b/2+Z > V+E` | C1: 8.28° |

At `delta = 1/64 rad, H = 1` both criteria share the threshold because thm:four's binding constraint is the S-independent inequality identical to thm:main's zonecond; the extra visibility conditions bind only in the (4°, 1249/1250) scenario. The tabulated 8.28°/8.20° are certified with positive slack; cor:four(1) could be stated with 8.2855° within this criterion (not claimed here).

### E1 negative control (Task 5) — `e1_control.py`

`L_E1 = 4.67553009360455095163...` (60-digit string as exact rational) `< V`; `V - L_E1 = 0.0000699063954490...`. Tilts from `tan(tilt) = min(|cos|,|sin|)/max(|cos|,|sin|)` (the decimal `cos, sin` do not satisfy `cos^2+sin^2 = 1` exactly; the ratio defines the tilt), compared exactly with kernel tan-enclosures; certified 1e-9° brackets. Multiset (deg): `0 (x10, exact: sin = 0 exactly), 36.623786382, 39.804958978 (x6)`. Seven tilts exceed 1/64 rad and 8.28°. E1 is outside every domain of C1-C12, F1-F13, cor:four(1)-(3) and the thm:main corollary items on two independent grounds: some tilt > beta (all beta <= 8.28°) and 7 > 4 >= m tilts above delta. No exclusion stated by the producer or by me touches E1.

### Abstract capacity (Task 6) — `capacity_enum.py`

Rules: chords on `q_j` are disjoint open segments in a segment of length `V` (lengths sum to <= V); `n_j` A-chords `>= H`; pinned chords `>= H` on `q_1, q_2`, `> R` on `q_3`; `Q*` chord `> R` on each line of a nonempty visibility set; `sum n_j >= 13` (multiple hits allowed). Contradiction iff lower-bound sum > V, or = V with a strict term. Identities: `5H > V`, `4H+R = V`, `3H+H+R = V`, `3H+2R = 2V-5H < V`, `4H+2R = 2V-4H > V`. Exhaustive over 15 visibility sets and `n in {0..7}^4`, for all 15 distinct `H`: capacities `(4,3,3,3)` without `Q*`, `(3,2,2,3)` with `Q*` on the respective line; unique feasible configuration `Vis = {3}`, `n = (4,3,3,3)`. `Q*`'s `> R` chord can only be on `q_3`; every line saturated.

## Reproduction

From the worktree root `/Users/lucas/Documents/ChatGPT/maths/17squares-team-a`, Python 3.14 stdlib only, never `python -O`; `D = teams/team-a/runs/20260922-01/rp4-audit-replay`.

| command | expected last lines | time |
|---|---|---|
| `/opt/homebrew/bin/python3 $D/my_kernel.py` | `my_kernel self-test PASS` | 1 s |
| `/opt/homebrew/bin/python3 $D/replay_rp.py` | `ROWS PASS 25/25; controls rejected: 6/6`; writes `replay_rp.json` | 3 s |
| `/opt/homebrew/bin/python3 $D/chord_geometry_check.py` | `formula PASS: True threshold PASS: True inset PASS: True ell-bounds PASS: True` / `VERDICT PASS`; writes `chord_geometry_check.json` | 60 s |
| `/opt/homebrew/bin/python3 $D/threshold_scan.py` | `certified beta >= 8.285599286 / 8.207789637 / 8.285599286 deg ...`; writes `threshold_scan.json` | 60 s |
| `/opt/homebrew/bin/python3 $D/e1_control.py` | `E1 outside every excluded domain (25 rows + 6 corollary items): True`; writes `e1_control.json` | 15 s |
| `/opt/homebrew/bin/python3 $D/capacity_enum.py` | `feasible configurations: [{'Vis': [3], 'n': [4, 3, 3, 3]}]` / `VERDICT PASS`; writes `capacity_enum.json` | 3 s |
| `/opt/homebrew/bin/python3 $D/tex_consistency_check.py` | `table rows: 25 comparisons: 251 mismatches: []` / `VERDICT PASS` | 1 s |

Inputs: producer JSONs and `CHORD_CORE_THEOREM.tex` at `c91f22d4`; `archive/legacy_workspace/candidate_data.json`. Continuum coverage: row replays certify whole tilt intervals (monotone/convex enclosures over `[0, delta]`, `[0, beta]`); geometry exact per tested rotation (continuum in the offset, finite in the rotation, general formula proved analytically); E1 and capacity are finite exact checks. Floats only for display, vertex ordering and a bisection start guess, each verified exactly.

## Adversarial checks

- Kernel independence: pi by Archimedes doubling + `isqrt` (no arctangent series); sin/cos by halving + elementary integration bounds + exact doubling (no Taylor partial sums). Cross-checks: brief's 21-digit pi bracket; producer's Machin interval inside mine; `sin(pi/6) = 1/2`, `cos(pi/3) = 1/2`, `w(pi/4) = sqrt2`, `sin^2+cos^2` encloses 1.
- Negative controls: 3 + 2 parameter controls and the oversized-spacing control rejected, binding inequality identified, also with my own constants. E1 control passed.
- Points noticed while replaying, for the analytic auditors (not verdicts of this worker): (i) pins `P_k^±` rely only on end contributions `>= 1`, valid for either endpoint type; (ii) genericity of `c` must avoid endpoints on BOTH lattices `c+SZ`, `V-c+SZ` (stated in thm:four) so one `c` serves the reflected packing; (iii) the counting step never needs A-intervals to hit a single line (Task 6); (iv) `E` in thm:four includes `e_R(w(beta))`, negative throughout the covered range, never binding; (v) F13 has `c_+ = S`, F1 has `c_- = V-1+E-3S` (tight); harmless since `c` is strictly inside `W`.

## Coverage gained and exact remaining gap

- Gained: a third, structurally different exact replay of all 25 rows and 6 controls; exact validation of the chord formula, open/closed threshold semantics, the `t = 0` edge-line case and the wall-inset identity; sharp criterion thresholds (8.285599° and 8.207789°, rounded down); E1 untouched; exhaustive confirmation of the capacity step; tex tables consistent with JSON.
- Not gained: no analytic acceptance of lem:chain, thm:main, thm:four; no change to the unrestricted lower bound 4.5625 — every row is a restricted orientation-domain exclusion (all tilts `<= beta <= 8.28°`, at most 3 or 4 above `delta`); E1 itself has seven tilts near 40°. G remains open; five-or-more large tilts and all `beta > 8.2856°` (at `delta = 1/64 rad`) are beyond this template, which the threshold scan proves cannot certify further.
- Adversary should attack first: not the arithmetic (margins `>= 3e-6` against 1e-27 enclosures) but the analytic steps — the same-`Q*` identity under reflection with a common generic phase, and the pinning bounds when a chain endpoint is type T.
