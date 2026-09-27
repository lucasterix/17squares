# STATE n3-ringcore
Start: 2026-09-27 10:24:50 CEST. Wall-clock 480 min -> deliver by 18:24; stop launching new computations at 16:24 (75%).
CPU cap 15 CPU-h. CPU used so far: ~0.55 CPU-h (a1 51 s, scan1 ~590 s, b1 97 s, c1 ~240 s (killed), duals ~60 s, scan2 66 s, f1 723 s, pathA 73 s, misc ~30 s) + path B ~0.6 CPU-h + post ~0.05 => ~1.2 CPU-h total at 11:52; scan3 ~8 min, scan4 ~4 min => ~1.45 CPU-h at 12:03; + scan5 270 s, c2 337 s, duals ~100 s, f2 886 s, cf20 pipeline ~2800 s => ~2.6 CPU-h at 13:13; + f3 408 s + aof7 cert ~1200 s => ~3.1 CPU-h at 13:40; + cg3 ~650 s + scan6 70 s => ~3.3 CPU-h at 13:53; + f4 1067 s + pathA 71 s => ~3.6 CPU-h at 14:13 + cf45 path B/controls ~0.6 CPU-h => ~4.2 CPU-h total.

## Done
- read GLOBALPROGRAMM, g3 RESULT (ring-core candidates), g2 RESULT (class charging, dual obstruction), g9 API/RESULT, S8 RESULT.
- copied g2 src (+s8copy) and Kleddamag data to src/, data/ (design.py: rows now carry gmax).
- src/regions.py: exact region polygons per interval: aof:alpha:gap (box), cf:alpha:rho (circumscribed quarter
  polygon, exact containment check), cs:alpha (square c0 + gmax-square, rotated eps, exact containment check).
- src/rc_cg.py: formulation A LP (ns*Gamma_R + (17-ns)*Gamma_all) with exact cutting planes + optional CG.
- src/rc_occ.py: formulation B (6x6 occupancy, per-type cell values, pattern bound u_r + S16).
- FLOAT results at T=V (Kleddamag orbits, sampled 16/24 intervals; UB = LP value on generated rows):
  univ 0.97501; AOF(10,1/2) n=1 0.97513 (gR=gA!), n=2 0.97447, n=4 0.98144, n=6 1.00117, n=9 1.04054;
  CF(10,rho) n=1: 1.6 0.97365, 1 0.97480, 1/2 0.97947, 1/5 1.0 (degenerate), 3/20 1.0026 (LB .9935), 1/10 1.0362 (LB 1.0266);
  CS(35) case (i) 0.97543; AOF(10,g) g=1 0.97477, g=3/2 0.98033.
  Formulation B (occupancy 6x6) AOF(10,1/2) n=1: 0.97306, all v_k equal -> no leverage.
  CG (points+vertex points, 2 rounds, +140 orbits) AOF n=1: ~+0.001, gR=gA persists (c1, killed).
- EXACT dual obstructions (certs/dual/, builder src/rc_dual.py, independent checker src/rc_check_dual.py exit 0):
  AOF(10,1/2) n=1 lam=0.97472 (also 6x6-occupancy obstruction), n=2 0.97401, n=4 0.98073;
  CF(10,1.6) n=1 0.97337 (+occ6); CS(35) case (i) n=1 0.97492 (+occ6). CS case (ii) naive filter: lam 1.0175 (not an obstruction; no claim).
- certificate pipeline written: src/rc_make_cert.py, src/verify_rc_a.py (path A), src/pathb_rc.py (path B).

- f1 (723 s): full-chain LP cf:10:1/10 converged LB=UB=1.0337788 (FLOAT LP; LB exact for rounded weights).
- certs/cf10/cf10_rho1_10_V.json exported (sha a94a78ce...); PATH A PASS (73 s): M=999999999388,
  Gamma_R=164577673540 (int 433), Gamma_all=54307676433 (int 1567), surplus 33500497080 (3.35% M), 434 class intervals.
- compressed cross at V (16 axis + 45 deg at c0) is VISIBLE to Kleddamag sites: 16 double-captured sites at the
  inner corners (sites at distance 0.4907 < 1/2 from c0 are inside any square centred at c0) -> not a witness.
- tex/ringcore_charge.tex (+fig_dual_aof/cf.tex) compiles (tectonic exit 0); PATHB placeholder.

- PATH B PASS (pathb_cf10.sh, 11:14-11:48, ~34 min): identical Gamma_R, Gamma_all, surplus; compare_ab: 2048/2048 equal
  (incl. 434 region minima), exit 0. Controls (src/rc_controls.py, certs/cf10/controls/): 8/8 tampers rejected by both
  paths (exit 3 each), exit 0. Retarget T=5 (5x5-grid violator exists): lhs 2597480632 <= M on both paths, agree, exit 0.
  Path A rerun with final verifier: PASS. => THEOREM CF(10deg,1/10;V) VERIFIZIERT-EXAKT.
- src/rc_controls.py, src/rc_retarget.py, src/compare_ab.py; Proposition universal cap 69/68 (tex, BEWIESEN).

- scan3 (FLOAT, sampled, UB): CF(alpha,1/10) at V: alpha=20 1.0166 (LB .9998), 35 1.0031, 45 1.0010.
  T-threshold: T=4.645 univ 1.00043 vs AOF n=1 1.00080 (gR 1.024 > gA 0.999); T=4.65 univ 0.99648 vs AOF 0.99629
  => leverage in T ~0 (<= 0.001).
- scan4 position profile (near-axis violator in disc r=1/20 around diagonal point at distance d from c0; UB):
  d=0 1.0645, 0.1 1.0040, 0.2 1.0 (degenerate), 0.3 1.0 (deg.), 0.5 0.9874, 0.8 0.9829, 1.2 0.9732, 1.6 0.9942.
- exact dual for the CG-extended design (616 orbits, +70 CG points, c1 outer 1): AOF n=1 lam=0.97352 (+occ6), checker exit 0.

- scan5 (UB, sampled): AOF n=5 0.98893, n=6 0.99995, n=7 1.01250 (LB 1.0038).
- c2: CG 5 rounds +280 points, AOF n=1: UB before pricing .97472,.97312,.97546,.97944,.98075; gR=gA throughout (337 s).
  exact dual of final design (826 orbits): lam=0.980717 (+occ6), checker OK.
- dual checker controls (src/rc_dual_controls.py): AOF and CF duals, 6 tampers each rejected for the intended reason, exit 0.
- obstruction by tile type x tilt (src/dual_table.py): with CG the dual is an E1-like frame (axis corners/edges,
  steep interior) + ~1 unit near-axis cores in diagonal/ring tiles (where the cross has its inner axis squares).
- f2 (886 s): CF(20,1/10) full chain LB=UB=1.014618. Certificate certs/cf20/cf20_rho1_10_V.json (sha eea9622b...):
  path A PASS (86 s): M=999999999340, Gamma_R=155532043508 (843), Gamma_all=53692842399 (1295), surplus 14617522552
  (1.46%), 877 class intervals; path B PASS (~40 min), compare 2048/2048 + 877 region minima equal; controls 8/8;
  retarget T=5 lhs 3961966868 rejected by both. => THEOREM CF(20deg,1/10;V) VERIFIZIERT-EXAKT.

- f3 (408 s): AOF(10,1/2) n=7 full chain LB=UB=1.0117348. (cert_aof7.sh's LB test used system python3 without numpy
  -> certification skipped; rerun as cert_aof7b.sh.) Certificate certs/aof7/aof10_half_n7_V.json (sha 6bd9e556...):
  path A PASS: M=999999999588, Gamma_R=67638798007 (128), Gamma_all=53826324470 (1952), 7GR+10GA-M=11734831161 (1.17%);
  path B PASS (~15 min), compare 2048+434 equal, controls 8/8, retarget T=5 lhs 0 rejected.
  => THEOREM AOF-count(10deg,1/2;7;V) VERIFIZIERT-EXAKT.
- RESULT.md and tex updated (theorems CF20, CF10, AOF7; obstruction table; CG; profile).

- cg3 (CG 5 rounds, +280 pts): CF(10,1.6) LP <= 0.98046, exact dual lam=0.980350 (+occ6); CS(35)(i) LP <= 0.98293,
  exact dual lam=0.988939 (+occ6); checker exit 0 both. (430 s + 163 s + duals ~60 s)
- scan6 (sampled): CF(45,1/20) LB=UB=1.00538; CF(45,1/40) UB 1.00567.

- f4 (1067 s): CF(45,1/20) full chain LB=UB=1.0021226. Certificate certs/cf45/cf45_rho1_20_V.json (sha a7de71b6...),
  u_alpha=1/2 (all 2048 intervals), path A PASS: M=999999999592, Gamma_R=137345300316 (578), Gamma_all=54048579495 (1952),
  surplus 2122572644 (0.21%). (first pipeline launch had a wrong weights path from sed; killed, fixed, relaunched 14:11)
- universal cap extended to CS case (i) (grid with rows [0,1],[T/2-1,T/2],[T/2,T/2+1],[T-1,T]).

- CF(45,1/20) path B PASS (~27 min), compare 2048 + 2048 region minima equal, controls 8/8, retarget T=5 lhs 0 rejected
  => THEOREM CF(45deg,1/20;V) VERIFIZIERT-EXAKT (no square centred within 1/20 of c0).
- tex final (tectonic exit 0, no overfull boxes); RESULT.md final.

## FINAL (14:50)
- All computations finished; no own jobs running. CPU total ~4.2 CPU-h (estimate from wall times of single-thread jobs).
- Deliverables: RESULT.md, tex/ringcore_charge.pdf, certs/ (4 theorem certificates, 9 exact dual obstructions + 1 rejected case-(ii) attempt), MANIFEST.json.

## Next
- if f1 LB > 1: export cert, path A, path B (parts), controls (tamper + retarget T=5).
- T-threshold of the conditioned LP for AOF n=1 (leverage in T); tex; RESULT.md; MANIFEST.
