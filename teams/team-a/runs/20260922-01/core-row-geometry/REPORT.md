# Claim or experiment — core-row-geometry (family A-CORE)

- Claim ID / approach family: TEAM-A-R01-CORE / actual exceptional-row core geometry (A-CORE)
- Producer and immutable base commit: Team A worker `core-row-geometry`, baseline `c91f22d4ed1227e7af2fe79fa63b3b7825bcfff6`
- Status: in progress (started 2026-09-22); no result yet
- Exact domain and quantifiers: fifteen-core class at `L <= V = 11689/2500`, surviving regime `F <= D` (see BRIEF.md)
- Exact statement: (pending)
- Dependencies: TKPG, TA1, SC1 (inherited audited), see control/claims.json

## Progress log

- [start] Read WORKER_RULES, AGENTS, PROBLEM, STATUS (10 corrections), PROTOCOL, claims.json, templates, BRIEF, PLAN, FAMILIES. Now reading archive sources named in BRIEF.
- [result 1, COMPUTED_RIGOROUS] `core_geom.py` + `rcore_check.py` written (own Fraction code, nothing imported from
  archive scripts). Regressions: N1 (`cands/N1_nop.json`) -> complement of G_1 u G_2 hosts 2 < 3 cores (family C's kill
  reproduced; also its C4 atom B2xC2 fails by 611393793/19113432500000, the same value as family C's "row C2 gap Q2");
  s'-witness at s'=12303/12500 (`cands/ALT_nop.json`) -> 2 < 3 cores (kill reproduced).
- [result 2, COMPUTED_RIGOROUS, negative] PAIR-WITNESS (`cands/PAIRW_p.json`, master's square z=(4556719/3364000,
  112277907/33640000), frame (21/29,20/29), and its reflection in x=V/2; r=3) with explicit row-3 cores p=(0, 7/4, 92/25)
  satisfies ALL 73 atoms of R_core WITHOUT joint budgets (C0,C1,C2,C4,C5): the three exceptional-row cores alone do NOT
  kill PAIR-WITNESS. With joint budgets exactly one atom fails: JB row C2 chord sum, excess 5157563/8400000 (identical to
  family C's regression value). So "kill by cores" is configuration-specific, not a general mechanism; any theorem must
  combine cores with the joint budgets.
- E1 tilt multiset (unsigned, rad): ten 0.0, one 0.639206, six 0.694728 -> only 10 tilts <= 1/64: E1 is outside the
  fifteen-core class (nothing here can exclude it; confirmed as required by BRIEF task 4).
- [result 3, HEURISTIC] `search_rcore.py` (floats, discovery only): 160 restarts WITHOUT the regime constraint
  (`runs/jb_A.jsonl`) found penalty ~1e-9 configurations: a 45-degree diamond centred at (V/2, V/2) (the crossing of the
  column gap [2s,2s+d] and row gap [2s,2s+d]) plus an axis-parallel square in the missing column; every violated atom is
  of size ~eps = sqrt2-gamma-d = 1.36e-5 (the anisotropic margin; family C's gap-hiding mechanism). BUT this pair has
  f_1+f_2 = 1 + sqrt2 - gamma > D, i.e. it lies in the regime F > D excluded by SC1. Regime constraint added;
  second run `runs/jb_B.jsonl` restricted to F <= D.
- [result 4, COMPUTED_RIGOROUS, negative for R_core] Exact near-miss `cands/NCORE_r1.json` (r=1, regime F<=D:
  F = 5013047454731318/2913916471095125 < D): diamond frame (4059/5741,4060/5741) centred at (V/2,V/2) and a partner of
  frame (840/841,-41/841) (tilt 2.79 deg) centred at (51881/12500, 18553/12500), cores p=(1/100,101/100,5353/2000).
  ALL violated R_core atoms are <= 2236627/164795400000 ~ 1.357e-5 (= f_diamond - d, the anisotropic margin eps):
  C4 (two rectangles, 7.5e-6 and 2.1e-6), C5 (four, same values), JB row C2 / col C1 / col C2 (1.357e-5 each).
  Conclusion: at the official scale R_core (cores + pinned + joint budgets, F<=D) is blocked by the SAME eps barrier
  as family C's R; no macroscopic exclusion of the whole surviving regime through R_core is possible, and any exact
  exclusion would have to resolve the eps-level (the blocked "4 eps" route). HEURISTIC: 240 regime-restricted
  restarts (`runs/jb_B.jsonl`) find eps-level configurations only for interior missing rows r in {1,2}; for the wall rows
  r in {0,3} the best penalty is 2.1e-4 (violations ~9e-3).
