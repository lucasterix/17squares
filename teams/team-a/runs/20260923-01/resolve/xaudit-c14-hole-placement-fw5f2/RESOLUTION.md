<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_ada48bba-bae). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Objection resolution — resolve/xaudit-c14-hole-placement-fw5f2

- resolution: **repair**
- severity_if_defect: proof-gap
- files: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-c14-hole-placement-fw5f2/REPORT.txt, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-c14-hole-placement-fw5f2/RESULT.json, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-c14-hole-placement-fw5f2/check_pat_repair.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-c14-hole-placement-fw5f2/check_pat_repair.log, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-c14-hole-placement-fw5f2/flt_diag_explore.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-c14-hole-placement-fw5f2/flt_diag_minkowski.py

## Derivation

Objection resolution -- xaudit-c14-hole-placement, item PAT (LINE-near)
(The harness refuses .md writes, so the report is REPORT.txt in this directory. It follows the template sections.)

- Claim / family: TEAM-A-R03-C14P-PAT (family A-14), Theorem PAT, part (LINE-near). New lemma: DFO ("diagonal forces orthogonal"), PROVED.
- Producer: c14-hole-placement, run 20260923-01. Its files are untracked, so there is no producer commit (worktree HEAD 350180e). SHA-256 prefixes: PLACEMENT.txt b974575c7b2bcf10, holes_classify.py d3258119ac44041c, line_bins.txt 7ea40622c76b9dd2, home_bins.txt 6f35fc68d99bc112. These match the versions the auditor audited.
- RESOLUTION: REPAIR. Severity: proof-gap. The statement and all numerical conclusions are unchanged. PAT (LINE-near) stays CONDITIONAL on the same dependencies as before.

1. Verdict on the objection
The disputed step is "LINE: Lemma LINE applies to S(T)". Lemma LINE assumes that S(T), the set of band boxes T meets with positive area, lies in one row or one column. PAT's proof establishes only that S(T) is contained in S1 u S2 and that its boxes are pairwise king-adjacent. holes_classify.py classes a pattern as LINE when every king-clique lies in a line OR is a diagonal pair; it skips diagonal cliques without justification. The objection is therefore right that the proof as written is incomplete.

My own enumeration (check_pat_repair.py Part A; own code) confirms: exactly 17 of the 35 LINE-near orbits admit a diagonal king-clique, namely 11 of type X/Y, all 6 of type XY, and none of type C. An example is supports {(0,0)} and {(1,1),(2,1)}. No LINE-far orbit admits one. No LINE-class orbit has a king-clique of 3 or more boxes. All the orbit counts (21/154/42, 35, 86) are reproduced.

The objection's premise, however, holds only at the level of the clique enumeration. By Lemma DFO below, no actual square has S(T) containing a diagonal pair in a LINE-class pattern. So the step's conclusion is true: the statement was correct and only its justification was missing.

2. Lemma DFO (PROVED, analytic, all tilts)
Setup: a, h > 0, with open boxes B- = (-a-h,-a)^2, B+ = (a,a+h)^2, O1 = (a,a+h) x (-a-h,-a), O2 = (-a-h,-a) x (a,a+h).
Statement: no closed unit square T has int T meeting both B- and B+ while missing both O1 and O2. For a closed convex T and an open box, positive area is equivalent to int T meeting the box. The anti-diagonal case follows by the reflection x -> -x. With a = d/2 and h = s-d, these are the four band boxes around the gap intersection ((k+1)s+d/2, (l+1)s+d/2).

Proof.
(1) int T and O1 are disjoint open convex sets, so they can be separated. Take Delta = T + (-cl O1), a convex polygon; separation gives h_Delta(n) <= 0 for some n. Delta is the intersection of its edge half-planes, so some edge has h_Delta(n_E) <= 0. Edge normals of Delta are edge normals of T or +-e_x, +-e_y. So (*): max_T n1.x <= min_{cl O1} n1.y for some such n1.
(2) Axis normals are impossible. Each of them would confine T to {x<=a}, {x>=a+h}, {y<=-a-h} or {y>=-a}, and each of these misses B+ or B-.
(3) Take p+ in int T n B+ and p- in int T n B-. Both satisfy n1.p < max_T n1.x. The corner formulas are:
   inf_{B+} n.x = au + h min(u,0) + av + h min(v,0)
   inf_{B-} n.x = -au - h max(u,0) - av - h max(v,0)
   min_{O1} n.y = au + h min(u,0) - av - h max(v,0)
   Comparing them gives v(2a+h) < 0 and u(2a+h) > 0, so n1 = (u,v) lies in the open fourth quadrant. By the point reflection, O2 yields an edge normal n2 in the open second quadrant.
(4) Edge normals of a square differ by multiples of 90 degrees. The angle from n1 to n2 lies strictly between 90 and 270 degrees, so n2 = -n1.
(5) The width of T in direction n1 is 1. The two separations give 1 <= min_{O1} n1.y - max_{O2} n1.y = a(u-v) + a(u-v) = 2a(u-v).
(6) Let e = (-v,u) = (|v|,u), the other edge normal. The width of T along e is 1, and p+ and p- are interior points, so e.p+ - e.p- < 1. But e.p+ - e.p- > 2a(u+|v|) = 2a(u-v) >= 1. This is a contradiction. QED
The two conditions in steps 5 and 6 split at tilt 45 - arccos(1/(d sqrt2)) = 28.22 deg, which matches the producer's float remark. Consequence: Lemma HOME's diagonal-pair alternative never occurs.

3. Repair: replacement text for the proof
"In a LINE-class pattern, S(T) lies in a row or column for every T square. Suppose S(T) contains a diagonal pair B, B' of a 2x2 block. The block's other two boxes are band boxes of G. By DFO, T meets one of them, O. Then {B, B', O} is a 3-clique in S1 u S2, which contradicts the LINE class. So the boxes of S(T) are pairwise orthogonally adjacent. The grid graph has no triangles, so |S(T)| <= 2 and S(T) lies in a line. Hence Lemma LINE applies."
Then BGA (N=14) and Lemma LINE give sum ML(t_i) <= 2h^2, as before.

The auditor's alternative repair is also valid. Part C checks it exactly: 603/10000 > max ML = 60237569/10^9, the HOME bins tile [0,28], ML = 0 above 55/2, and ML <= the HOME bound on every piece of [0,45]. That route depends on the COMPUTED_RIGOROUS Lemma HOME; the DFO route does not.

Conclusions (Part D, exact): all three tilts <= 12.5 deg is impossible, since 3 min ML = 304677/2500000 > 2h^2. t_mid <= 5 deg forces t_max > 26 deg. LINE-far and HOME are unaffected.

4. Dependencies
- DFO: PROVED here.
- BGA: SOUND per the auditor's re-derivation. It uses the core lemma (TKPG, inherited-audited).
- Lemma LINE: COMPUTED_RIGOROUS. Producer certificate plus the auditor's independent replay (46/46). I read only the status fields.
- HP-CLASS: CONDITIONAL on TEAM-A-R02-C14-TOK (a)-(e),(g), a candidate not master-accepted, and on the auditor's contiguity repair.
- S(T) contained in S1 u S2: re-derived here.
- Not used: RP3/RP4 (Team-A-audited, not master-accepted), MP6/MP7 (unaudited), STRUCT/RP4O1 (candidates), and HOME on the main route.

5. Replay
In the resolve/xaudit-c14-hole-placement-fw5f2 directory, run `/opt/homebrew/bin/python3 -B check_pat_repair.py`. The last line should read PAT_REPAIR PASS (about 8 s). The checker's sha256 prefix is 04e9d998389a2179.
Part B1 checks the identities of steps 5-6 exactly at 4000 rational normals. Part B2 samples 6000 exact rational squares: 1396 meet both diagonal boxes, and all of them also meet an orthogonal box. B2 is a sample for information, not a proof. The flt_*.py files are HEURISTIC; the Minkowski scan found no diagonal-only placement at any tilt.

6. Controls
E1 at V (Team B exact rationals, git show 49d4f23) has seven tilts > 1/64 rad, so it lies outside C14 and nothing here excludes it. Its squares and the 57 witness squares satisfy DFO, but vacuously: none of them meets a diagonal pair. No producer or auditor code was imported or run.

7. Gap
Nothing new for G. PAT (LINE-near) is restored for all 35 orbits, still CONDITIONAL on C14-TOK and HP-CLASS. The survivors listed in PAT remain, and the recorded lower bound 73/16 is unchanged.
