# STATE g3-structure-census

Start: 2026-09-26 18:39:49 CEST. Wall budget 480 min -> deliver by 02:39; no new computations after 00:39.
CPU cap 10 CPU-h. One heavy process at a time.

## Done
- 18:40-18:50 read GLOBALPROGRAMM, G1 report, PLAN 0a, S6 result; copied S6 engines (core_s6, engine_s6, polish_s6, check_s6) into code/.
- code/census_lib.py: loader (catalogue 415, basins_all 148, S6 witnesses 762, C path records 113592; all bbox-normalised, float-SAT re-checked, L<=U+0.05), features, loose-square test.
- data/census_table.npz (114917 configs).
- runs/census_v1.txt, census_v2.txt, census_v3.txt: predicate fractions + data margins (min L over data violators).
- code/core_g3.py + engine_g3.py (class terms: tilt>=, tilt<=, disjunctive wall/corner exclusion, corner-empty disk, centre disk; FD gradient test passed maxerr 3e-7), run_g3.py (driver), check_g3.py (independent 50-digit clipping checker incl. class re-evaluation), bestof.py (inflation f=1+2e-8 + negative controls). Smoke test: checker passes inflated witnesses, rejects 4/4 tampered.
- camp1 (killed after 6 min): band(10,30,k=2) -> 4.677649 (Burns + its two free rattlers at 29.9 and 10.0 deg).
- Probes (FLOAT, local): at L=V E1 can vacate a corner by 0.1116 (cheb) and tilt its rattler to 7.48 deg; Burns (L+1e-6) has two squares that rotate almost freely (45.0 and 42.4 deg reached).

## Key numbers (FLOAT; data margin = min L over data violators - U, an UPPER bound on the class-min margin)
- CORNER-AXIS(tau,delta): delta<=0.1 -> 0 (E1 sliders, violator at U+1.7e-5 < V); delta 0.15-0.2 -> 2.1e-3; delta>=0.4,tau>=8 -> 0.0117 (data), search corner(10,0.5) -> 0.0109.
- WALL-AXIS-MIN(k=2,tau>=8,delta>=0.1) data 0.0126; (2,5,0.1) 0.0110; k=3 -> 2.1e-3.
- FRAME(8,10deg,>=0.2) data 0.0126; FRAME(7,10deg,>=0.15) no violator <= U+0.05; FRAME(9) 2.1e-3; FRAME(10) fails at U.
- TILT-DICHOTOMY m=0: fails at E1 for t1<=7 (rattler), else 2.1e-3; m=1: search -> 2.1e-3 for any band (Burns has 2 free rattlers); m=2: data 0.0316 for t1 in [6,15], t2 in [25,30].
- AXIS-COUNT / TILTED-MAX / STEEP-WINDOW / NO-45: <= 2.1e-3 (Burns rattlers) or ~0 (E1 rattler).
- CENTRAL-TILTED (square nearest the container centre has tilt>20): data 0.0316 (only cross family violates).
- STEEP-<=2-CLUSTERS (ctol 0.05): data 0.0316; STEEP-CONNECTED 2.1e-3.
- WALL-MAX4 (<=4 squares within 0.1 of a wall): no violator (known lemma).

## Search results so far (FLOAT class minima; runs/camp*.jsonl; code/search_table.py)
- corner:10:0.5 -> 4.6863882 (+0.01086), 119 chains, 14 within 1e-4 from many seed families (8-steep family, 10-deg corner square).
- wall:2:5:0.1 -> 4.6830308 (+0.00750), 41 chains, 3 seeds within 1e-6 (7 squares at 42.5 deg + free rattler).
- band:6:30:3 -> 4.6834223 (+0.00789), 54 chains (TD(6,30;m=2)).
- band:10:30:2 -> 4.6776493 (+0.00212) (Burns, two free rattlers).
- cpoint:20:0 -> 4.7071068 = 4+1/sqrt2 (+0.03158): all 41 chains (seeded+blind) end at the cross family. CENTRE-STEEP(20) FLOAT margin 0.0316.
- frame:10:45.01:0.2 (FRAME-ANY(10,0.2)) -> 4.6937182 (+0.01819), 47 chains, 3 seeds within 2e-6 (block of 8 squares at 38.3-39.1 deg).
- cpoint:20:0 final: 107 chains, 107 within 1e-4 of 4+1/sqrt2, 71 seed families.
- camp4: central:20:1.6 (CENTRAL-FAR) -> 4+1/sqrt2, 30/30 chains; afar:1:0.3 (AXIS-ON-FRAME(1,0.3)) -> 4.677650 (+0.0021, Burns free square parked >=0.3 from all walls); afar:10:0.5 -> 4+1/sqrt2 (14 chains).
- cpoint:20:-0.1 (centre depth < 0.1 in every steep square) -> 4.687012 (+0.0115), 3 seeds.
- Continuation (cont_centre.py): E1 centre depth in block square = 0.1159, Burns 0.1149. Class min vs depth threshold r: E1 branch r=-0.11: +1.17e-3, -0.10: +0.0115, -0.09: +0.0256, >= -0.08: cross (+0.0316). Burns: -0.10: +0.0118, >=-0.08: cross. So CENTRE-STEEP (r=0) is not undercut by E1/Burns deformations.
- New data candidates (census_v7): CENTRAL-FAR(<=20deg, rho<=1.6) and AXIS-ON-FRAME(1deg,0.3)/(any,0.5): data margin 0.0316; STEEP-CORE(>=4 steep centres within 1.0): 0.0316.

## Exact certificates (certs/, both checkers exit 0; 16/16 tampered copies rejected by both)
- cert_corner_vacated_0105_belowV.json: L=4.67559794 <= V, corner SW has no square within Chebyshev distance 0.105 -> CORNER-AXIS(any tau, delta<=0.105) FALSE at V (VERIFIZIERT-EXAKT).
- cert_rattler_tilt_74_belowV.json: L <= V, one square with tilt in [7.4,30] (E1 rattler) -> TD(t1<=7.4;m=0) and AXIS-COUNT(10,tau<7.4) FALSE at V.
- cert_band_10_30_k2_burns.json: L=4.67765398, two tilts in [10,30] (Burns + 2 free rattlers) -> TD(10,30;m=1) margin <= 2.124e-3.
- cert_cpoint_20_ub.json: L=4.70711186, centre point in a hole surrounded by 4 steep squares -> CENTRE-STEEP(20) margin <= 0.03158 (class neg control: E1 variant rejected).
- cert_corner_10_05_ub.json: L=4.68639288, corner SW: every square has tilt>10 or Chebyshev distance >0.5 -> CORNER-AXIS(10,0.5) margin <= 0.01086.

## Certificates status
- code/verify_all.sh: 10/10 certificates accepted by both checkers; 41/41 tampered copies rejected by both (20:50). New: cert_central_20_1_6_ub (4.70711216), cert_afar_1_0_3_ub (4.67765462).

## CPU
- build_table 0.08 h; census analyses ~0.01 h; camp1 0.1 h; probes 0.01 h. Total ~0.2 h.
- camp2 (19:06-19:29, 0.22 CPU-h; killed after the corner spec converged: 118 chains, best 4.6863882 reached from >=3 seed families). Machine load ~25-30 on 10 cores: my process gets ~55% of a core.
- camp3 19:29-20:23 (~0.45 CPU-h; killed after frame:10 converged; CPU share fell to ~35%).
- camp4 20:23-20:46 (~0.13 CPU-h, CPU share ~33%).
- camp5 20:46-20:49 (killed after cpoint:20:-0.1); continuations 20:49-20:51 (~0.01 CPU-h).
- camp6 running since 20:51: afar:10:0.5, cpoint:35:0, band:10:30:3, wall:1:5:0.05, csteep:20:0.05, frame:8:10:0.2, corner:5:0.5 (150 CPU-s each).
- Next: cont_class.py continuations from E1/Burns (corner, wall, frame-any, afar), rattler census, sampler, final report.
- Total CPU so far ~1.2 h.

## Next
- evaluate camp2; exact certificates (refutation at V: CORNER-AXIS delta=0.1, TD m=0 t1=7; upper bounds for best witnesses); ranked table; tex note; RESULT.md.
