# Team B CONDITIONAL coverage ledger — run 20260923-01

Separate from the unconditional ledger (`../20260922-01/COVERAGE.md`), as required
by queue task B-20260922-001 revision 2. Every row states its dependencies. A
row is usable only if every dependency is eventually accepted by the master;
nothing here is claimed accepted. Scale: `V = 11689/2500 = 4.6756 > U`; tilt =
unsigned folded tilt in [0, 45 deg]; width w(t) = cos t + sin t. E1 (tilts
{0 x10, ~36.62, ~39.80 x6}) lies outside every excluded domain below.

## 1. Conditional exclusions at L <= V (small maximal tilt)

| Result | Producer / status | Dependencies | Excluded domain | Contained in CM9? |
|---|---|---|---|---|
| CM9 | master `04b96a7`; Team A audits SOUND (analytic + exact replay, `31385c8`/`aba2542`); independent second proof of the same conclusion: Team A TEAM-A-R03-RD-EXT (`061367e`); master review pending | its own lemmas (chain, chord profile, four-line mass, pinned profile) | every packing with ALL widths <= W = 2289/2000, i.e. all tilts <= t_W where w(t_W) = W; t_W > 9 deg (w(9 deg)^2 = (3+sqrt5)/4 < W^2) | — |
| RP3 / RP4 | master `c91f22d`; Team A audits SOUND (`479b329`); master review pending | lem:chain, lem:chord, thm:main / thm:four | rows C1-C12 / F1-F13: all tilts <= beta_k (beta_k <= 8.28 deg) with <= 3 / <= 4 tilts > delta_k | yes (beta_k <= 8.28 < 9) |
| MP6 / MP7 | master `4973931`; Team A audits SOUND; master pending | lem:chain, window lemma | all tilts <= 8.17 deg with < 6 tilts > 4.8 deg; all tilts <= 7.82 deg with < 7 tilts > 5.25 deg | yes |
| O1 (TEAM-A-R01-RP4O1) | Team A `dc6dba0`; Team B cross-audit SOUND (`1bd5e87`) | lem:chain, lem:chord, thm:main hypothesis list | twelve C rows, e.g. all tilts <= 7.46 deg with <= 4 tilts > 5 deg | yes |
| M5..M12 (TEAM-B-R01-M5) | Team B `fe55849`; analytic adversary SOUND-WITH-REPAIR (`5de1bb3`); computational adversary SOUND (all 780,999 cases re-refuted independently; 130 certificates replayed) | D1 lem:chain, D2 lem:chord, D3 thm:four framework | all tilts <= beta_k and <= N_k tilts > delta_k (N_1 = 12: all tilts <= 8.28 deg forces >= 13 tilts > 1/64 rad; N_k = 9 else) | yes |
| FC1, FF1 (accepted), DTLCOMMON (Team B candidate, Team A SOUND) | unconditional | — | all tilts <= 7.45 deg; <= 3 tilted with all <= 8.03 deg; near-common tilt <= 7.85 deg | yes |

Conclusion (conditional on CM9): every admissible packing with L <= V has at
least one square of width > 2289/2000 (tilt > 9 deg). All numerical small-tilt
domains above become redundant under CM9; they remain useful only as
independently audited fallbacks and as sources of reusable lemmas. Team B stops
new count-only work inside the CM9 cube (queue rev 2).

## 2. Exclusions that reach the surviving domain (some tilt > 9 deg)

| Result | Status | Dependencies | Excluded part of the surviving domain |
|---|---|---|---|
| FRAME (TEAM-B-R01-FRAME) | candidate; Team B internal SOUND; Team A SOUND | none | every square meeting the width-49/80 frame has tilt >= 37.8 deg (interior arbitrary) |
| HALFVOID | candidate; SOUND (internal + Team A) | none | contained in FRAME's domain |
| VOIDBUDGET / VOID2 | candidates; VOIDBUDGET SOUND (internal + Team A); VOID2 SOUND-WITH-REPAIR (internal) | VOID2 uses VOIDBUDGET | k all-tilted walls and m clean triangles / corners / contacts above the thresholds in their tables |
| Fifteen-core closure (TEAM-A-R02-FIFTEEN) | Team A candidate, three routes each adversary-audited SOUND; Team B cross-audit of Route I SOUND (`9bb200c`; X-mode needs only W1-W5 of STRUCT) | TKPG, TA1, SC1 (+ STRUCT for route JX) | every packing with >= 15 squares of tilt <= 1/64 rad (so, with M1, >= 3 tilts > 1/64 rad) |
| CM9X (TEAM-B-R02-CM9X) | candidate; internal adversary `cm9-evade-adv`: SOUND except F1 (a false scope sentence, withdrawn) | CM9 lemmas (chain, chord profile, four-line mass, pinned profile) — conditional | for m = 1 wide square only: excludes packings with a five-chain of narrow squares where the single wide square has tilt <= 14 deg or lies > 0.04815 from both walls perpendicular to that chain. Obstruction (unconditional): the extended CM9 line system R4D (line capacities in the four directions 0/45/90/135 deg only) is feasible with m = 1 even at L = 233/50 < U, so no argument using only those four directions excludes any m >= 1 (internal adversary F1: the witnesses violate capacities in other directions); E1 (m = 7) evades CM9 through the chain step |
| H16-R3 / Corollary M (TEAM-B-R02-H16-R3) | candidate (producer `370fcae`); internal adversary `h16-adv` SOUND, R3 re-certified with a different enclosure (`15ace68`); Team A cross-audit SOUND with a third enclosure (`ef27daf`); master review pending. Team A: M implies M1, M1+ and all T16 rows; incomparable with FIFTEEN, FC1, CM9, RD-EXT | none (unconditional; CM9, RP3/RP4 not used) | every packing with L <= V that has at most one square of width > 5479/5000 (i.e. at least 16 squares of tilt <= 5.7912 deg; the 17th square arbitrary). Via Theorem R3: sixteen squares of width <= 5479/5000 leave no free open disk of radius 1/2 (H16 for tilts <= 5.79 deg). E1 (7 squares of width > W) is outside. Method limit: the tight sets T_k become empty at w ~ 1.0958768 |
| M1+ (Team A fourteen-core family) | Team A candidate, in progress | Team A | at most 15 squares with tilt <= 1.28 deg (per Team A handoff; not audited by Team B) |

## 3. Conditional complement (what an arbitrary counterexample must look like)

Unconditionally (Corollary M of TEAM-B-R02-H16-R3, candidate, internal adversary
SOUND), any admissible packing with L <= V has at least two squares of tilt
> 5.7912 deg. If CM9 and the fifteen-core closure are both accepted, any admissible packing
with L <= V has: at least one square of tilt > 9 deg (width > 2289/2000); at most
14 squares of tilt <= 1/64 rad; some square of tilt < 37.8 deg meeting the
width-49/80 frame; and fewer than the VOID thresholds of all-tilted walls and
clean corner features. E1 (at U < V) satisfies all of these. What CM9's mechanism loses once one square is wide is answered by CM9X: the
four-line mass lemma fails only from wall cells (deficit up to ~0.1507 at 45 deg)
and the chain step fails once a pinned square has width >= ~1.2471; line
capacities in the four directions 0/45/90/135 deg cannot exclude m >= 1 (exact
R4D witnesses), but the witnesses violate capacities in other directions
(adversary F1). Open next steps: line capacities in ALL directions plus box
disjointness and the chain for m = 1; or actual pairwise non-overlap, e.g. the
open lemma H16 (16 narrow squares
leave no free open disk of radius 1/2 at L <= V) — now PROVED for tilts <= 5.7912 deg
(Theorem R3); open for tilts in (5.7912, 9.026] deg, where the grid-labelling
mechanism fails (T_k empty); with CM9, H16 in full would give m >= 2.

## 4. Not conditional, not coverage

Obstructions (they exclude nothing): LPSUPPORT, DTL no-go (<= 4.0822), DTLC
(R_perp feasible at 93/20), DTLOFF (R_off at 93417/20000; with anchoring
46731/10000), DTLWALL (container-aware rules defeat every R_off witness; R_wall
below U OPEN), M5's exact m = 10 positional obstruction. WP147 (s_17 >= 147/32)
would change the UNRESTRICTED bound, not this ledger; repaired, two internal
non-author audits positive, Team A analytic audit and independent replay positive,
handed to Team A at `65d74da` for the WP-1 check; master review pending.

## 5. Observations added during the run

- TEAM-B-R02-TRANSINT (candidate): transversal integrality for same-orientation
  families; excludes nothing of positive measure. On E1V the bound is tight up to
  the V-inflation (slack 0.000386 after an exact flex), so a natural next step (conjectural,
  not proved — internal adversary) is to study how TI capacities vary under
  motions of the seven tilted squares with L < U; at L = U the fault-line capacity
  is flat along the two-parameter flex of squares 13 and 4, so first-order
  variation alone does not settle a neighbourhood. The 'certified fraction of E1V's void' is not a
  robustness measure (pure measurement already gives 99.35%).

