<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_2667ff48-83f). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — cm9-audit-analytic

## Summary

I audited CM9 as a non-author: master commit 04b96a7, NINE_DEGREE_THEOREM.tex, sha256 49483f68...caa48. The file hash and all seven MANIFEST hashes match. Every AUDIT_PROMPT item, the chord-profile lemma, Theorem 1 and Corollary 2 are SOUND. I raised no load-bearing objection, so no repair is needed. I list eight optional presentation edits (P1-P8). The audit uses no RP3/RP4/MP6/MP7 result and imports no producer code; certify.py and replay.py were not opened. The harness refused a .md write, so the report is REPORT.txt. Its full text follows verbatim.

=== FULL REPORT (teams/team-a/runs/20260923-02/cm9-audit-analytic/REPORT.txt) ===
CM9 NON-AUTHOR ANALYTIC AUDIT -- Team A run 20260923-02, worker cm9-audit-analytic
(queue A-20260923-004 rev 1; the harness refused a .md write, so this report is
REPORT.txt; the same text is returned in the structured output)

- Claim ID / family: CM9 (master), chain-chord-mass ("adaptive four-line chord mass with labelled five-chain surplus").
- Audited object (immutable): master commit 04b96a7, research/master/chain-chord-mass-20260922/NINE_DEGREE_THEOREM.tex, sha256 49483f6851b870d76ec612f3ba7968871eba23a5d5f8d9d2c5028e5ba3acaa48 (equals MANIFEST.json; all seven MANIFEST hashes re-verified).
- Auditor: non-author Team A worker. Status of THIS document: independent analytic audit delivered. It is not master acceptance.
- Exact statement audited (Theorem 1): V = 11689/2500, W = 2289/2000. For every L <= V and every admissible packing of 17 closed unit squares (pairwise disjoint interiors, boundary contact allowed, arbitrary rotations, signs and positions) in [0,L]^2, some square has coordinate width w = |cos th| + |sin th| > W. Corollary 2: some unsigned tilt is > 9 degrees.
- Dependencies: none. The text uses neither RP3/RP4 nor MP6/MP7 nor FC1 as a cited result (it re-proves its five-chain bound), and this audit uses none of them either.

VERDICT TABLE
| # | Object (tex lines) | Verdict |
| 1 | Five-chain extraction, open intervals, end contributions, SAME three interior squares, width >= w0 = 1/(V-2-2/W) (Lemma 3 l.41-67; l.157-168) | SOUND |
| - | Chord profile, threshold, unit window, both wall bounds (Lemma 4 l.79-104) | SOUND |
| 2 | Four-line mass lemma for EVERY square of width <= W (Lemma 5 l.106-137) | SOUND |
| 3 | Probes from actual centres: order, end bounds, maximum gaps, for every chain (l.170-182) | SOUND |
| 4 | Pinned lower profile on [w0,W] x [b/2,D] (Lemma 6 l.184-205); never applied to unpinned squares | SOUND |
| 5 | Six-offset cancellation V-2q, same three squares, no double count, cross-line multiplicity (l.207-235) | SOUND |
| 6 | All rational constants, strict surplus, w(9deg)^2 = (3+sqrt5)/4, squaring direction (l.237-276) | SOUND |
| 7 | Scope: whole cube of unsigned tilts <= 9 deg (17-dim), NOT a side-length bound (l.13-19, 278-282) | SOUND (as scoped) |
| T | Theorem 1 (widths) | SOUND |
| C | Corollary 2 (nine degrees) | SOUND |
No load-bearing objection was found; no repair is required. Eight optional presentation edits (P1-P8 below) are proposed; none changes validity.

INDEPENDENT DERIVATION ((G1)-(G3) derived from PROBLEM.tex before reading the text; (G4)-(G6) re-derived independently while checking the text line by line)
Conventions. Q = a + R_th[-1/2,1/2]^2. Reduce th modulo pi/2 and reflect to the unsigned tilt t in [0,pi/4]; c = cos t >= s = sin t >= 0; w = c + s = |cos th| + |sin th| is the length of BOTH coordinate projections; w = 1 iff t = 0; w' = c - s > 0 on [0,pi/4), so w is strictly increasing; 2cs = w^2 - 1. C_Q(x) = length of ({x} x R) intersected with int Q.
(G1) Chord profile (vertical line at offset d = |x - p| from the centre). The edge pairs have unit normals (c,s) and (-s,c) up to symmetry; the vertices sit at horizontal offsets +-w/2 and +-(c-s)/2. For d <= (c-s)/2 the line meets the two nearly horizontal edges (distance 1, normal with vertical component c): chord 1/c. For (c-s)/2 <= d <= w/2 the chord is linear in d, 0 at d = w/2 and 1/c at d = (c-s)/2, hence (w/2 - d)/(cs) = (w - 2d)/(w^2 - 1). For d >= w/2 it is 0 (at d = w/2 the line meets only a vertex). At t = 0 the chord is 1 for d < 1/2 and 0 for d >= 1/2 (edge lines are supporting; interior chord empty). The value depends only on (t,d): invariant under the sign of th, quarter turns, the reflection x -> 2p - x and the swap (x,y) -> (y,x). Threshold: for t > 0 and 0 < h <= 1, since 1/c >= 1 >= h, C >= h iff d <= w/2 - h cs = l_h(w)/2 with l_h(w) = w - h(w^2-1) < w (so the threshold is strictly inside the projection, not a supporting line). Unit window: t > 0: C >= 1 iff d <= l_1(w)/2, l_1(w) = 1 + w - w^2 in [sqrt2-1, 1); t = 0: C >= 1 iff d < 1/2. Wall bounds: w/2 <= p <= V - w/2 and (w + l_1(w))/2 = 1 - (w-1)^2/2 give omega := p + l_1/2 >= 1 - (w-1)^2/2 and alpha := p - l_1/2 <= V - 1 + (w-1)^2/2 (also for t = 0 with l_1 = 1).
(G2) Inner box and five-chain. The centred axis box of side b = 1/w lies in Q: each corner (+-b/2, +-b/2) has |<corner, n>| <= (b/2)(|cos th|+|sin th|) = 1/2 for both edge normals n. Boxes of different squares have disjoint interiors. Two closed axis boxes with disjoint interiors cannot have both open projections intersecting (else the product of the two intersections is an open rectangle in both interiors). Interval graph of the 17 open x-projections: greedy colouring in order of left endpoints; the earlier neighbours of (a,r) all contain (a, a+delta) for small delta > 0 (their left ends are <= a and right ends > a), so with the current interval they form a clique; colours used <= clique number omega. If omega >= 5, five boxes have pairwise intersecting open x-projections, hence pairwise disjoint open y-projections; else <= 4 colours and pigeonhole on 17 > 16 gives five pairwise disjoint open x-projections. Order by centres c_1<...<c_5: disjoint open intervals with c_i < c_{i+1} force c_i + b_i/2 <= c_{i+1} - b_{i+1}/2. With c_1 >= w_1/2, c_5 <= L - w_5/2 (containment of the actual squares): L >= (w_1+b_1)/2 + b_2 + b_3 + b_4 + (w_5+b_5)/2, and (w + 1/w)/2 >= 1 (AM-GM) with no assumption on the end squares' tilts.
(G3) Pins and pinned widths (assume all widths <= W, L <= V; the packing lies in [0,V]^2). b_i = 1/w_i >= b := 1/W. For the interior centres u_k = c_{k+1}: u_1 >= c_1 + (b_1+b_2)/2 >= (w_1+b_1)/2 + b_2/2 >= 1 + b/2, and inductively u_k >= 1 + (2k-1)b/2; symmetrically u_k <= V - 1 - (7-2k)b/2 (= eq:pins). From the chain bound, b_2+b_3+b_4 <= V - 2, so each interior b_k <= V - 2 - 2b = G, i.e. w_k >= w0 = 1/G > 1 (G < 1). Also g_1 = u_2 - u_1 in [b, G] (lower: (b_2+b_3)/2; upper: (V-1-3b/2) - (1+b/2) = G), g_2 likewise, and u_3 - u_1 <= V - 2 - b. Every inequality holds for the one chain chosen, simultaneously.
(G4) Four-line mass (every contained square with w <= W; probes q_0 = q < q_1 < q_2 < q_3 = V - q, gaps <= q, 0 < q < 1 - E, E = (W-1)^2/2). If no probe chord is >= 1, no probe lies in the unit window (closed window for t > 0; open (p-1/2, p+1/2) for t = 0). omega >= 1 - E > q = q_0 and alpha <= V - 1 + E < V - q = q_3 (since (w-1)^2 <= (W-1)^2), so the connected window lies in one gap [q_j, q_{j+1}] of length D' <= q < 1. For t = 0 this is impossible (length 1), so t > 0, q_j <= alpha < p < omega <= q_{j+1}, both offsets d_+- >= l_1(w)/2 >= (c-s)/2, hence each chord is exactly max(0, (w - 2d_+-)/(w^2-1)) (the max covers an offset beyond w/2, i.e. a probe outside the projection). With max(0,z) >= z: sum >= 2(w - D')/(w^2-1) > 1 because D' <= q < 1 - E <= 1 - (w-1)^2/2 = w - (w^2-1)/2. Probes on supporting lines, vertices, window endpoints and tilt 0 are all inside this case analysis; no generic phase is used.
(G5) Pinned profile. For w in [w0,W], d in [b/2,D] with 2D < W: h(d) = (W-2d)/T, T = W^2-1, satisfies 0 < h(d) <= h(b/2) = 1/W < 1. l_h is concave in w (second derivative -2h), l_h(W) = 2d exactly, and T(l_h(w0) - 2d) = (W - w0)(w0 W + 1 - 2d(w0+W)) (polynomial identity, checked exactly), which is >= (W-w0)(w0 W + 1 - 2D(w0+W)) > 0. A concave function on an interval is >= the minimum of its endpoint values, so l_h(w) >= 2d on [w0,W] and (G1) gives C >= h(d) (equality C = h at w = W, strictly inside the projection).
(G6) Count. Offsets: square 1 at q_0 and q_1: u_1 - q and g_1/2; square 2 at q_1 and q_2: g_1/2, g_2/2; square 3 at q_2 and q_3: g_2/2 and V - q - u_3. All lie in [b/2, D] (outer: u_1 - q >= 1 - q + b/2 > b/2, u_1 - q <= V-1-5b/2-q <= D, and symmetrically; inner: [b/2, G/2], G/2 <= D). Their sum is V - 2q identically, so the six chords sum to >= (6W - 2(V-2q))/T = B. Each pinned square is counted once on each of two DIFFERENT lines; within any line every square is counted at most once. The other 14 squares (including both chain ends) give >= 1 each by (G4). On each line the interior chords are pairwise disjoint subsets of a segment of length L <= V; summing four such inequalities gives <= 4V. Hence 14 + B <= 4V, contradicting B > 4V - 14.
The producer's text is, step by step, the same argument; each of its steps was checked line by line against (G1)-(G6).

PER-ITEM FINDINGS
Item 1 (SOUND). Lemma 3's containment (support-function bound b_i w_i/2 = 1/2), disjointness of box interiors, greedy colouring = clique number (tie-safe: equal left endpoints still share (a,a+delta)), the clique -> disjoint vertical projection step, the separation c_{i+1}-c_i >= (b_i+b_{i+1})/2 (orientation of disjoint open intervals fixed by c_i < c_{i+1}) and the length bound are all correct; end contributions (w+1/w)/2 >= 1 hold for ANY tilt of the end squares. eq:pins is exactly (G3). The width bound uses the same three interior squares: b_k <= V - 2 - (sum of the other two interior sides) <= V - 2 - 2b = G.
Item 2 (SOUND). Tilt 0: window (p-1/2,p+1/2) open, chord 0 on edge lines, cannot fit in a gap < 1, so some probe is strictly inside and gives chord 1. Either sign / axis swap: profile depends on (t,d) only. Support lines and vertex lines: chord 0, handled by max(0,.). Window endpoints: chord exactly 1 (first case). Windows missing every probe: forced into one gap by BOTH wall bounds (left wall gives omega > q_0, right wall gives alpha < q_3). Sum of the two neighbouring sloping chords with a possible zero: max(0,z) >= z makes the bound 2(w-D')/(w^2-1) valid whether or not one chord is zero.
Item 3 (SOUND). q_1 = (u_1+u_2)/2 >= 1+b > q; q_2 <= V-1-b < V-q; q_2 - q_1 = (u_3-u_1)/2 >= b > 0 (not written, see P2); outer gaps <= V-1-2b-q < q (eq:spacing a); middle gap <= (V-2-b)/2 < q (eq:spacing b). All from eq:pins, which hold for whichever chain Lemma 3 returns; the probes are functions of that chain's actual centres; Lemma 5 is universally quantified over squares for a FIXED admissible probe set, so its application to all 14 unpinned squares after the probes are fixed is legitimate. No external lattice, generic phase or second choice of centres.
Item 4 (SOUND). Concavity, the factorisation (exact identity), the endpoint sign via eq:comparison and d <= D, the offset range, the threshold equality and h in (0,1) are correct. The profile is applied only to the three chain-interior squares at the six designated offsets. Exact negative controls confirm that the width lower bound is load-bearing and correctly confined: an axis square at offset D = 9186785081/18312000000 > 1/2 has chord 0 < h(D); and the tilted rational square with (m,n) = (39,1), width 799/761 < w0, has chord 246944921106199/542767680000000 (~0.454974) < h(D) (~0.455459) at offset D.
Item 5 (SOUND). Sum of offsets = V - 2q identically in u_1,u_2,u_3 (checked as a polynomial identity). Same three squares throughout; no reselection. No double count within a line; the same square on several lines is actual length on distinct lines, and the upper bound is the sum of four per-line bounds (even coincident lines would be harmless).
Item 6 (SOUND). Every table value and every printed margin is reproduced exactly (check_constants.py). Additional facts used implicitly also hold: q < 1, u_1 > q, h(b/2) = 1/W < 1, h(D) > 0, D = V-1-5b/2-q > G/2. sin 18: sin 3x = cos 2x with x = pi/10 gives 4s^3 - 2s^2 - 3s + 1 = (s-1)(4s^2+2s-1) = 0, s = (sqrt5-1)/4; w(9)^2 = 1 + sin 18 = (3+sqrt5)/4. Direction: both sides positive, so w(9) < W iff (3+sqrt5)/4 < W^2 iff sqrt5 < 4W^2 - 3 = 2239521/1000000 (> 0) iff 5 < (4W^2-3)^2 (squaring is monotone on nonnegatives); margin (4W^2-3)^2 - 5 = 15454309441/10^12 > 0. Strict: width > W > w(9) forces t > 9 deg.
Item 7 (SOUND as scoped). Contrapositive: no admissible packing with L <= V has all 17 unsigned tilts in [0, 9 deg]; positions, signs, contacts and the number of nonzero tilts are unrestricted (in fact all widths <= W is excluded, i.e. tilts <= t_W with cos t_W + sin t_W = W, t_W ~ 9.026 deg [float, discovery]). It is NOT a side-length lower bound: s_17 >= 4.5625 (L1) is unchanged and the text says so (l.278-282). E1 (7 squares of width ~1.408404) lies outside the hypothesis, as it must.

PRESENTATION EDITS (optional; not objections; validity unaffected)
P1 l.95-96: "and is zero outside the projection" -> "and is zero for d >= w/2 (at d = w/2 the line meets the square only in a vertex)".
P2 l.179: after "They are ordered:" add "q_2 - q_1 = (u_3-u_1)/2 >= b > 0,".
P3 l.157: after "use its axis as the first coordinate" add "(the reflection (x,y) -> (y,x) preserves the container, unit squares, widths and chords)".
P4 l.123: replace "Its centre lies between the two probes." by "Since p is the midpoint of K and K lies in [q_j,q_{j+1}], q_j <= p - l_1(w)/2 < p < p + l_1(w)/2 <= q_{j+1}."
P5 l.165: "Moreover the sum..." -> "Moreover Lemma 3 with L <= V and end contributions at least one gives b_2+b_3+b_4 <= V-2, so each...".
P6 l.171: justify "b <= g_i <= G": "by the separation inequalities and (eq:pins), e.g. g_1 <= (V-1-3b/2) - (1+b/2) = G".
P7 Lemma 5 hypothesis W < sqrt2 is used only so that widths <= W are realisable; harmless.
P8 cosmetic: label lem:pinprofile never referenced; booktabs loaded, unused.

OBJECTION LEDGER (this audit)
No load-bearing objection raised. Each AUDIT_PROMPT attack point was tested by an own derivation (above) and by an exact counterexample attempt (check_geometry.py sections B, C, E and the E1/Team-B controls); every attempt failed to produce a counterexample, and the analytic proof covers the continuum.

REPRODUCTION (worktree root; Python 3.14 stdlib; exact Fractions; never -O)
Scripts in teams/team-a/runs/20260923-02/cm9-audit-analytic/:
1. /opt/homebrew/bin/python3 .../check_constants.py -> ALL_CONSTANT_CHECKS_PASS (1023 checks). Table values, all margins, eq:spacing/comparison/surplus, derived order/gap/offset facts, factorisation and cancellation identities (grid proof of polynomial identities), sin 18 factorisation, 9-degree comparison, and the V >= 5 negative control (identity proof plus sample points).
2. /opt/homebrew/bin/python3 .../check_geometry.py -> ALL_GEOMETRY_CHECKS_PASS (194285 exact cases; finite samples, not continuum coverage). Exact rational rotations; chords by intersecting the probe line with the actual edges; A chord formula vs actual (24000) + threshold iff (62872); B mass >= 1 (91200, adversarial centres: window centred in a gap, probes on support/vertex lines/window ends, both walls) incl. case-2 bound (6709) and axis squares on support lines (1200); C pinned profile (8000); D1-D3 negative controls; E six pinned chords of random admissible chains >= B (300). ~30 s.
3. /opt/homebrew/bin/python3 .../check_e1_control.py -> E1_NEGATIVE_CONTROL_PASS (uses check_geometry_core.py, own helper)
4. /opt/homebrew/bin/python3 .../check_latex_structure.py -> LATEX_STRUCTURE_PASS (structure only; NOT compiled: no TeX engine available)
5. /opt/homebrew/bin/python3 .../check_certificate_data.py -> CERTIFICATE_DATA_CONSISTENT (11 values, 12 margins ...)
Imports / disclosure: no producer code was imported or run (certify.py and replay.py were not opened). Read as data only: REPORT.md, MANIFEST.json, replay.json (its recorded axis counterexample was re-derived independently as D1), certificate.json (item 5 compares it with my own recomputation; it is not evidence for any verdict). The other Team A CM9 worker (cm9-audit-replay) was not read, to keep this audit independent. No TeX engine exists (pdflatex, latex, lualatex, xelatex, tectonic absent): structure checked, not compiled.

ADVERSARIAL CHECKS AND NEGATIVE CONTROLS
- E1 (archive candidate_data.json, side U, 60-digit decimals as exact rationals) and Team B's exact rational packing at L = V (49d4f23 lp-branch/e1_rational_at_V.json): each has 7 squares of width ~1.408404 > W and 10 axis squares; CM9 does not exclude them. Lemma-level on the exact packing at V: a five-chain exists in both frames with length bounds 4.479261 and 4.189284 <= L; the mass lemma gives >= 1 for every width-<=W square in 280 square/probe-set/axis cases; per-line totals <= V.
- V >= 5 (17 axis squares fit in side 5): with q < 1 - E, 6W - 10 + 4q - 6T < -6W(W-1) - 2(W-1)^2 < 0 for every W in (1, sqrt2), and increasing V only decreases the left side and increases 4V-14; so the surplus inequality provably fails at V >= 5, as it must.
- D2: the w0 lower bound is necessary (tilted square below w0 violates the profile); D3: a probe gap of 1 lets an axis square score 0, so the gap bound is necessary.
- Relaxation witnesses: CM9 asserts nothing about relaxations; PAIR-WITNESS's exceptional square has direction (21/29,20/29), width 41/29 > W, so it is outside CM9's hypothesis in any case.
- Sharpness (float, discovery only): with eps -> 0 the constraint set holds up to W ~ 1.1449 (tilt ~ 9.054 deg), eq:comparison binding first; the 9-degree result is essentially at the method's limit.

COVERAGE GAINED AND EXACT REMAINING GAP
If master accepts: every admissible packing with L <= V = 11689/2500 has an unsigned tilt > 9 deg (indeed a width > 2289/2000). This conditionally contains every published RP3/RP4/MP6/MP7/FF1 domain whose maximum-tilt bound is <= 9 deg (those implications become vacuous at L <= V) and the FC1 consequence. It gives no side-length bound: G (every packing has L >= U) and the Lean objective remain unresolved; the complement "some tilt > 9 deg" (containing E1) is untouched.
Status: Team-A non-author analytic audit SOUND; master acceptance pending.

FILES (sha256)
d42b03e342b68960580a58e893d1c08a1bcfe72bfef0b837d562796c3822cfad check_constants.py
52d61823947a30809f5fb64b01d6e9ea70a89e65c9ce4ca0cbb4ebd363aeacdc check_geometry.py
cde5f49d04b7003f6c3e7e44e19234330bc1010dc96bbc0ecbf47b47f9d901be check_geometry_core.py
1ce5bea1d6bae95c3a74f40af5bf1bbeeb24256c0bc886a991c0b2d35b687555 check_e1_control.py
9888fc1c25c4a38d712e39caac8ad226a99b1374e1cfda9a1d43308beefd1824 check_latex_structure.py
693e9fd07008aeb302a8a463d1bed8777174a10bdfc84bd5a8272034d5029e29 check_certificate_data.py
af34f44bd22ae4e137809a41a9d6a369748f9b8243c814ea4d01509dc4c667f6 verdicts.json

## Overall

CM9 is SOUND. Every lemma, all seven AUDIT_PROMPT items, Theorem 1 and Corollary 2 hold, and I found no load-bearing objection, so no repair is needed. Eight optional presentation edits are listed as P1-P8. Status: Team-A non-author analytic audit SOUND; master acceptance is still pending. The result is not a side-length bound and leaves G open.

### 1. Five-chain extraction (open intervals, end squares of any tilt) and width >= w0 = 1/(V-2-2/W) for the SAME three interior squares (Lemma 3; eq:pins) — SOUND

Checked: the box-in-square bound, box interiors disjoint, greedy colouring of the interval graph uses at most the clique number (ties are safe), a clique of five gives disjoint vertical projections, separation c_{i+1}-c_i >= (b_i+b_{i+1})/2, and end contributions (w+1/w)/2 >= 1 for any tilt. The pins follow from these, and b_2+b_3+b_4 <= V-2 gives b_k <= G, so w_k >= w0 > 1.

Repair / gap: None needed. Optional edits: P3 (swap of axes), P5 (cite Lemma 3 with L <= V).

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/cm9-audit-analytic/REPORT.txt, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/cm9-audit-analytic/check_constants.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/cm9-audit-analytic/check_e1_control.py

### Lemma 4 chord profile, threshold, unit window, wall bounds — SOUND

I derived the profile independently: 1/c on the plateau, (w-2d)/(w^2-1) on the slope, 0 for d >= w/2, and at tilt 0 the chord is 1 on the open projection and 0 on edge lines. 'C >= h iff d <= l_h(w)/2' holds for 0 < h <= 1. (w+l_1)/2 = 1-(w-1)^2/2 gives both wall bounds. Exact edge intersection matched the formula in 24000 cases covering all quadrants and every breakpoint.

Repair / gap: Optional edit P1: say 'zero for d >= w/2' instead of 'outside the projection'.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/cm9-audit-analytic/check_geometry.py

### 2. Four-line mass lemma for every square of width <= W (Lemma 5) — SOUND

Both wall bounds (omega > q_0 and alpha < q_3) force a window that misses every probe into one gap of length <= q < 1. That excludes tilt 0. Both offsets are >= l_1/2 >= (c-s)/2, so each chord equals max(0,(w-2d)/(w^2-1)). Since max(0,z) >= z, the sum is >= 2(w-D')/(w^2-1) > 1 because q < 1-E <= w-(w^2-1)/2. This covers support lines, vertex lines, window endpoints and a zero contribution outside one projection. The mass was >= 1 in 91200 adversarial exact cases.

Repair / gap: None. Optional edit P4 states the centre location explicitly.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/cm9-audit-analytic/check_geometry.py

### 3. Probes built from actual centres: order, end bounds, maximum gaps for every chain — SOUND

From eq:pins, for any chain Lemma 3 returns: q_1 >= 1+b > q, q_2 <= V-1-b < V-q, q_2-q_1 = (u_3-u_1)/2 >= b > 0, outer gaps <= V-1-2b-q < q and middle gap <= (V-2-b)/2 < q. Lemma 5 applies to every square once the probes are fixed. No lattice, generic phase or reselection is used.

Repair / gap: Optional edit P2: write q_1 < q_2 explicitly.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/cm9-audit-analytic/check_constants.py

### 4. Pinned lower profile only on [w0,W] x [b/2,D] (Lemma 6) — SOUND

Checked: concavity of l_h, l_h(W) = 2d, the exact factorisation T(l_h(w0)-2d) = (W-w0)(w0W+1-2d(w0+W)) > 0, and 0 < h <= 1/W < 1. The profile is applied only to the three chain-interior squares. Negative controls: an axis square at D has chord 0, and a tilted square of width 799/761 < w0 also violates the profile at D. So the w0 bound is load-bearing and correctly confined.

Repair / gap: None.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/cm9-audit-analytic/check_geometry.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/cm9-audit-analytic/check_constants.py

### 5. Six-offset cancellation V-2q, same three squares, no double count within a line — SOUND

All six offsets lie in [b/2,D], and their sum is V-2q identically (checked as a polynomial identity). Each pinned square is counted on two different lines and each square at most once per line. Summing the four per-line bounds <= V gives <= 4V. The 14 others include both chain ends.

Repair / gap: Optional edit P6: justify b <= g_i <= G by eq:pins.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/cm9-audit-analytic/check_constants.py

### 6. Rational constants, strict surplus, w(9 deg)^2 = (3+sqrt5)/4 and squaring direction — SOUND

I reproduced every table value and margin exactly (1023 checks), including B-(4V-14) = 42136531/774700625 > 1/20. The sin 18 factorisation is correct. 4W^2-3 = 2239521/1000000 > 0 and (4W^2-3)^2-5 = 15454309441/10^12 > 0; squaring is monotone on nonnegative numbers, so the direction is correct. certificate.json agrees with my own recomputation.

Repair / gap: None.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/cm9-audit-analytic/check_constants.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/cm9-audit-analytic/check_certificate_data.py

### 7. Scope — SOUND

The theorem excludes every packing at L <= V whose 17 unsigned tilts all lie in [0,9 deg] (in fact every packing with all widths <= W). Positions, signs, counts and contacts are free. It is not a side-length bound, and the text says so. E1 and Team B's exact packing at V each contain 7 squares of width ~1.4084 > W, so they are not excluded. The argument provably fails at V >= 5, as it must.

Repair / gap: G and the Lean objective remain open; the complement 'some tilt > 9 deg' is untouched.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/cm9-audit-analytic/check_e1_control.py

### Theorem 1 (some width > 2289/2000 at L <= 11689/2500) — SOUND

It follows from items 1-6: 14 + B > 4V contradicts the per-line chord budget. LaTeX structure is fine; the file was not compiled because no TeX engine exists.

Repair / gap: Master acceptance pending.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/cm9-audit-analytic/REPORT.txt, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/cm9-audit-analytic/check_latex_structure.py

### Corollary 2 (some unsigned tilt > 9 deg) — SOUND

w is strictly increasing on [0,pi/4] and w(9 deg) < W exactly, so a width > W forces a tilt > 9 deg.

Repair / gap: None.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/cm9-audit-analytic/check_constants.py

## excluded_domains_if_sound

If master accepts CM9, there is no admissible packing with L <= 11689/2500 in which all 17 coordinate widths are <= 2289/2000. In particular there is none with all 17 unsigned tilts in [0, 9 deg] (the whole 17-dimensional cube). Positions, orientation signs, the number of tilted squares and boundary contacts are unrestricted. This conditionally contains every published RP3/RP4/MP6/MP7/FF1 domain with maximum tilt <= 9 deg. It is not a side-length lower bound: s_17 >= 4.5625 is unchanged.

## adversary_should_attack

A second adversary should attack three steps. First, the interval-graph step in Lemma 3: greedy colouring uses at most the clique number, and a clique of five yields disjoint vertical projections. Second, whether eq:pins, and hence the probe gaps, hold for a chain found on the vertical axis after the x/y swap. Third, the tilt-0 branch of Lemma 5 when a probe sits exactly on an edge line. The LaTeX should also be compiled once an engine is available.


## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/cm9-audit-analytic/REPORT.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/cm9-audit-analytic/verdicts.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/cm9-audit-analytic/check_constants.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/cm9-audit-analytic/check_geometry.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/cm9-audit-analytic/check_geometry_core.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/cm9-audit-analytic/check_e1_control.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/cm9-audit-analytic/check_latex_structure.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/cm9-audit-analytic/check_certificate_data.py
