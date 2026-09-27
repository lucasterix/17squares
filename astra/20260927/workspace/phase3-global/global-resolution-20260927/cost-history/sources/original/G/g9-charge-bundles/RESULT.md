# RESULT g9-charge-bundles (final; restarted attempt D, 27 Sep 2026)

**Directory:** `/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g9-charge-bundles`

**Attribution:** the charging method, and the Kleddamag sites and rules used as data, are Kleddamag v1.1.0 (MIT licence,
Copyright (c) 2026 Kleddamag and contributors; licence copy in `data/`). The exact engine is S8's path A and the
independent checker is S8's path B, both copied unmodified to `src/s8copy`.

## Gate report

bundles=43 (35 at T_U, 8 at T_U-0.002; designed for 6x6: 34, 8x8: 3, 16x16: 6; all integer, D4-closed, all pass the
path-B sample verifier); per-cell median/(M/17) at U for 6x6/8x8/16x16 = 0.963/1.096/1.103 (best single bundle,
orientation unknown; cell-wise library maximum 1.063/1.096/1.135; per class, the 6x6 max-min bundles have EVERY cell >=
1.046 (c0), 1.019 (c1), 1.0025 (c2), 1.036 (c3)); kill rate random 17-tuples = 65.1%/73.6%/83.9% orientation unknown,
70.4%/82.4%/92.0% with random signed classes, 100% for pure-class tuples at 6x6 and 8x8 (FLOAT, 100k samples);
E1 control = never killed (exact integer sums, 64 bundle/tiling pairs at T_U, largest ratio 0.954; E1's own node has per-node LP
optimum exactly 1.0 at T_U AND at T_U - 0.002).

Main new facts: class-count theorems at side <= U (A, B, C, D, E, F, G verified exactly by an independent checker;
H a one-code-path candidate), the best-iterate bug in the LP designs (fixing it turned "not provable" into
Theorem G), and the negative result that the charge method cannot see U - T << 0.1 near E1.

## 1. Theorems (class-vector exclusion at side T <= T_U)

T_U = 4675530093604551/10^15 >= U. The classes are closed ranges of the unsigned normal-form tilt:
c0 = [0,5], c1 = [5,20], c2 = [20,34], c3 = [34,45] degrees. Proofs: `tex/localized_charge.tex`
(`tex/build/localized_charge.pdf`). They use only S8's lemmas W4-W7 (core containment, envelope, budget, cell
minimum), restated in the tex file with all hypotheses: closed unit squares, pairwise disjoint interiors, boundary
contact allowed, one fixed D4 normal form. m_k = exact minimum of the core charge over all chain intervals meeting class k
and all centres in the container; m* = the same over all 2048 intervals.

| | statement (every packing in [0,T]^2, T <= T_U) | bundle | exact margin | status |
|---|---|---|---|---|
| A | at most 16 squares have tilt in c0 (sharp: the 4x4 grid) | U_n6_k17c0 | 17 m0 - M = 45,616,175,262 (4.6%) | VERIFIZIERT-EXAKT |
| B | a packing of 17 squares has at most 15 in c0 | U_n6_k16c0u1 | 1.37% | VERIFIZIERT-EXAKT (superseded by G) |
| G | a packing of 17 squares has at most 14 in c0 | U_n6_o15u2v2 | 15 m0 + 2 m* - M = 2,137,937,750 (0.21%) | VERIFIZIERT-EXAKT |
| F | at most 16 squares have tilt in c1 | U_n6_k17c1v2 | 17 m1 - M = 19,011,446,415 (1.9%) | VERIFIZIERT-EXAKT |
| D | at most 16 squares have tilt in c2 | U_n6_k17c2 | 17 m2 - M = 2,497,806,808 (0.25%) | VERIFIZIERT-EXAKT |
| C | at most 16 squares have tilt in c3 | U_n6_k17c3 | 17 m3 - M = 35,712,501,329 (3.6%) | VERIFIZIERT-EXAKT |
| E | a packing of 17 squares has at most 15 in c3 | U_n6_k16c3u1 | 16 m3 + m* - M = 10,344,267,496 (1.0%) | VERIFIZIERT-EXAKT |
| H | a packing of 17 squares has at most 14 in c3 | U_n6_o3c15u2 | relaxed per-cell bound - M = 147,482,380 (0.015%) | VERMUTUNG (exact path A only; VER samples 16/16) |

"VERIFIZIERT-EXAKT" here means: path A (exact integers) and, independently, path B (FLINT rationals, direct rule
evaluation) re-computed every entering minimum (all intervals of the class; for A and B all 216 x 9 class-0 entries),
the combination was re-derived by separate code, and tampered tables were rejected (exit 3). All are BEWIESEN modulo
S8's W4-W7.

Consequences: (i) by A, C, D, F the tilts of the 17 squares of a packing at side <= U never all lie in one class;
(ii) by G at least 3 squares have tilt > 5 degrees; (iii) by E at least 2 squares have tilt < 34 degrees. The class-vector map (`out/kvec_map_U.json`, path A, relaxed bound)
excludes 22 of the 1140 vectors (n0,n1,n2,n3); the nearest non-excluded ones are (0,0,3,14) at 0.99269 and (0,1,2,14).

Meaning for the programme: these statements exclude only configurations far from E1 (E1 has 10 squares in c0 and 7 in
c3; E1's class vector (10,0,0,7) has ratio 0.932 in the map, Burns's (11,0,0,6) 0.946). No E1-like class vector can be excluded by charges at T_U
(E1 exists), and section 4 shows that the charges also cannot see T slightly below U near E1.

## 2. The library (goal 1) and its numbers (goal 2)

Every bundle is a D4-closed set of sites with threshold rules and non-negative INTEGER weights, stored in Kleddamag's
certificate format in unit-parent coordinates (container [0,T]^2, unit squares). Every non-negative integer weight vector
gives a valid inequality (sum over squares of core charge <= M), so node tests may take the maximum over the library.
Designs: cutting-plane LP (HiGHS) over the worst (interval, cell) cases found by the exact engine (S8 path A, with
separation passes over all 2048 chain intervals), with Kleddamag's sites split-transported to side T plus g9 lattice
orbits (step 0.1, and 0.05 in the wall band); weights then rounded down to integers and re-evaluated exactly.

Per-bundle medians (x M/17, exact tables, median over the n x n cells; orientation unknown unless a class is named):

| T | tiling | best 'all' bundle: median / min | class medians of the best bundles (c0/c1/c2/c3) |
|---|---|---|---|
| T_U | 6x6 | U_n6_dir 0.963 / 0.676 (U_n6_all 0.962 / 0.569) | max-min bundles U_n6_k17c0/c1v2/c2/c3: 1.062/1.021/1.005/1.038; every cell >= 1.046/1.019/1.0025/1.036 |
| T_U | 8x8 | U_n8_all 1.096 / 0.584 | 1.114/1.107/1.103/1.104 (U_n8_all) |
| T_U | 16x16 | U_n16_all 1.103 / 0.335 | 1.124/1.131/1.166/1.224 (U_n16_all) |
| T2 = T_U - 1/500 | 6x6 | U2_n6_all 0.967 / 0.581 | max-min bundles U2_n6_k17c0/c1/c2/c3: 1.0625/1.022/1.010/1.044; every cell >= 1.0625/1.020/1.009/1.040 |
| T2 | 8x8 | U2_n8_all 1.084 / 0.609 | 1.112/1.103/1.095/1.091 |
| T2 | 16x16 | U2_n16_all 1.119 / 0.379 | 1.145/1.140/1.174/1.227 |

Cell-wise library maximum (best bundle per cell, `out/library_medians.json`), median x M/17 at T_U: 6x6 1.0625 (min 1.008),
8x8 1.096 (min 1.008), 16x16 1.135 (min 0.676; fewer bundles have 16x16 tables). Frozen Kleddamag 4.64 weights (S8/g8):
corners 0, edges 0.34-0.51, interior 0.94; re-optimised: corners 0.57-1.01, edges 0.84-0.96, centre 1.36-1.48.

Kill rates of the library (max over bundles; FLOAT; 100,000 uniform random 17-subsets of the cells; `out/final2_*.json`):

| T, tiling | orientation unknown | random signed classes | pure-class tuples (c0/c1/c2/c3) | E1's class labels | g8 survivors (unknown / E1 labels) |
|---|---|---|---|---|---|
| T_U 6x6 | 65.1% | 70.4% | 100/100/100/100% | 81.8% | 36.5% / 62.7% |
| T_U 8x8 | 73.6% | 82.4% | 100/100/100/100% | 83.9% | - |
| T_U 16x16 | 83.9% | 92.0% | 90.6/89.3/90.7/94.7% | 91.7% | - |
| T2 6x6 | 60.5% | 69.4% | 100/100/100/100% | 75.9% | 30.2% / 52.3% |
| T2 8x8 | 66.9% | 81.0% | 100/100/100/100% | 82.9% | - |
| T2 16x16 | 84.4% | 92.6% | 91.0/87.5/90.8/93.9% | 93.0% | - |

For D4-symmetric orientation-unknown 6x6 tables the kill test depends only on the type-count vector (corner, e1, e2,
diagonal, ring, centre); patterns with E1's vector (4,4,3,2,3,1) can never be killed at T_U by such a table.
Kill rate of E1-labelled g8 survivors by overlap with a D4 image of E1's 6x6 pattern (final 6x6 T_U library):
overlap 8: 98% | 9: 88% | 10: 68% | 11: 54% | 12: 43% | 13: 37% | 14: 31%. The filter removes patterns far from E1 and
keeps E1-like ones.

## 3. Controls with real packings (goal 2)

- E1 control (exact integer sums, every bundle, `src/verify.py` and `src/analyze2.py`): E1's own tuple is never killed at
  T_U (64 bundle/tiling pairs). Largest ratios: 0.954 (U_n6_node3, 6x6), 0.953 (U_n6_dir on 16x16 cells), 0.934
  (U_n6_all, 6x6), 0.917 (U_n8_all), 0.872 (U_n16_all).
  With fine nodes (actual poses +-1e-6, exact angle windows): 0.958.
- 4x4 grid of 16 axis squares: never killed (83 bundle/tiling pairs at T_U and T2); ratio 1.0 (up to integer
  rounding) for U_n6_k16c0u1, U_n6_node3, U_n6_node4, and >= 0.9997 for U_n6_k17c0 and U_n6_c0: the 4x4 grid is the
  extremal configuration for near-axis squares, as it must be.
- 194 KKT basins and 653 catalogue entries (L < 4.72), mapped affinely to [0,T_U]^2: nothing with L < 4.69 is killed (largest
  ratios 0.962 for [U, 4.69)); kills occur only for L >= 4.69 (e.g. the cross family 16 axis + 1 at 45 deg,
  L = 4.7071, by U_n6_k16c0u1); these mapped configurations are not packings at T_U, so this is consistent.

## 4. How far the charge method reaches: ceiling, growth, E1 below U

- **Per-node ceiling** (`src/tuple_lp2.py`, `out/ceiling.json`; LP with exact separation, exact LB over ALL intervals of
  each square's class): 6 E1-labelled g8 survivors that the fixed 6x6 T_U library does not kill were ALL killed by
  node-optimised bundles, LB = 1.0743, 1.0686, 1.0234, 1.0543, 1.0172, 1.0473 (x M; overlaps 9-13 with E1's pattern);
  E1's own node: UB = LB = 1.0 exactly (not killed). Each kill is an exact integer LB over all intervals (path A, one
  code path; the node bundles pass the path-B sample verifier), so VERMUTUNG by the strict rule. The fixed library is
  far below the per-node ceiling.
- **Growth loop** (`src/grow_loop.py`, `out/growth_curve.json`): adding 5 early-stopped per-node bundles raised the
  E1-labelled survivor kill rate only from 59.65% to 61.24% (new kills per bundle 10/549/35/7/35 of 40,000); converged
  ceiling bundles did better (about 1% each). Diminishing returns (FLOAT).
- **E1 below U** (new in attempt D; `out/e1_T2.json`, `out/e1_T2_fine.json`): the per-node LP for E1's node at
  T2 = T_U - 0.002 has optimum EXACTLY 1.0 (UB = 1.0 on the LP rows, LB = 1.0 exact) for cells 6x6 and 16x16 (class and
  exact-interval orientations) and for 32x32 and 64x64 cells (exact intervals). So no bundle of this design can exclude
  E1-like configurations at U - 0.002, even with cells 0.057 wide (UB is an LP value on the generated rows: FLOAT; the
  LB = 1.0 is exact). Reason: the node value is the sum over squares of the minimum of F(core) over the square's box. The
  budget lemma's proof shows that ANY configuration whose cores capture every site at most once has charge sum <= M, even
  if the squares overlap (BEWIESEN, it is S8's W7 argument). A node that contains such a configuration can therefore never
  be killed. The affinely shrunk E1 lies in the node; its cores (side about 0.9998) overlap only in slivers of width about
  (U-T)/(U-1) = 5e-4, and the LP optimum 1.0 indicates that no site lies in them (VERMUTUNG: not checked exactly). A charge
  test can only kill nodes all of whose configurations double-capture sites, i.e. whose overlaps are comparable to the
  site spacing (0.05-0.1). Hence near E1 the charge method cannot resolve U - T much below about 0.1 with this site design,
  and the localisation near E1 must come from the local theory (LOCAL-E1, pocket, SEMI-E1), not from charges.

## 5. Negative results and corrections (honest list)

1. **occ_mip v1 gap bug (attempt C, 01:56):** HiGHS `mip_abs_gap = 0.5` with an objective of order 1 returned non-optimal
   patterns. The (14,0,0,0,3) "candidate" was REFUTED by the exact DFS `src/occ_exact.py` (admissible pattern with sum
   0.98990 M). Fixed (gap 0); Theorem B does not use the MIP.
2. **LP best-iterate bug (attempt D, 04:06):** `lpopt.py`/`lpopt2.py`/`lpopt3.py` exported the iterate with the best LB, but
   LB is measured on the CURRENT active interval set, which grows after each full separation pass; early iterates look too
   good. U_n6_k17c1 (exported iterate 34) had an exact table minimum of 0.9867 M/17 (pure class 1 not excluded), while the
   final iterate reaches 1.019 (excluded). Fixed in `src/lpopt4.py`. VALIDITY IS UNAFFECTED (all weights are valid and all
   reported numbers come from exact tables of the delivered bundles), but most earlier bundles were exported from an
   iterate before the last separation pass (e.g. U_n16_all iterate 11 of 26) and may be a few percent below what the same
   LP reaches.
3. **Frontier of the 6x6 design for near-axis squares.** (15,2U) IS provable (Theorem G) once the best-iterate bug is
   fixed; attempt C's verdict "not provable" (bundle U_n6_o15u2: exact optimum 0.9763, DFS pattern 0.99267) came from an
   exported pre-separation iterate. (14,3U) is NOT provable in this design: its LP value with the exact occupancy oracle
   is 0.99367 < 1 already on a few rows (an upper bound for the design; more rows only lower it), and U_n6_o15u2v2 gives
   0.98809 for it. So the charge + 6x6-occupancy method stops at "at most 14 near-axis squares". Narrowing c0 to tilt
   <= 1/64 rad (the repo's open k = 3, 4, 5 classes) cannot help much: near-axis cells are already at the 4x4-grid cap
   17/16 x M/17.
4. **The relaxed class-vector test is limited by the local minima of the charge function**: the 17 smallest 6x6 and 8x8
   class values coincide (each local minimum lies inside one cell), so finer tilings do not help it; only occupancy
   (centres >= 1 apart) or per-node LPs do.
5. **Controls 'UNEXPECTED' for U2_n6_m03** (attempt C): control 5 (tables doubled must be rejected by the E1 control) only
   applies at T >= T_U; at T2 E1 does not fit. `src/controls.py` is now T-aware; re-run: all as expected.
6. **Box nodes at walls** crash in the S8 engine query builder (`cert_a` 'query range'); cell nodes work. Not fixed.
7. The E1-label-free (orientation unknown) 6x6 test can never kill patterns with E1's type-count vector at T_U (by D4
   symmetry); class labels are needed.

## 6. Verification and negative controls

- **Every delivered bundle** passed `src/verify.py` (exit 0): static checks by S8 path B (D4 closure of sites and rule orbits,
  declared budget = recomputed M, chain contiguity, strict cores, coverage), path A vs path B on samples (binding argmin
  entries plus random entries; FLINT rationals, direct rule evaluation), independent re-assembly of the class, unsigned and
  orientation-unknown tables, and the exact E1 control for T >= T_U. Per-bundle status: `out/library_table.md`.
- **Negative controls** (`src/controls.py`, each tamper must exit 3, untampered 0): U_n6_all, U_n16_c3, U2_n6_m03: all as
  expected (class entry +1; binding per-interval entry -1; weight +1 with and without updated SHA-256; one D4 image dropped
  with recomputed budget; doubled tables caught by the E1 control at T_U, and passing at T2 where E1 does not fit).
- **Theorem checks by path B**: Theorem A: all 1944 class-0 entries recomputed (`src/verify_full.py`, 712 CPU-s), tampered
  table rejected. Theorem B: class-0 part 1944 entries (254 CPU-s) and the global minimum over all 2048 intervals
  (`src/verify_globalmin.py`, 408 CPU-s), tamper rejected. Theorem C: 537 class-3 intervals (1130 CPU-s), tamper
  rejected. Theorem D: 641 class-2 intervals (872 CPU-s), tamper rejected (interval 1304). Theorem F: 657 class-1 intervals
  (456 CPU-s), tamper rejected (interval 738). Theorem G: 216 class-0 and all 2048 intervals (70 + 601 CPU-s), combination
  re-derived by `src/kvec_gmin_combine.py`, both tampers rejected, a report of another bundle refused. Theorem E: 537 class-3 intervals and all 2048 intervals (856 + 2983
  CPU-s), combination re-derived, both tampers rejected, a report of another bundle refused.
- **Exact vs float**: all table entries, sums, margins and kills are exact integers (S8 engine path A). Kill RATES on
  random tuples and survivor samples are sampling statistics (FLOAT). LP design values (UB) are FLOAT and play no role in
  validity.

## 7. Files and API (goal 3)

| path | content |
|---|---|
| `bundles/<label>.json` | the bundles (Kleddamag certificate format, integer weights, D4-closed, `budget_units = M`, `L = T`) |
| `tables/<label>.json` | exact integer tables per tiling: `per_interval[I][q]` (lower-left quadrant cells), `cls`, `uns`, `all` |
| `api/g8_weights_<label>.json` | 6x6 tables in g8's format (`w` orientation unknown, `cls[4][36]` signed classes) |
| `API.md` | API note for g8 and S2.3/g6: formats, node tests (cells/classes and boxes/windows), which bundle for which node, verification |
| `src/g9api.py` | node test with boxes and orientation windows over a library (self-test exit 0 at n = 6, 8, 16) |
| `src/kvec_check.py`, `src/kvec_gmin_combine.py`, `src/kvec_map.py` | class-vector exclusion (exact), combination of path-B minima, exclusion map |
| `src/verify.py`, `src/verify_full.py`, `src/verify_globalmin.py`, `src/controls.py`, `src/make_gmin_tamper.py` | path-B checkers and negative controls |
| `src/lpopt4.py`, `src/occ_lp2.py`, `src/tuple_lp2.py` | designs (fixed best-iterate selection), per-node LP |
| `tex/localized_charge.tex` / `.pdf` | localised charge test, box/window corollary, class-vector corollary, Theorems A-G, candidate H |
| `out/library_table.md`, `out/final2_summary.json`, `out/library_medians.json`, `out/kvec_map_U.json` | library statistics |
| `MANIFEST.json` | SHA-256 of every file in bundles/, tables/, api/, src/, out/, tex/, data/ and of RESULT.md, STATE.md, API.md |

Usage for a node (exact, validity-safe):

```python
import sys; sys.path.insert(0, '<dir>/src')
from g9api import Library
lib = Library(['<dir>/tables/U_n16_all.json', '<dir>/tables/U_n8_all.json'], n=16)   # same T for all files
killed, label, s, M = lib.test([((x0, x1, y0, y1), (phi0, phi1)), ...])             # 17 (box, window) pairs
```

## 8. CPU and what is unfinished

- CPU: about 6.0 CPU-h in total over attempts A-D (5.65 CPU-h = sum of the `user` times of all logged runs without
  double counting, `out/cpu_by_log.txt`, plus about 0.4 CPU-h of untimed analysis); cap 12 CPU-h. Attempt D used
  about 2.4 CPU-h. Heavy runs under `nice -n 5`, one at a time, threads = 1.
- Unfinished / open:
  1. (done) Theorem E was verified at the end of the run (06:39); nothing of A-G is pending.
  2. Theorem H (at most 14 squares in c3 among 17) is exact in path A with a thin margin (0.015%) but not independently
     re-checked: it needs path B for all 537 x 9 class-3 entries of U_n6_o3c15u2 (the global-min form is not enough:
     15 m3 + 2 m* - M = -615,927,620) plus the global minimum over all intervals (about 1 CPU-h).
  3. Most bundles designed before the fix were exported from an early LP iterate; re-running `lpopt4.py` on the 'all'
     bundles (U_n6_all, U_n8_all, U_n16_all, U2_*) would likely raise the medians by a few percent. Not done.
  4. Box nodes at walls crash in S8's query builder (cell nodes work).
  5. (14,3U) for c0 is not reachable with 6x6 occupancy + this site design (design LP bound 0.99367 < 1); for c3 the best
     bundle gives 0.98875 for (0,0,0,14,3U) (no design bound computed).
  6. The node test cannot see the shrink near E1 (section 4); a node-adapted site design with sites on E1's contact
     segments is the only charge-type idea left there, and it amounts to local theory.

## 9. Structured summary (same content as the returned object)

- **label:** g9-charge-bundles; **dir:** `/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g9-charge-bundles`
- **milestones:** (1) library per T (T_U, T_U-0.002), tiling (6x6/8x8/16x16) and orientation class -- reached (per-class
  bundles at T2 only for 6x6/8x8 tables; 16x16 per class only via the 'all' bundles and the class-only 16x16 bundles at T_U);
  (2) per-cell distributions, kill rates, E1 control, near-optimal packings -- reached; (3) files, integer D4-closed
  bundles, path-B verification of all 43, MANIFEST, API note -- reached; (bonus) class-count theorems A-G verified exactly.
- **claims:** A, B, C, D, E, F, G: VERIFIZIERT-EXAKT (BEWIESEN modulo S8 W4-W7); H: VERMUTUNG (one exact code path);
  localised test + class-vector corollary: BEWIESEN modulo S8 W4-W7; library medians and kill rates: FLOAT; E1 never killed:
  VERIFIZIERT-EXAKT; per-node ceiling kills: VERMUTUNG (exact path A, sample path B); E1 node at T2 not killable in this
  design: VERMUTUNG (LP optimum 1.0 FLOAT, LB exact, structural argument BEWIESEN); attempt C's "(15,2U) not provable":
  WIDERLEGT.
- **next steps:** use A-G as free constraints in far-field strands (at side <= U: at least 3 tilts > 5 deg, at least 2 tilts
  < 34 deg, no pure class); full path-B check of H (about 1 CPU-h); re-optimise the 'all' bundles with `lpopt4.py` only if
  a node-test consumer still needs them; do not use charges near E1 (use LOCAL-E1/pocket/SEMI-E1).
