<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_2667ff48-83f). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — cm9-audit-replay

## Summary

# CM9 exact replay / geometry audit (worker cm9-audit-replay, run 20260923-02)

(REPORT.txt is the authoritative report. The harness refused a .md write, so REPORT.md in this directory is only the early stub.)

- Claim ID / approach family: CM9 (nine-degree theorem, adaptive four-line chord mass); queue item A-20260923-004 rev 1 (queue revision 2, origin/main a9e5d06; spawner prompt "Current priorities — 23 September 2026" re-read at a9e5d06).
- Producer and immutable base commit: master, 04b96a7, research/master/chain-chord-mass-20260922/. sha256 prefixes (all match MANIFEST.json): NINE_DEGREE_THEOREM.tex 49483f6851b870d7, AUDIT_PROMPT.md ca826264dfc52fd8, certificate.json daefdfa98a6e2563, replay.json 1bc4f165cce8f234, certify.py 0c2d45dc11908517, replay.py 249f1d32e74c4bfa. Controls: Team B 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json 80517f416215e07a; archive/legacy_workspace/candidate_data.json 3928c7e56f612e1a.
- Status: EXACT-REPLAYED (second, non-author kernel); no objection found. This is the replay/geometry half of A-20260923-004. It is NOT by itself the independent analytic audit: AGENTS.md says a second kernel is not an analytic audit. The analytic verdicts come from ../cm9-audit-analytic/. I also derived every decisive step myself (section 2) and found no gap.
- Exact domain and quantifiers (as audited): for every L <= V = 11689/2500 and every admissible packing of 17 closed unit squares in [0,L]^2 (interiors pairwise disjoint, boundary contact allowed, arbitrary rotations, no restriction on the number of tilted squares), some square has width w = cos t + sin t > W = 2289/2000. Hence some unsigned tilt is > 9 deg. More sharply, some tilt is > t_W, where t_W lies in (9.026006975, 9.026006977) deg (certified enclosure below).
- Dependencies: none. The proof uses neither RP3/RP4 nor MP6/MP7, and I used none of them. CM9 is the object of audit, never a dependency.
- Imports disclosure: I did not import or run certify.py or replay.py. I read them as text. certificate.json and replay.json are read through git show as string data only and compared with my own values. All code here is new, standard library only, and uses fractions.Fraction. Floats are used only for printing.

## 1. Verdict table (my scope: brief items 1-5)
| Brief item | Verdict | Label | Evidence |
|---|---|---|---|
| 1 Constants, strict surplus, w(9deg)^2, squaring direction | SOUND | COMPUTED_RIGOROUS (exact) | check_constants.py, constants_summary.json |
| 2 Exact geometry at extreme rational rotations (mass lemma, pinned profile on [w0,W]) | no violation found; the lemma is tight where the proof says | COMPUTED (finite exact samples, not a continuum proof) | check_geometry.py, geometry_summary.json |
| 3 replay.json axis counterexample; profile used only for pinned squares | CONFIRMED; the scope is respected in the text | PROVED (exact example) + text check | check_profile_scope.py, profile_scope_summary.json |
| 4 Six-offset cancellation | SOUND (exact symbolic identity), plus 1,134 exact actual chains | PROVED / COMPUTED_RIGOROUS | check_profile_scope.py, check_geometry.py |
| 5 Negative controls (E1 exact at V, legacy E1, mutations) | PASS: consistent with the theorem; every mutation is detected | COMPUTED_RIGOROUS (Team B E1) / COMPUTED (legacy decimals) | check_controls_e1.py, check_mutations_geometry.py |
| Supplementary: own derivation of each lemma (section 2) | Lemmas 1-4 and the final count check out; no load-bearing objection | own derivation | this report |

## 2. My own derivation of the decisive geometry (written from PROBLEM.tex)
Container: packing in [0,L]^2 ⊂ [0,V]^2, so I work in [0,V]^2. For a square with rotation theta, write c = |cos theta| and s = |sin theta|. Then w = c + s is its width in both axes, and w^2 - 1 = 2cs.

- Box. The corners (+-b/2, +-b/2) of the centred box of side b = 1/w satisfy |n.corner| <= (b/2)(c+s) = 1/2 for both edge normals. So the box lies in the square, and box interiors are disjoint.
- Five-chain. Two boxes whose open x-projections overlap must have disjoint open y-projections, because each box interior is the product of its open projections. So a 5-clique of the x-interval graph gives five pairwise y-disjoint boxes. Otherwise the graph is 4-colourable (the greedy left-endpoint colouring uses exactly the clique number), and 17 > 16 forces a colour class of 5.
  - Ordered by centre, the chain satisfies c_{i+1} - c_i >= (b_i+b_{i+1})/2, c_1 >= w_1/2 and c_5 <= V - w_5/2.
  - Summing gives V >= (w_1+b_1)/2 + b_2 + b_3 + b_4 + (w_5+b_5)/2, and each end term is (w+1/w)/2 >= 1.
  - No end square needs to be axis-parallel.
- Pins and pinned width (the SAME three squares). Assume all widths are <= W, so every b_i >= b.
  - The pins satisfy 1 + (2k-1)b/2 <= u_k <= V - 1 - (7-2k)b/2.
  - b_2 + b_3 + b_4 <= V - 2, so each interior b_i <= G = V - 2 - 2b. Hence each of these three squares has width >= w0 = 1/G.
  - g_i >= b and g_1 + g_2 <= V - 2 - b, so g_i <= G.
- Chord profile. The chord is 1/c on |d| <= (c-s)/2, and (w/2-|d|)/(cs) up to w/2. It is 0 for |d| >= w/2, because only open-interior chords count, so supporting lines give 0.
  - For 0 < h <= 1 the chord is >= h iff |d| <= w/2 - hcs = l_h(w)/2. This needs l_1/2 >= (c-s)/2, which is equivalent to s >= cs, which holds.
  - The kernel checks this closed form against direct polygon-line intersection at every sampled probe: 137,214 cases, all exactly equal.
- Mass lemma. Suppose all four chords are < 1. Then the closed unit window misses every probe.
  - Its endpoints satisfy omega >= 1 - (w-1)^2/2 >= 1 - E > q = q_0 and alpha <= V - 1 + E < q_3. So the window lies in one gap of length D' <= q < 1. That excludes w = 1, and both offsets are >= l_1/2 (the sloping or zero part).
  - The chord sum is >= max(0,x) + max(0,y) >= x + y = 2(w-D')/(w^2-1). This is > 1 iff D' < 1 - (w-1)^2/2, which holds because D' <= q < 1 - E. The zero contribution is covered by max(0,x) >= x.
  - The bound is tight. The derivative in w has the sign of -(w-q)^2 - (1-q^2) < 0, so the worst case is w = W. There, exactly, 2(W-q)/T - 1 = 2eps/T ≈ 6.45e-6.
- Pinned profile. Put h = (W-2d)/T. For d in [b/2, D] we have 0 < h <= 1/W < 1.
  - Exact identity: T(l_h(w) - 2d) = (W - w)((W-2d)w - (2dW-1)). It is proved exactly: the polynomial has degree <= 1 in d and <= 2 in w, and it agrees on a 2x3 grid.
  - So for w > 1 the profile holds exactly on [w*(d), W], where w*(d) = (2dW-1)/(W-2d), which is increasing in d.
  - The lemma therefore reduces to w0 > w*(D). Exactly, (w0 - w*(D))(W-2D) = w0W + 1 - 2D(w0+W), which is the paper's (comparison).
  - This is a second, root-based proof of Lemma 4, and it agrees with the concavity argument. Numerically w*(D) ≈ 1.051088 and w0 ≈ 1.077456.
- Six offsets. The offsets are u_1 - q, g_1/2 (twice), g_2/2 (twice) and V - q - u_3. Each lies in [b/2, D]:
  - The outer offsets are > b/2 because q < 1, and <= D_wall = D.
  - The inner offsets lie in [b/2, G/2], and G/2 <= D.
  - The sum is exactly V - 2q, so Sum h = (6W - 2V + 4q)/T = B.
- Count. The six (square, line) pairs are distinct, and no square repeats on a line. The other fourteen squares each have mass >= 1. Per line, the open chords are disjoint subintervals of (0,V). So 14 + B <= 4V, contradicting B > 4V - 14.
- Nine degrees. Let s = sin(pi/10).
  - (s-1)(4s^2+2s-1) = 0, so s = (sqrt5-1)/4 and w(9deg)^2 = (3+sqrt5)/4.
  - 4W^2 - 3 = 2239521/1000000 > 0 and (4W^2-3)^2 - 5 = 15454309441/10^12 > 0.
  - A positive x with x^2 > 5 satisfies x > sqrt5, so W^2 > w(9deg)^2.
  - w is increasing on [0, pi/4], so all tilts <= 9 deg imply all widths < W.

## 3. Reproduction (run from the worktree root)
    /opt/homebrew/bin/python3 teams/team-a/runs/20260923-02/cm9-audit-replay/run_all.py
Expected output: PASS for check_constants.py, check_profile_scope.py, check_mutations_geometry.py, check_controls_e1.py and check_geometry.py, then ALL PASS. It takes about 100 s and runs one process at a time. Each checker also asserts its own STATUS.

3.1 Item 1 (check_constants.py)
- All constants are recomputed from V, W and eps = 1e-6 alone. They match the .tex table and all five displayed margins exactly. They also match every certificate.json value (read as data).
- D = D_wall > G/2.
- All 19 hypotheses hold.
- Surplus: B - (4V-14) = 42136531/774700625 ≈ 0.0543907 > 1/20.
- Nine-degree check in Q(sqrt5), exact: the identities, the root selection, and the sign of W^2 - w9^2 (+1) by a separate sign routine.
- Independent trigonometric check:
  - pi from Machin's formula with alternating brackets (width < 1e-50);
  - sin and cos by alternating Taylor brackets, using monotonicity for the direction;
  - result: the upper bound of w(pi/20) is < W;
  - t_W is enclosed in (9.026006975, 9.026006977) deg.
- Mutation controls (each is rejected):
  - W = 229/200 fails comparison;
  - W = 23/20 fails comparison and surplus;
  - eps = 0 and eps = -1/100 fail q < 1-E;
  - eps = 1/50 fails comparison and surplus;
  - V + 1/100 fails comparison and surplus;
  - V = 5 fails 7 checks;
  - one-unit typos in B and in the surplus are detected;
  - W = 2288/2000 fails the 9 deg squaring test;
  - the sign guard rejects x < 0 with x^2 > 5.
- Information only: W + 1/20000 still passes. The certificate stays valid up to W ≈ 1.14490030, where comparison becomes binding.

3.2 Item 2 (check_geometry.py; COMPUTED sampling)
- Rotations. All are exact rational rotations:
  - tilt 0, 1e-4, 1/128, 1/64, 1/32, 3/80;
  - width w0 + 2.9e-19;
  - m_9: certified tilt <= 9 deg;
  - width W - 1.7e-19;
  - intermediate values.
  - Each is taken with both signs and with the complementary rotation, plus a direct axis-exchange check.
- Actual exact chains. There are 1,134 five-square chains:
  - ends: axis-parallel, at the 9 deg bound, or near W;
  - interiors: near W, at 9 deg, or the tightest third square (near w0);
  - slack is put at each wall or gap in turn, or spread evenly. This gives walls touched and centres at the pin endpoints.
- What is checked on every chain:
  - pinned widths >= w0, the pin bounds, and b <= g_i <= G;
  - probes are ordered with gaps < q;
  - the six offsets lie in [b/2, D] and sum to exactly V - 2q;
  - each of the six actual chords is >= h(d) for both signs, and the total is >= B (the minimum excess is 2.7e-18);
  - every chain square has mass >= 1.
- Mass lemma. 137,214 exact cases, all with total >= 1:
  - probes: 78 chain probe sets plus 3 arbitrary sets allowed by the lemma (including gaps exactly q);
  - centres: walls, all breakpoints and midpoints.
  - In the 9,012 window-miss cases the sum is >= 2(w-D')/(w^2-1) > 1. The minimum of that bound minus 1 is 6.454106e-6 = 2eps/T.
- Pinned profile. 1,072 cases: widths in [w0, W], d in {b/2, D, G/2, l_1/2, grid}. All satisfy chord >= h(d). The minimum slack is 2.3e-20, at width W- and d = D, where the proof has equality.

3.3 Item 3 (check_profile_scope.py)
- The replay.json counterexample, with my own code. An axis-parallel square at offset D ≈ 0.50168 has chord exactly 0. But h(D) = 1292256919/2837263569 ≈ 0.4555, which equals the replay.json value.
- New exact tilted counterexamples.
  - Width ≈ 1.00168: chord 0 at D.
  - Width ≈ 1.02723: chord ≈ 0.43236 < h(D).
  - The cutoff w*(D) is sharp.
- Scope in the text. The profile is stated at line 184 and applied only at line 207, to the pinned squares. Lines 166-168 do not assert w0 for the other fourteen. Lines 227-228 use only Lemma mass for them.

3.4 Item 4
Exact linear forms in V, q, u1, u2, u3 give offsets summing to V - 2q identically, and Sum h = (6W-2V+4q)/T = B. The incidences are distinct, with no repeat within a line. All 1,134 chains also satisfy the identity exactly.

3.5 Item 5
- Team B exact E1 at L = V.
  - Admissibility is re-verified with my own code: exact unit rotations, containment, and disjoint interiors by closed separating axes.
  - 7 squares have width > W (max 1.40840) and 10 have width 1. So the conclusion holds, and E1 is NOT excluded.
  - Across 144 five-chains on both axes:
    - the chain length bound holds;
    - no chain has all three interior widths <= W;
    - 1,120 width <= W mass checks under the probe hypotheses give mass >= 1;
    - 304 instances with width > W have mass < 1 (the W hypothesis is load-bearing);
    - every line total is <= L;
    - the total four-line mass is at most 4V - 0.62.
- Legacy 60-digit E1. Same results (COMPUTED). U < V.
- Geometric mutations (exact counterexamples to perturbed lemmas):
  - (M1) Gap 1 - E + 1e-4: mass 0.999354.
  - (M2) First probe at 1 - E + 1e-4, square on the wall: mass 0.999354.
  - (M3) Width W + 1e-4: mass 0.999913.
  - (M4) An offset range up to D + 1e-3 breaks the comparison.

## 4. Objections
None of mine is load-bearing.
1. The mass lemma has almost no slack (2eps/T ≈ 6.5e-6), and the wall and gap hypotheses are exactly tight at q = 1 - E. Floating chords or q >= 1 - E would be invalid; the written proof is exact and strict.
2. The five-chain proof is terse about why a 5-clique gives y-disjoint boxes. The argument is correct; at most a clarifying sentence could be added.
3. Optional: the root identity gives the exact profile range [w*(d), W] and could replace the concavity paragraph.

## 5. Coverage and exact remaining gap
- Replay supports CM9: at L <= V some width is > W, so some tilt is > t_W > 9 deg.
- It stays CONDITIONAL on the analytic audit (cm9-audit-analytic) and on master acceptance.
- Scope: the whole 17-dimensional tilt cube up to 9 deg, with no counting restriction.
- It is NOT a side-length lower bound. E1 (tilts > 9 deg) is untouched, the lower bound stays 4.5625, and G is unresolved.
- LaTeX was checked only structurally (no engine is available).

## 6. Files
kernel.py, check_constants.py, check_geometry.py, check_profile_scope.py, check_controls_e1.py, check_mutations_geometry.py, run_all.py; summaries constants_summary.json, geometry_summary.json, profile_scope_summary.json, controls_e1_summary.json, mutations_geometry_summary.json, audit_summary.json.

## 7. Hashes
kernel.py fea6a162; check_constants.py 0ea24bdd; check_geometry.py 398fc2aa; check_profile_scope.py 342dda11; check_controls_e1.py ce6ae6a1; check_mutations_geometry.py 45f76148; run_all.py b4e7f4df.

## Overall

My independent exact replay supports CM9 and found no objection. The theorem still needs the analytic audit and master acceptance before anyone relies on it. It is not a side-length lower bound, and E1 is not excluded.

### 1 Constants, strict surplus B>4V-14, w(9deg)^2=(3+sqrt5)/4, squaring direction — SOUND

All constants recomputed from V, W, eps with Fraction. They match the tex table, all five margins and certificate.json. All 19 hypotheses hold. Surplus = 42136531/774700625 > 1/20. The Q(sqrt5) derivation is exact and uses a positive-base squaring guard. An independent pi/sin/cos bracket gives w(pi/20) < W and t_W in (9.026006975, 9.026006977) deg. Every mutation is rejected and constant typos are detected.

Repair / gap: none

Evidence: teams/team-a/runs/20260923-02/cm9-audit-replay/check_constants.py, teams/team-a/runs/20260923-02/cm9-audit-replay/constants_summary.json

### 2 Exact geometry at extreme rational rotations (mass lemma; pinned profile on [w0,W]) — SOUND

COMPUTED sampling only; this supports the analytic proof and does not replace it. 1,134 actual exact chains, 137,214 mass cases and 1,072 profile cases showed no violation. The closed-form chord equals the polygon chord in every case. The mass bound is tight at 2eps/T ≈ 6.45e-6, and the profile is near-equality at (W-, D).

Repair / gap: Finite sampling; continuum coverage rests on the written proof (own derivation found it correct).

Evidence: teams/team-a/runs/20260923-02/cm9-audit-replay/check_geometry.py, teams/team-a/runs/20260923-02/cm9-audit-replay/geometry_summary.json

### 3 replay.json axis counterexample and restriction of profile to pinned squares — SOUND

Replayed with my own code: an axis square at offset D has chord 0 < h(D) = 1292256919/2837263569. I found new exact tilted counterexamples below w*(D) ≈ 1.05109, and the cutoff is sharp. The tex applies the profile only at line 207 to the pinned squares, and the other fourteen use only Lemma mass.

Repair / gap: optional: root identity T(l_h(w)-2d)=(W-w)((W-2d)w-(2dW-1)) gives exact range [w*(d),W]

Evidence: teams/team-a/runs/20260923-02/cm9-audit-replay/check_profile_scope.py, teams/team-a/runs/20260923-02/cm9-audit-replay/profile_scope_summary.json

### 4 Six-offset cancellation — SOUND

Exact symbolic identity in V, q, u1, u2, u3: the offsets sum to V-2q, and Sum h = (6W-2V+4q)/T = B. The incidences are distinct with no repeat per line. The identity also holds exactly on 1,134 actual chains.

Repair / gap: none

Evidence: teams/team-a/runs/20260923-02/cm9-audit-replay/check_profile_scope.py, teams/team-a/runs/20260923-02/cm9-audit-replay/check_geometry.py

### 5 Negative controls (E1 exact at V, legacy E1, mutations) — SOUND

Team B's E1 at V is re-verified as admissible (exact). It has 7 widths > W, so it is not excluded. Across 144 chains: 0 mass failures for width <= W; 304 failures for width > W; line totals <= L; total <= 4V - 0.62. Legacy E1 gives the same (COMPUTED). Mutations M1-M3 give exact counterexamples to the perturbed lemmas.

Repair / gap: none

Evidence: teams/team-a/runs/20260923-02/cm9-audit-replay/check_controls_e1.py, teams/team-a/runs/20260923-02/cm9-audit-replay/controls_e1_summary.json, teams/team-a/runs/20260923-02/cm9-audit-replay/check_mutations_geometry.py, teams/team-a/runs/20260923-02/cm9-audit-replay/mutations_geometry_summary.json

### Supplementary own derivation of CM9 lemmas and final count — SOUND

Every step derived independently from PROBLEM.tex: box, five-chain, pins and w0 for the SAME three squares, chord profile, mass lemma with the zero-contribution case, pinned profile, offsets, count, and the 9-degree comparison. No load-bearing objection. This is not a substitute for the dedicated analytic audit (cm9-audit-analytic).

Repair / gap: CM9 stays conditional until the analytic audit and master acceptance close.

Evidence: teams/team-a/runs/20260923-02/cm9-audit-replay/REPORT.txt

## excluded_domains_if_sound

If CM9 is accepted: every admissible packing with L <= 11689/2500 and all widths <= 2289/2000 is excluded. That is, all unsigned tilts <= t_W ≈ 9.026 deg (in particular <= 9 deg), with any number of tilted squares. Nothing is excluded for packings with some tilt > t_W, and no side-length lower bound follows.

## adversary_should_attack

Attack the continuum argument, not the samples:
- the five-chain extraction (y-disjointness from an x-clique; greedy colouring equals clique number);
- the mass lemma's wall and gap bounds, which are tight only to 2eps/T, especially the window-in-one-gap step with a closed versus open window;
- the claim that the three pinned squares are the same in the w0 bound, the pins and the probes.
Also compare with the analytic worker's verdicts.


## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/cm9-audit-replay/REPORT.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/cm9-audit-replay/REPORT.md
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/cm9-audit-replay/kernel.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/cm9-audit-replay/check_constants.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/cm9-audit-replay/check_geometry.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/cm9-audit-replay/check_profile_scope.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/cm9-audit-replay/check_controls_e1.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/cm9-audit-replay/check_mutations_geometry.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/cm9-audit-replay/run_all.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/cm9-audit-replay/constants_summary.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/cm9-audit-replay/geometry_summary.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/cm9-audit-replay/profile_scope_summary.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/cm9-audit-replay/controls_e1_summary.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/cm9-audit-replay/mutations_geometry_summary.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/cm9-audit-replay/audit_summary.json
