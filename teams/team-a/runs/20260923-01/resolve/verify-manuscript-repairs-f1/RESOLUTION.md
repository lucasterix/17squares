<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_04ce973d-921). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Objection resolution — resolve/verify-manuscript-repairs-f1

- resolution: **repair**
- severity_if_defect: statement
- files: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f1/REPORT.txt, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f1/resolve_check.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f1/resolve_check.out, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f1/tex_check.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f1/tex_check.out, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f1/M4_REPLACEMENT_auditor.tex, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f1/e1_rational_at_V.49d4f23.json

## Derivation

RESOLUTION: verify-manuscript-repairs, item M4 + f1 REPLACEMENT_sec_complement (SOLUTION.tex lines 1466-1477)

Result: REPAIR. The auditor's replacement text (APPROVED_EDITS.md, M4 block; copied verbatim to M4_REPLACEMENT_auditor.tex, sha256 43934633...86bd216c) is proved correct and sufficient. f1's text as written is not: two of its sentences need the auditor's changes. Severity: statement. Nothing false is load-bearing, and every constant f1 used is true.

SCOPE. Admissible packings of 17 closed unit squares in [0,L]^2 with L <= L0 = V = 11689/2500. Interiors are disjoint and boundary contact is allowed. Tilt tau in [0,pi/4], w = cos tau + sin tau. N_d = #{tau_i > d} (strict). N = N_{1/64 rad}. gamma = L0-4, D = 34457/20000, f(w) = w - gamma(w^2-1).

Dependencies, as in the manuscript: FC1 (thm:fivechain, cor:sevenfortyfive); M1 (cor:onesixtyfour); FF1 (thm:threetilted, cor:threetilted); SC1 (thm:samecell, cor:samecell). All are inherited-audited. No RP3/RP4/MP6/MP7/STRUCT/RP4O1 dependency is used.

1. (i)-(iv) follow from the cited results.
(i) is thm:fivechain. The "hence" is cor:sevenfortyfive: every five-cost with all tilts <= 7.45 deg is >= 2+3/w(7.45 deg) > L0 [margin 5.85e-5].
(ii) is cor:onesixtyfour.
(iii) is thm:threetilted: it excludes "all tilts <= b and N_delta <= 3". So N_delta <= 3 implies max tau > b. My kernel certifies (C1)-(C3) at the constants of cor:threetilted, with window lower bounds:
- (1/64 rad, 8.031 deg): 2.407e-5
- (pi/360, 8.141 deg): 2.24e-5
- (0, 8.289 deg): 9.21e-6
Choices: sigma and b_min are rational lower enclosures of 1/w(delta) and 1/w(b), and z is replaced by z_lo <= z. This only moves the lower end of the (C3) interval up and its upper end down, so the exact window is at least as wide.
(iv) If N = 2, the other fifteen squares have tilt <= 1/64, so hyp:fifteen holds with these two as the remaining squares. thm:samecell gives f1+f2 <= D. cor:samecell's two identities hold exactly. Also w(2.40 deg) < 1041/1000 and w(18.19 deg) < 6311/5000, so the degree statements are rounded in the safe direction.
L < L_B implies L <= L0, because U < 4.6756.

2. Equivalence proof: (i)-(iv) hold iff (i) holds and one of (a), (b), (c) holds.
pi/360 < 1/64, so N_0 >= N_{pi/360} >= N.
Forward direction. (ii) excludes N <= 1.
- N = 2: (iv) gives (a).
- N = 3: N_{pi/360} <= 3 means no tilt lies in (pi/360, 1/64]. N_0 <= 3 means the other fourteen squares are axis-parallel. So (iii) gives (b).
- N >= 4: this is (c).
Backward direction.
- From (a): f is decreasing, since f' = 1-2 gamma w < 0. Also 2f(6311/5000) = D + 2727731/31250000000 > D. So some w > 6311/5000, some tilt exceeds 18.19 deg > 8.289 deg, and all of (iii) holds. (ii) and (iv) are immediate.
- From (b): (iv) is vacuous, and the refinements are exactly (iii).
- From (c): N_0 >= N_{pi/360} >= N >= 4, so (iii) and (iv) are vacuous.
A mechanical enumeration of 11102 abstract states found no mismatch. It mirrors this proof and is not independent of it.

3. The auditor's four changes to f1's text.
C1. Constants 8.0317/8.1416/8.2892.
- These are TRUE: windows 2.747e-7, 2.36e-6, 2.69e-6.
- But the sentence says they follow from cor:threetilted, which states only "up to 8.031/8.141/8.289". That is a citation gap.
- Repair: use 8.031/8.141/8.289, or update cor:threetilted and its certificate at the same time.
C2. "(1/2 deg, 1/64]" mixes units. "(pi/360, 1/64]" is correct. Cosmetic.
C3. The (1 deg, 7.8 deg) instance holds (window 6.979e-3). It cuts class (c) as described:
- Take thirteen tilts 0, one tilt 0.95 deg and three tilts 7.8 deg.
- Then cost(0, 7.8, 7.8, 7.8, 0) <= 4.66321 <= L0, so (i) holds.
- N = 4, N_{1 deg} = 3, and the largest tilt is 7.8 deg <= b.
- So the instance excludes this profile, but (i)-(iv) do not.
"some packings" is acceptable informal usage.
C4. f1 said thm:threetilted "has instances for L < L0". That is inaccurate: the theorem fixes L0 in rho, (C1)-(C3) and the pinning.
- I checked every step of its proof: fivechain, pinning, zones (rho < 1 from 5 sigma > L0), lines, and the count.
- Each step uses L0 only as an upper bound on L, through (C1)-(C3).
- So the proof applies verbatim with L0 replaced by any L1 <= L0. The auditor's wording is correct.
- thm:twotilts has L as a parameter, so it does have instances with L < L0.

4. Remaining sentences are correct.
- FC1TWO: suppose N_{0.924 deg} <= 1. Every five-chain then has at least two interior tilts <= 0.924 deg, so its cost is >= 2 + 2/w(0.924 deg) + 1/sqrt2 > L0 (margin 1.83e-5). This contradicts (i), and 0.924 deg > 1/64, so (ii) follows from (i).
- E1 (decimals as exact rationals):
  - Exactly ten tilts are 0; the others are 36.624 deg once and 39.805 deg six times (float display).
  - N = 7, so E1 is in class (c).
  - Smallest five-tilt cost: ends are the two smallest w and the interior the three largest w. This follows from an exchange argument: the swap changes the cost by (w_i - w_e)(1 + 1/(w_e w_i))/2 < 0.
  - The value is 4.13007 <= U.
  - Team B's exact rational E1 at L = V (49d4f23): I re-checked it here. It has exact frames, containment, and 136/136 separating axes. It has N = 7 and cost 4.13007.
  - Neither packing is excluded; the largest tilt exceeds 7.8 deg.

Optional edits:
(O1) After "> L_0", add "contradicting (i); as 0.924 deg > 1/64, N >= 2".
(O2) Replace "some packings in class (c)" by "the tilt values in class (c) with all tilts <= 7.8 deg and at most three above 1 deg, which (i)-(iv) allow".

EVIDENCE. All code is mine; nothing from producer, auditor or resolver code was imported.
- resolve_check.py -> resolve_check.out: "44 PASS, 0 FAIL", "ALL [CERT] CHECKS PASS". Pi comes from Machin's formula; sin and cos use alternating Taylor sums; rounding to 1e-40 is outward.
- tex_check.py -> tex_check.out: "TEX STRUCTURE: ALL PASS". This is a structural check only; no TeX engine is available.
Replay from this directory:
  /opt/homebrew/bin/python3 resolve_check.py
  /opt/homebrew/bin/python3 tex_check.py

REMAINING GAP. None for this item. It adds no new exclusion: classes (a)-(c) remain open, and G is unresolved. FC1TWO stays a candidate. REPORT.md was refused by the harness, so the report is REPORT.txt.
