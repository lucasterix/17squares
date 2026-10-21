<!-- Materialized by the Team A spawner from the worker's structured final output. -->

# Result — c14-orbit20

## Summary

REPORT (c14-orbit20, Team A run 20260923-03, family A-14, constant orbit {(1,1),(2,2)}; inputs at 0b065d6). Full text: REPORT.txt (the harness refused a later REPORT.md write, so REPORT.md is only the early stub). Proofs: ORBIT20.md. Every exclusion is CONDITIONAL on C14-TOK (e),(g), which is a candidate, audited SOUND but not master-accepted, and on C14X.md sections 1-4 (adversary-SOUND). Not used: RP3/RP4, MP6/MP7, CM9, STRUCT, RP4O1, the fifteen-core closure, C13-TOK, RD-EXT.

Domain: 17 closed unit squares with disjoint interiors, boundary contact allowed, in [0,L]^2 with L <= V, treated in [0,V]^2. Exactly three tilts lie in (1/64, pi/4], and the constant hole set is {(1,1),(2,2)}. Chords are open and phases generic. Cell 0101 means both fat intervals of a T square meet C_1 and miss C_2.

R1 Realizability (HEURISTIC). I ran 320 float penalty/L-BFGS searches over ACTUAL 17-square packings in the pattern: witness starts with the third square in the other hole, grids, diagonal chains and random starts, with free and forced tilt ranges. None reached L <= V.
- Best L was 4.7071068, about 4+1/sqrt2, with two 45-degree squares.
- With T0 and T1 forced into the witness range [35,40] degrees, the best was 4.7167890.
- The pair alone (14 A + 2 T at L=V, typed 0101, Fix) never reached zero overlap in 78 starts; best max overlap 0.0072.
No candidate reached L <= V, so admit_indep_R2 was not needed.

R2 Lost information (exact, own code). First, my own re-derivation of the rows confirms that all 8 coupled witnesses are points of R14^X14. Each of them violates constraints that the relaxation omits:
- L1: the diagonal cores 12 and 21 overlap, by 0.012-0.013.
- L2: the sharp A-A separation fails.
- L3: the T square overlaps the full A square, by about 0.009.
- L4: the full A chords of length >= 1 do not fit when counted from the walls.
- L5: no third unit square of any tilt fits (exact box cover).

R3 Strengthening. Lemmas W+, S1 and S2 are proved necessary conditions: packing implies condition. W+ uses Fix.
- W+ (full-chord insets): q_kl >= #below, q_kl+s <= V-#above, q_kl'-q_kl >= s+#between.
- S1: max(|dx|+|dy|/64, |dy|+|dx|/64) >= 1 for any two A squares.
- S2: a condition for a T square against a full A square (12 options).
Kill: the coupled relaxation with the single extra disjunction aa:12:21 is infeasible at the exact witness tilts for all 8 instances (cells 0101/0202, signs pp/mm/pm/mp). This is shown by exact certificates checked with my independent verifier o20_verify.py. It kills all 10 witnesses: the 2 decoupled ones share cells, signs and tilts with coupled ones. W+ alone kills pp and mm but NOT pm and mp, which remain float-feasible. So the diagonal A-A separation is the decisive loss.

R4 Further discovery, with wl + aa on the 11 diagonal pairs:
- All 118 tested tilt points of (0101,0101), including tilts near 45 degrees, were certified infeasible.
- 26 of the 28 shard cross-pair points were also certified infeasible. Still feasible: (0101,0202) at m=(1/64,1/64), and (010B,020B).
Certified tilings over the whole tilt domain are INCOMPLETE but exact:
- pp: 163 boxes, 0.4062 of the domain, with swap symmetry.
- pm: 83 boxes, 0.2080.
- mm: not started.
All boxes pass the verifier.

Replay (run from the worker directory):
- o20_verify.py certs_point/*.json gives O20 VERIFY PASS.
- o20_verify.py tile certs_tile/H1H1_pp certs_tile/H1H1_pm gives ALL BOXES CERT OK.
- o20_controls.py witness_in certs_point/pt_0101_pp_aa.json gives O20 CONTROLS PASS, including negative controls.
- e1_control.py gives PASS: E1 has 7 tilts > 1/64 and is outside C14.

Code changes are disclosed in ORBIT20.md section 4: copied c14x files, with a float-LP fix and new o20_* modules. The producer verifier was not used as evidence.

## Status: partial

### TEAM-A-R04-C14O20-SEARCH — HEURISTIC

320 float runs of actual 17-square packings in the orbit-20 pattern (14 squares of tilt <= 1/64 in non-hole cells, 3 T squares; witness, grid, diagonal, random starts; free and forced tilt ranges) found no L <= V; best L = 4.7071068 (~4+1/sqrt2); T0,T1 in [35,40] deg: 4.7167890; pair-level 16-square realisation at L=V never reached zero overlap (best 0.0072).

Domain: Float discovery over actual packings; class-restricted control evidence, not a proof.

Replay: `cd teams/team-a/runs/20260923-03/c14-orbit20 && /opt/homebrew/bin/python3 summ_search.py runs/*.jsonl`

### TEAM-A-R04-C14O20-LOST — COMPUTED_RIGOROUS

At each of the 8 coupled const-0 witnesses (exact): cores 12,21 overlap by 0.0122-0.0127 (L1), sharp A-A separation fails on 14 pairs (L2), T vs full A square fails on 4-6 pairs by ~0.009 (L3), full A chords >=1 from the walls infeasible on 484-781 of 999 rational lines per axis (L4), and no unit square of any tilt fits in the complement of the 2 T squares and 14 cores (L5, exact box cover). T-T separation is exact in the relaxation.

Domain: The 8 coupled witness points (relaxation points, not packings); every check is a necessary condition for an actual packing with those positions.

Replay: `cd teams/team-a/runs/20260923-03/c14-orbit20 && /opt/homebrew/bin/python3 wit_analyze.py --grid 1000 --depth 8 witness_in/*.json`

### Lemma S1 (A-A separation) — PROVED

Two closed unit squares with unsigned tilts <= 1/64 and disjoint interiors, centres differing by (dx,dy), satisfy max(|dx|+|dy|/64, |dy|+|dx|/64) >= 1.

Domain: All pairs of A squares; separating axis theorem.

### Lemma S2 (T vs full A square) — PROVED

For a T square with tilt box m in [m0,m1] and an A square (tilt <= 1/64), D = C - z satisfies one of 12 options with K=(1+W)/2, W = w_lo(1-eps^2/2) - |c-a|_hi*eps: +-u.D >= K, +-v.D >= K, sx*Dx + sy*Dy/64 >= K, sy*Dy + sx*Dx/64 >= K.

Domain: All T/A pairs with disjoint interiors; implemented, not needed for the results.

### Lemma W+ (full-chord insets) — CONDITIONAL

In C14^c with hole set H: q_kl >= #occupied cells below in column k, q_kl + s <= V - #above, q_kl' - q_kl >= s + #occupied between; same for p along rows.

Domain: C14^c({(1,1),(2,2)}) (any constant hole set); uses Fix.

### TEAM-A-R04-C14O20-KILL — CONDITIONAL

The coupled R14^X14 plus the single disjunction aa:12:21 (Lemma S1) is infeasible at the exact witness tilts for all 8 instances (cells 0101,0101 / 0202,0202; pp,mm at m=(8490713/25600000,1828193/5120000); pm,mp at m=(2163319/6400000,2163319/6400000)); hence all ten const-0 witnesses are killed. W+ alone kills pp,mm but not pm,mp. Depends on C14-TOK (e),(g) (candidate).

Domain: C14^c({(1,1),(2,2)}), L <= V, point tilt boxes at the witness tilts.

Replay: `cd teams/team-a/runs/20260923-03/c14-orbit20 && /opt/homebrew/bin/python3 o20_verify.py certs_point/*.json && /opt/homebrew/bin/python3 o20_controls.py witness_in certs_point/pt_0101_pp_aa.json`

### wl-only negative — COMPUTED

R14^X14 with only the Lemma W+ boxes is float-feasible (B&B leaf with feasible LP satisfying every disjunction) at the pm/mp witness tilts of 0101 and 0202.

Domain: Point tilts; float discovery.

### TILE-PARTIAL (0101,0101) — CONDITIONAL

With wl + aa on 11 diagonal core pairs, no packing of C14^c({(1,1),(2,2)}) has two T squares in cell 0101 with signs (+,+) and tilt pair in the 163 certified boxes or their swaps (0.4062 of the tilt domain), or signs (+,-) in the 83 certified boxes (0.2080). Depends on C14-TOK.

Domain: Tilt domain [1/128,41422/100000]^2 in m=tan(t/2); incomplete coverage.

Replay: `cd teams/team-a/runs/20260923-03/c14-orbit20 && /opt/homebrew/bin/python3 o20_verify.py tile certs_tile/H1H1_pp certs_tile/H1H1_pm && /opt/homebrew/bin/python3 tile_area.py certs_tile/H1H1_pp certs_tile/H1H1_pm`

### Point scans — COMPUTED

All 118 tested tilt points of (0101,0101) (pp 36, pm 61, mm 21, up to 44.9999 deg) and 26 of 28 shard cross-pair points are infeasible for the strengthened relaxation (exact certificates found, not saved); (0101,0202) at m=(1/64,1/64) and (010B,020B) stay feasible.

Domain: Point tilts only; discovery.

### E1 negative control — COMPUTED_RIGOROUS

E1 has exactly 7 unsigned tilts > 1/64 (exact from 60-digit data), so it is not in C14 and no statement here can contain it.

Domain: archive/legacy_workspace/candidate_data.json

Replay: `cd teams/team-a/runs/20260923-03/c14-orbit20 && /opt/homebrew/bin/python3 e1_control.py`

## Remaining gap

The witnesses are killed only at their tilts. The pair job (0101,0101) is not fully tiled: pp covers 0.4062 of the domain, pm 0.2080, and mm was not started. The job (0202,0202) has not been run; it is the half-turn image. Closing orbit 20 also needs a closed sub-pair for every one of the 56 distinct-cell triples. Point data suggest that 26 of the 28 cross pairs might close under the strengthened relaxation, but each needs a full tiling for 4 sign pairs. Everything is CONDITIONAL on C14-TOK. G and the Lean objective are unresolved, and 73/16 and E1 are unchanged. The hard tiling region lies next to t = 45 degrees, where boxes of about 0.0032 in m are needed.
