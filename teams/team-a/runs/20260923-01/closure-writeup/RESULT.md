<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_3258e3ad-8c7). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — closure-writeup

## Summary

REPORT (closure-writeup, Team A run 20260923-01, wave 4). The harness refused REPORT.md, so REPORT.txt in the directory holds the full report, and a summary follows here.

Claim: TEAM-A-R02-FIFTEEN, a candidate that consolidates three routes at input commit c6f8e6f: A-JX (joint-x-decide), A-JOINT (joint-lp-decide) and A-CORE (core-plus-x).

Statement: for every L <= V = 11689/2500, no admissible packing of 17 unit squares in [0,L]^2 has at least 15 squares of unsigned tilt <= 1/64 rad. Equivalently, every such packing has at least 3 tilts > 1/64.

Conventions: squares are closed, interiors disjoint, contact allowed. The container is enlarged to V. Chords are open, so a supporting line has an empty chord. Bands C_k are open and windows H_m closed. A phase is generic when no probe sits at a core endpoint. M1 is not used.

Main file: FIFTEEN_CORE_CLOSURE.tex, standalone English LaTeX with 13 sections and a hash appendix. It contains:
- the precise statement and scope;
- the dependency chain, each item with statement, proof sketch, exact citation and audit record (file and commit): TKPG, the TA1 steps, family C's R and packing => R, T1 and boundary columns, SC1, and STRUCT W1-W5, the X-lines and Prop G';
- the three routes, each with its relaxation, direction proof, class coverage, certificate counts, verifiers, replay commands and adversary verdict;
- a dependency-robustness table;
- controls, scope, remaining gap, and reproduction.

Route I (A-JX):
- X-mode: 36 classes, 20,844 leaf pairs, 755,924 Farkas leaves, with no F filter. CONDITIONAL on STRUCT.
- R-mode: 2,494,612 Farkas leaves, plus 920 leaf pairs that lie entirely in F > D and are covered by SC1.

Route II (A-JOINT): Theorem J (no configuration of R with F <= D) has 3,086,627 Farkas leaves, then SC1 finishes.

Route III (A-CORE): R_cert, Theorem A and exact box branch-and-bound, with 3,206,184 leaves for r=1 and 16,750,399 for r=0, then SC1.

Every route has a non-author adversary verdict of SOUND:
- Route II has one wording GAP on the C2 near-miss. It is not load-bearing.
- Route III had objection O1, which the adversary repaired.

Robustness:
- The conclusion survives the failure of any single non-shared dependency: STRUCT, SC1, R, T1, AH1, CF1, the analysis of any one route, or any one certificate set.
- TKPG and the TA1 steps are shared by all routes.
- SC1 is the most load-bearing dependency: if it fails, only I-X survives, and I-X is conditional on STRUCT.

Own exact checks:
- closure_hashes.py: ALL PASS. All 62 manifest files match, the 117 tracked certificate files are byte-identical to c6f8e6f, all 134 adversary pins match, and the 16 SC1 files match SHA256SUMS.
- cert2_consistency.py: ALL PASS. The committed Route III task files carry exactly the adversary's per-task kill counts. This closes a gap, because that adversary pinned no certificate hashes.
- closure_constants.py: 52/52 checks pass.
- check_tex.py: PASS. This is a structural check only; no TeX engine was available.

Information-only replays, run with copies of the adversaries' verifiers:
- JX X-mode: PASS.
- JX R-mode: PASS.
- Route II, six classes: COMPLETE.
- Route III r=1: VALID, and every task matches the adversary's records.
- Route III r=0: stopped to free CPU.

Documentation issues found, none load-bearing:
- joint-lp RESULT.md says "2.57M" leaves; the correct figure is 3,086,627.
- CORE_PLUS section 4.2 lists the tests of engine v1, not v2.
- Routes I and II share producer code ancestry. Their certificates are still checked by independent kernels.

Remaining gap: this claim is not master-accepted. R-A disappears; R-B, R-C, R-D and R-E remain, and E1 lies in R-E. G is unresolved, the recorded bound is still 4.5625, and Lean is untouched.

## Status: partial

### TEAM-A-R02-FIFTEEN — COMPUTED_RIGOROUS

For every L <= V = 11689/2500 no admissible packing of seventeen unit squares in [0,L]^2 has at least fifteen squares of unsigned tilt <= 1/64 rad; equivalently every such packing has at least three tilts > 1/64.

Domain: All admissible packings (closed squares, disjoint interiors, contact allowed, unrestricted rotations) with L <= V; not a lower bound for s_17; nothing for L > V.

Replay: `see claim.json replay list (adversary verifiers ax_verify.py, xv_verify.py, xverify.py)`

Evidence: teams/team-a/runs/20260923-01/closure-writeup/FIFTEEN_CORE_CLOSURE.tex, teams/team-a/runs/20260923-01/closure-writeup/claim.json, teams/team-a/runs/20260923-01/xaudit-joint-x-decide/RESULT.md, teams/team-a/runs/20260923-01/xaudit-joint-lp-decide/RESULT.md, teams/team-a/runs/20260923-01/xaudit-core-plus-x/RESULT.md

### Route I-X (TEAM-A-R02-JX) — CONDITIONAL

Same exclusion via R AND X typed LP, 36 classes, 755,924 Farkas leaves, no SC1.

Domain: fifteen-core class at L <= V

Replay: `cd teams/team-a/runs/20260923-01/xaudit-joint-x-decide && /opt/homebrew/bin/python3 ax_verify.py ../joint-x-decide/certs --mode X`

Evidence: teams/team-a/runs/20260923-01/joint-x-decide/JX.md

### CERT-PROVENANCE — COMPUTED_RIGOROUS

All certificate files of the three routes and SC1 are byte-identical to the manifest, to the c6f8e6f blobs and to the adversary pins; the Route III task files carry exactly the adversary-replayed per-task kill counts.

Domain: files in teams/team-a/runs/20260923-01 and the archive family-B

Replay: `/opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/closure-writeup/closure_hashes.py; /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/closure-writeup/cert2_consistency.py`

Evidence: teams/team-a/runs/20260923-01/closure-writeup/CERT_HASHES.json, teams/team-a/runs/20260923-01/closure-writeup/cert2_consistency.json

### CONSTANTS — COMPUTED_RIGOROUS

Every setting constant and every elementary inequality used in the proof sketches holds exactly (52 checks).

Domain: exact rationals

Replay: `/opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/closure-writeup/closure_constants.py`

Evidence: teams/team-a/runs/20260923-01/closure-writeup/closure_constants.py

### Witness E1 negative control

E1 is an actual packing at U < V with 10 near-axis squares and 7 larger tilts. It lies outside the class and is consistent with the theorem.

### Witness s' R-witness

R alone is feasible at s' = 12303/12500. So the R-based routes need gamma + d < sqrt2 at the official scale; X-mode kills this witness.

## Remaining gap

Master acceptance is pending. Four wave-4 items are still open: audit-shared-deps (fresh audit of packing => R), fifteen-core-sanity, the C2 wording resolver, and this synthesis's own non-author adversary. The inputs shared by all routes are TKPG and the TA1 steps. If SC1 fails, only I-X survives, and I-X is conditional on STRUCT. Outside this claim, regimes R-B, R-C, R-D and R-E remain on [4.5625, U), and R-E contains E1. G and Lean are unresolved.

## Adversary should attack

Attack in this order:
1. Whether the TeX misstates any route: the component table, the v2 kill-test list, the counts.
2. Whether the robustness table is right, especially "R not used by III" and "T1 not used by II".
3. The TA1 route through SC1, and whether AH1 is really not needed by Route I (it concerns the alternative source cor:unique).
4. The hash and cert2 checks: are they sound provenance?
5. Whether the reduction L <= V to V, and "at least 15" with the two unselected squares arbitrary, is fully covered by every route.

## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closure-writeup/FIFTEEN_CORE_CLOSURE.tex
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closure-writeup/claim.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closure-writeup/REPORT.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closure-writeup/REPORT.md
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closure-writeup/CERT_HASHES.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closure-writeup/closure_hashes.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closure-writeup/closure_constants.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closure-writeup/cert2_consistency.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closure-writeup/cert2_consistency.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closure-writeup/check_tex.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closure-writeup/make_hash_appendix.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closure-writeup/replay_copies/
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closure-writeup/replay_out/
