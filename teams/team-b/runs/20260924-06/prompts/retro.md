# Worker prompt: retro — known-answer calibration of the pinned free search (B-CONS)

Queue task B-20260923-004 revision 8 ("preserve independent free construction";
choose structures from mathematical information, not an automatic seed increase).
Proposal construction-1 of the design record `../design-wave13/DESIGN_RESULT.json`
with both judges' required changes. A bounded calibration experiment; label all
outputs "verification/infrastructure, zero exclusion content". Launched by the
Team B spawner on 2026-09-24. To resume, relaunch with this text plus the RESUME
NOTE.

---

You are Team B construction worker `retro`. Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-06\retro\ . Read teams/team-b/runs/20260923-01/WORKER_RULES.md, teams/team-b/runs/20260924-02/WORKER_RULES_ADDENDUM_rev7.md (public web READING allowed; no downloads, no external code), teams/team-b/runs/20260923-02/CONSTRUCTION_RULES_v2.md and `git show origin/main:templates/EXPERIMENT_GATE.md`. No git mutations; <= 3 processes; deterministic budgets; Python stdlib + Node.

Question: can Team B's pinned free search (cons-free/cons-obst n-generic kernel: teams/team-b/runs/20260924-04/cons-obst/lib/core_v1.js, energy bit-identical to cons_free_search.js) rediscover, from random starts and at a comparable budget, a recent record that others found "starting from randomness"? This calibrates what our n = 17 nulls mean; it proves nothing about n = 17.

Steps:
0. Zero-CPU coverage table of the publicly documented n = 17 packings (Goebel 1979 4 + sqrt2/2; Hamalainen 1980 ~4.6903559373 (10 axis + 7 at 45 deg); Cantrell 2023 ~4.68012531132; Burns ~4.6776482950; Bidwell 1998 / E1 = U) against Team B's pools and logs (which formulation, E1-dependent or not). Then ONE free-angle polish of one exact cons-lpx record at the Hamalainen level (teams/team-b/runs/20260923-01/cons-lpx/exact/, e.g. SA_ref_4p69035594*) and record whether it descends to U/E1. The primary page says E1 is based on Hamalainen's packing: a non-descent is NOT a known-answer miss and never triggers anything by itself.
1. Primary source: read the Squares-in-Squares page maintained by D. Ellsworth (kingbird.myphotos.cc) and pin, with URL, access date and exact quoted phrases, the n = 28 record (5.82444461667405, Ellsworth, Dec 2025, "starting from randomness") AND the previous n = 28 record from a primary source (do not rely on summaries). n = 29 is optional and weak (similar to a 2004 structure); drop it unless its previous record is pinned from a primary source and budget remains. Do NOT look at the new records' figures/coordinates before the run ends (blindness); if you do, record it.
2. Controls before any step-2 CPU: (a) n-generic build regression: replay 20 committed cons-free B1 records bit-identically at n = 17 (versioned n-generic start families); (b) a VERSIONED n-generic copy of the master verifier (the original hard-codes 17) with an n = 17 equivalence log (E1V: PASS/greater/exit 1 with --require-improvement; 5 exported n = 17 packings); (c) typed E1: algebraic E1 at U only via the K-checker (teams/team-b/runs/20260923-01/rti/kfield.py); (d) SAC17 (`git show origin/main:research/master/shared-angle-20260924/SAC17_POSES.json`) is not a packing and never a seed: each of its two full pose choices must be REJECTED by the exact admission path with exactly the single named conflict; (e) retention negative control (rules v2); (f) a Q(sqrt2) threshold control at n = 10 (s(10) = 3 + 1/sqrt2 is known: a synthetic record at 3 + 1/sqrt2 - 1e-12 must compare 'below' and must fail geometry).
3. Pre-register (prereg.json, before any step-2 CPU): seeds, per-start caps chosen from a <= 10 CPU-min smoke, exactly 300 seeds for n = 28, thresholds (HIT: exact rational packing with L < previous record; REDISCOVERY: float L <= new record + 1e-6), the decision rule R1 (HIT/REDISCOVERY: the route is powerful at this budget) / R2 / R3 (not found at budget B — a record only, no automatic next step; the next step is a master decision). Hard stop 4 CPU-h total including controls.
Any n = 28/29 packing better than the public records is recorded only; nothing is posted or sent anywhere without the user's decision. Report: raw counts, rate per 1e8 evaluation-equivalents normalised against the n = 17 E1 rate of the same binary, validity stage, gain versus accepted results (none), remaining gap, R-verdict; SOURCES.md. Final reply under ~500 words plus the full report text.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json and your files first, continue from next_steps; never overwrite prereg.json or run records.
