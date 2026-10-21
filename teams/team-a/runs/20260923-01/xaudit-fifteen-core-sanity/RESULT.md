<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_3258e3ad-8c7). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — xaudit:fifteen-core-sanity

## Summary

# xaudit-fifteen-core-sanity: non-author adversary of fifteen-core-sanity

(The harness refused a REPORT.md write, so this report is REPORT.txt.)

- Claim ID / approach family: audit of TEAM-A-R02-FCUB and FCS-EXACT-RATIONAL (family A-SANITY), with the witnesses P_h and exact_out/best_forced.json, and the author's stated weakest step.
- Producer: worker fifteen-core-sanity, run 20260923-01, wave 4. Its files are uncommitted working-tree files on codex/team-a (HEAD 911ada5), so the audit pins them by sha256: exact_q2.py 10a750d4..., exact.py c56970b5..., replay.py c8ef2459..., exact_out/best_relax.json 4623dd2f..., exact_out/best_forced.json 4da7bfbc..., controls/e1_rational_at_V.json 80517f41... (identical to `git show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json`).
- Auditor: xaudit-fifteen-core-sanity (Team A, non-author). No code was imported from the producer. For information only, the producer's exact_q2.py and replay.py were run on a copy (producer_copy/). They reproduce the producer's printed outputs. They are not used as evidence.
- Status: audit complete. TEAM-A-R02-FCUB is SOUND. FCS-EXACT-RATIONAL is SOUND. Four side remarks that nothing depends on are repaired or rescoped (O1-O4). The independent float search (HEURISTIC) found no class packing below 4 + 1/sqrt2, and none at L <= V.
- Domain and conventions audited: actual admissible packings as in PROBLEM.tex. The squares are closed, interiors are pairwise disjoint and boundary contact is allowed. "Class" means at least fifteen squares with unsigned tilt tau = dist(theta, (pi/2)Z) <= 1/64 rad, as in the closure under test (c6f8e6f) and TOKEN_STRUCTURE cor:packing. No relaxation is involved, so there is no relaxation-direction issue.

## Verdicts
- TEAM-A-R02-FCUB (producer: PROVED): SOUND. Own proof and own exact Q(sqrt2) replay, with two independent interior tests plus an L1 test.
- FCS-EXACT-RATIONAL (producer: COMPUTED_RIGOROUS): SOUND. Own Fraction replay: containment, SAT, exact clip area, certified tilt enclosures, exact F <= D, and L > V.
- Witness P_h: confirmed. Witness best_forced.json: confirmed; its exceptional tilts lie in [44.8733, 44.8941] deg.

## TEAM-A-R02-FCUB: own derivation
Statement. For every real L >= 4+h, with h = 1/sqrt2, there are 17 closed unit squares in [0,L]^2 with pairwise disjoint interiors: sixteen of tilt 0 and one of tilt pi/4. So inf{L : a class packing exists} <= 4+h < 4.7071068. Dependencies: none.

Proof. Take L = 4+h. Monotonicity in L is trivial.
(a) R_{pi/4}(1/2,1/2) = (0,h), so the pi/4 square about c is the closed L1 ball D = {|p-c|_1 <= h}, with interior {|p-c|_1 < h}. Here c = (1+h/2, 3+h/2).
(b) Axis squares: B_ij = [i,i+1]x[j,j+1] (i=0..3, j=0,1) and A_xy with x in {0,1+h,2+h,3+h} and y in {2,3+h}. All lie in [0,4+h]^2. Their interiors are disjoint: the B squares are grid cells; the line y=2 separates B from A; within A, the x gaps are 1+h, 1, 1 and the y gap is 1+h.
(c) D lies in [1-h/2, 1+3h/2] x [3-h/2, 3+3h/2], inside [0,4+h]^2.
(d) D against the B squares: every B point has y <= 2 < 3-h/2. D against A with x >= 2+h: |p_x-c_x| >= 1+h/2 > h. D against the four crossing squares: |p_x-c_x| >= h/2 and |p_y-c_y| >= h/2, so |p-c|_1 >= h. Equality holds only at (1,3), (1+h,3), (1,3+h) and (1+h,3+h).
(e) 17 squares, sixteen of tilt 0. 4+h = 4.70710678... < 4.7071068 rounds the upper bound upward, the safe direction. QED

This agrees with the producer's proof step by step. Exact replay (xcheck.py [1]): weak SAT and the exact Sutherland-Hodgman intersection area in Q(sqrt2) agree on all 136 pairs. The L1 test gives equality for exactly the 4 corner squares. The bounding box is exactly [0,4+h]^2. Four mutations are rejected: the diamond moved up or down by 1/1000, L reduced by 1e-12, and the 1+h column moved left by 1/1000.

## FCS-EXACT-RATIONAL: own replay (xcheck.py [2])
All checks are exact:
- c^2+s^2 = 1 for every square, and every vertex lies in [0,L]^2.
- For every pair, SAT and a zero clip area agree.
- Tilts are enclosed by alternating arctan series, with pi from Machin's formula (width < 1e-41). All tilts are decided.

best_relax.json: L = 4.707110611241... (exact rational). 16 tilts are certified <= 1/64; the remaining tilt is 44.98947 deg. L > V and L > 4+h.

best_forced.json: L = 449394205122733/95471118200000 exactly. 15 tilts are certified <= 1/64; the other two are certified at 44.873328 and 44.894048 deg (so >= 44.87). F = 1.477232 <= D = 34457/20000 by exact comparison, with gamma = V-4 and s = 3937/4000. L > V.

For both files, two mutations are rejected: a 1% contraction and a -1e-9 translation. The producer's lower bounds (44.9893; 44.8939, 44.8732) lie below my enclosures, as they should.

## Negative control (E1)
My own git-show copy of Team B's E1 at L = V passes my checker as admissible. It has 10 tilts certified <= 1/64 and 7 certified > 1/64, so it is certified not in the class. Neither audited statement excludes anything.

## Objections (none load-bearing)
O1. The producer's remark in the "Exact rationalisation pipeline" section says: "tilt >= 38 deg gives w >= 1.4037 and f <= 0.748".
- In fact w(38 deg) = sqrt2 cos 7 deg = 1.403672 < 1.4037 (certified), and f = 0.74814 > 0.748. Both roundings go in the unsafe direction.
- Repair (certified): w >= 1.4036, and f is decreasing because 2 gamma > 1. So f <= 0.7483 and F <= 1.4966 < D.
- The claim does not rely on this remark: F <= D is checked exactly.

O2. "F <= D regime" uses the SC1 constants defined at L = V. At L > V it only labels the two exceptional tilts arithmetically. It says nothing about the regime at L <= V. Resolved by rescoping.

O3. The conditional claim "(V, 4+h] if the closure is accepted" needs the threshold to be attained for the strict lower end.
- Own proof by compactness: the class conditions are closed and the configuration space is compact, so the threshold is > V.
- The claim stays CONDITIONAL on c6f8e6f, which is a candidate, not master-accepted. It depends on TKPG, TA1, SC1, family C's R and T1, and TEAM-A-R01-STRUCT for the JX route.

O4. Two wording issues:
- "which is why L = 4+h" is not a lower bound.
- The "900 class records" are 898 class records plus 2 profile_m14 (14-core) records. I parsed them myself: none has L <= V, apart from the infeasible E = 0.15 control.

Pipeline note: exact.py clips core tilts at |t| = 1/128, which gives |s|/c > 1/64. This can only undercount class squares, which is the safe direction. Neither JSON is affected.

## Weakest step
(a) Topologies with cores far from the grid do not occur. It is certified that ell(1/64) >= 3937/4000 = s and 5s = 4.92125 > 4+h. So the audited TKPG cor:packing forces a 4+4+4+3 core grid for every class packing with 4 < L < 4.92125.

(b) I ran my own float search (HEURISTIC): an SAT-depth penalty, a variable-L stage capped at 4.76, then a fixed-L continuation.
- Controls: E1 scaled to 4.72 returns to within 8.0e-5 of U. P_h scaled to 4.80 returns to 4+h+1.9e-6.
- Starts: 175 in total. They include the author's suggestion (one exceptional square in the missing cell, the other at a separate channel crossing, with tilts 5-45 deg), random and noisy starts, and six fixed intermediate tilt pairs.
- 29 starts ended feasible, a weak rate. None reached L <= V and none reached L < 4+h. The best was 4+h+6.7e-6, of P_h type.
- One start ended at 4+h+4.1e-5 with the second tilt at 6.84 deg. This was not made exact.
- Of the fixed tilt pairs, only (30,10) deg was feasible, at 4.7439.
- These results agree with the producer's R1/R3 but exclude nothing.

## Coverage and gap
SOUND: the class threshold is <= 4+1/sqrt2 < 4.7071068. The subclass with exactly two tilts > 1/64 has threshold <= 449394205122733/95471118200000; by M1 the two classes coincide at L <= V. These are upper bounds only: they are consistent with c6f8e6f but give it no support. The closure is candidate-only, and the audited statements use none of RP3/RP4 (audited by Team A, not master-accepted), MP6/MP7 (unaudited), STRUCT or RP4O1.

Remaining gap: the class threshold within (V, 4+h] (conditional) is undetermined. G is unresolved; the recorded bound is 4.5625.

Replay: `cd teams/team-a/runs/20260923-01/xaudit-fifteen-core-sanity && /opt/homebrew/bin/python3 xcheck.py` (exact, about 1 s, 41 ok lines, "XCHECK ALL PASS"). Also: xcontrol.py, `sh run_search.sh`, xsumm.py, xexact.py (its self-test on the float P_h gives an exact admissible packing at 4.707110488 with 16 tilts certified).

Hashes: xcheck.py c13754a2, xsearch.py 02fb8b11, xcontrol.py 91d2aca9, xexact.py 1ddc017b, xsumm.py 888c5cd1, run_search.sh 9dcba4c2.

### TEAM-A-R02-FCUB — SOUND

I re-derived the proof myself. The pi/4 square is the closed L1 ball of radius h = 1/sqrt2 about (1+h/2, 3+h/2). It touches the four crossing squares only at corners and lies at L1 distance > h from every other square. The 16 axis squares are pairwise disjoint and contained in [0,4+h]^2. The exact Q(sqrt2) replay agrees: SAT and the exact clip area match on all 136 pairs, the L1 test holds, the bounding box is exactly [0,4+h]^2, and 4 mutations are rejected. The rounding 4+1/sqrt2 < 4.7071068 goes in the safe direction, and monotonicity in L is trivial. There are no dependencies. The class is the 'at least fifteen tilts <= 1/64' class of c6f8e6f and TOKEN_STRUCTURE.

Repair / gap: None needed. Scope note: for the subclass with exactly two tilts > 1/64 (the one M1 forces at L <= V), use best_forced, which gives an upper bound of 449394205122733/95471118200000. Related remark (O3): 'threshold in (V, 4+h]' is CONDITIONAL on c6f8e6f and needs the compactness argument supplied in the report.

Evidence: teams/team-a/runs/20260923-01/xaudit-fifteen-core-sanity/xcheck.py, teams/team-a/runs/20260923-01/xaudit-fifteen-core-sanity/REPORT.txt, teams/team-a/runs/20260923-01/fifteen-core-sanity/exact_q2.py

### FCS-EXACT-RATIONAL — SOUND

Own Fraction replay of both files. Every square has c^2+s^2 = 1, every vertex is contained, and SAT agrees with a zero exact clip area on every pair. Tilts are certified with Machin-pi arctan enclosures and all are decided. best_relax: L ~ 4.7071106112, 16 tilts certified <= 1/64, the remaining tilt 44.98947 deg. best_forced: L = 449394205122733/95471118200000, 15 tilts certified <= 1/64, the two exceptional tilts 44.873328 and 44.894048 deg, F = 1.477232 <= D = 34457/20000 exactly. Both have L > V (and L > 4+h). The E1 control at V is admissible and certified not in the class (10 tilts <= 1/64, 7 > 1/64). Mutations are rejected.

Repair / gap: Two side remarks need changes; the claim itself relies on neither. O1: the report's 'tilt >= 38 deg gives w >= 1.4037, f <= 0.748' rounds in the unsafe direction, since w(38 deg) = 1.403672. Repaired to w >= 1.4036, f <= 0.7483, F <= 1.4966 < D (certified). O2: at L > V, 'F <= D regime' only labels the tilts arithmetically, using the SC1 constants at L = V.

Evidence: teams/team-a/runs/20260923-01/xaudit-fifteen-core-sanity/xcheck.py, teams/team-a/runs/20260923-01/fifteen-core-sanity/exact_out/best_relax.json, teams/team-a/runs/20260923-01/fifteen-core-sanity/exact_out/best_forced.json, teams/team-a/runs/20260923-01/xaudit-fifteen-core-sanity/e1_rational_at_V.json

## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-fifteen-core-sanity/REPORT.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-fifteen-core-sanity/verdicts.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-fifteen-core-sanity/xcheck.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-fifteen-core-sanity/xsearch.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-fifteen-core-sanity/xcontrol.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-fifteen-core-sanity/xexact.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-fifteen-core-sanity/xsumm.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-fifteen-core-sanity/run_search.sh
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-fifteen-core-sanity/xexact_selftest.jsonl
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-fifteen-core-sanity/e1_rational_at_V.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-fifteen-core-sanity/runs/
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-fifteen-core-sanity/producer_copy/
