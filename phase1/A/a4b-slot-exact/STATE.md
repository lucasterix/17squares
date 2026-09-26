# a4b-slot-exact STATE  (FINAL, 2026-09-26 00:58 CEST; started 2026-09-25 23:40, budget 150 min; used ~80 min)

## Result
SLOT-CONFINEMENT (local_e1.tex Lemma 7.1) re-proved by separate code, VERIFIZIERT-EXAKT at rho = 0.005 and 0.008
(and 0.01 with a level-5 search), container side L <= U + 1e-4, anchored chart g = id:
the 4 non-core squares can be labelled 2,4,9,13 so that SAT-branch validity holds for (2,6),(3,13),(12,13),(4,8),(4,16),
the STRUT hypothesis tan(|phi_S|/2) <= 1/2-|beta_S| holds per final bin (S=4,13; plus case-B prerequisites |f|<=1/2, h>=1/2),
and the SHELF-midpoint hypothesis |x(M6)-x2| <= (cos phi2-|sin phi2|)/2 holds per bin.
Two separate interval checkers, both exit 0 on all three radii:
 - check_exact.py: arb, support form of SAT (Lemma 1 in slot_exact.tex) + first-order enclosures (Lemma 2), exact integers.
 - check2_vertex.py: independent (own E1 loader), vertex form of SAT, natural interval extension + 6-D bisection,
   own tree/cluster/bin/Morton-coverage code; re-verifies EVERY stage-1 exclusion and EVERY stage-4 witness pair.
Layer-1 float search (search_bb.py, search_slot.py) only proposes decisions.

## Key numbers (rho = 0.005 / 0.008 / 0.01@L5)
 stage1 exclusions verified: 181676 / 186359 / 686630 ; kept cells 417618 / 518733 / 3786163
 4-region diameter bound: 0.95610 / 0.98886 / 0.98891 (<1) ; pocket cover 1933/2048/2039, triangles 1095/1177/1182, 3 comps
 arc consistency: 9 steps; removed bins 215257 / 254766 / 272379 ; witness pairs verified 3163469 / 5064458 / 5839251
 final bins (2/9/13/4): 260/1721/1377/1467 ; 511/2225/2385/2423 ; 682/2493/2808/2908
 STRUT-4 min slack 0.0347 / 0.0107 / 0.0048 (check2 own formula: 0.0368 / 0.0137 / 0.0084); STRUT-13 slack 0.264/0.233/0.219
 SHELF margin 0.2540 / 0.2299 / 0.2229 ; x2 <= 0.7266 / 0.7422 / 0.7422 ; |th2| <= 1.343 / 2.239 / 2.239 deg
 |phi4| <= 10.11 / 11.62 / 11.74 deg ; beta4 in [0.2251,0.4352] / [0.2070,0.4499] / [0.1955,0.4547]
 D4 table (d4_arb.py): d(g) > 0.99 all 7 g; N(g,1/10) <= 7 (max at x->U-x).

## Controls (all as required)
 must-fail (exit 1): tampered bb cert (E1 cell of 13 marked excluded), TAMPER_CONST enclosure (both checkers),
 drop core 5 (both), rho=0.03, rho=0.01@L4, tampered slot cert (E1 bin of 13 fake-removed; both checkers).
 falsification (PASS): negctl_family (500 family members x 3 variants, 0 outside kept cells / final bins),
 single-square MC 2e6 (~1e5 feasible, 0 outside; tampered detected ~5e4), joint MC (599/741/982 feasible 4-tuples, 0 outside; tampered detected).

## Corrections to prior work
 - local_e1 Lemma 2.3 proof gap: "g'g^-1 maps every core square near a core square" does not follow (pi(C) != pi'(C) possible).
   Repair: >= 9 shared squares, dist <= 2rho+|L-U| <= 3rho+1e-4, certified N(g,1/10) <= 7 < 9 (valid for rho <= 1/30).
 - A4's float enclosures (x2<=0.7375, |phi4|<=10.21deg, beta4 in [0.229,0.433], mu4>=0.068) are not certified as such;
   the certified ones are in slot_exact.tex Table 1 (e.g. beta4 <= 0.4352, min mu4 >= 0.0649 at rho=0.005). Conclusions unchanged.

## Files
 slot_exact.tex / build/slot_exact.pdf (6 pages), run_all.sh + run_check2.sh (reproducible), runs/ (logs, exit codes),
 cert_bb_*.npz, cert_slot_*.npz, final_bins_*.npz, check_exact_*.json, check2_*.json, negctl_*.json, d4_arb.json, MANIFEST.json.

## Unfinished / open
 - Nothing open for the milestone. Not attempted: rho > 0.01 (method fails at 0.03; 0.01 needs level 5).
 - Downstream: local_e1.tex should cite this certificate (Lemma 7.1 -> VERIFIZIERT-EXAKT, Lemma 6.2 on certified bins) and fix Lemma 2.3's proof.

## Log
- 23:40 fresh start, dir created. Reading A4 materials.
- 23:50 read A4 (local_e1.tex sec 7, slot_bb/step3/3b/3c, logs). e1arb.py written (arb enclosures from shared/e1_exact.json, sha checked).
- Design: exact SAT reformulation for two unit squares: disjoint interiors <=> max(||R(-thA)d||_inf, ||R(-thB)d||_inf) >= 1/2 + w(phi),
  w(phi) = (|cos phi|+|sin phi|)/2, d = aB-aA, phi = thB-thA. Per-line form G_{o,m} = n_{o,m}.(a_other-a_o) - 1/2 - w(phi).
  Layer 1 = float numpy search (own code), Layer 2 = arb checker of every decision (tree tiling, exclusions, capacity, clusters, arc-consistency cuts, per-cell STRUT/SHELF/SAT-validity).
- 00:0x Layer1: search_bb.py (rho=0.005, maxlev 4: 417618 kept cells, 4-region diam 0.9561) and search_slot.py (clusters OK: 1933 cover cells, 3 comps;
  arc consistency converged in 3 sweeps: final bins 2:260, 9:1721, 13:1377, 4:1467; ~3.2M octree witness pairs). Next: arb checker check_exact.py.
- 00:08 *** rho=0.005 PASS in arb checker (check_rho0.005.log, exit 0, 59 s): stage1 181676 exclusions verified (arb), 4-region diam 0.9561<1,
  pocket cover 1933 grid cells / 1095 in triangles / 3 comps no inner edge; arc consistency 9 steps, 206...k bins removed, 3.16M witness pairs verified (arb);
  stage5: SAT validity 5 pairs all bins; STRUT-A 4: min slack 0.0347 (mu>=0.0649, |phi4|<=10.10deg, beta4 in [0.2252,0.4351]); STRUT-A 13 slack 0.264;
  SHELF margin 0.254 (x2<=0.7266, |th2|<=1.343deg); case-B prereqs |f|<=1/2, h>=1/2 OK.
  Next: rho=0.008, negative controls, d(g) table, LaTeX, MANIFEST.
- 00:12 *** rho=0.008 PASS in arb checker (check_rho0.008.log, exit 0, 82 s). STRUT-A 4 slack 0.0107 (mu4>=0.0502, |phi4|<=11.62deg), 13 slack 0.233, SHELF margin 0.230.
  rho=0.01 at maxlev 4: capacity FAILS (4-region bbox diameter 1.0054) -> not claimed.
- 00:20 negative controls: tamper-bb (kept leaf with E1 pose of 13 marked excluded) -> checker exit 1 OK; TAMPER_CONST search (rotation+Lipschitz terms dropped) -> checker rejects witnesses, exit 1 OK;
  drop core 5 -> 4-region diam 2.09, exit 1 OK; negctl_family (500 family members x 3 variants incl. spread to U+1e-4 and wall-clamped contraction to U-1e-9, 0 outside kept/bins; MC 2e6 samples ~1e5 feasible 0 outside; tampered MC detection ~5e4) PASS at 0.005 and 0.008.
  running: rho=0.03 control, rho=0.01 at maxlev 5 (bonus).
- 00:27 rho=0.03 control: capacity fails, exit 1 OK. d4_arb.py: d(g) > 0.99 certified for all 7 g (A4 table) AND refined count table N(g,1/10) <= 7 (max at x->U-x reflection: core squares 0,1,6,7,10,14,16 map near core squares).
  NOTE: A4 Lemma 2.3 proof step "g'g^-1 maps EVERY core square near a core square" is unjustified (pi(core) != pi'(core) possible); correct argument uses >= 9 shared squares + N(h, 2rho+|L-U|) <= 8; certified for rho <= 1/30.
  rho=0.01 at maxlev 5: Layer-1 passes (4-region diam 0.9889); arb check running (bonus).
- 00:22 *** rho=0.01 (maxlev 5) PASS in arb checker (check_rho0.01_L5.log, 165 s) -- bonus.
  negctl_joint.py (favourable core perturbations, chained sampling): rho=0.005: 599 feasible 4-tuples, 0 outside final bins, tampered 1143 detected. PASS.
  run_all.sh launched (full reproducible run into runs/, exit codes runs/exit_codes.txt). Next: LaTeX slot_exact.tex, MANIFEST.
- 00:24 checker hardened (status-code check; independent exact bin-cover check: 327984 incidences at rho=0.005) -> PASS 64 s. run_all.sh relaunched from scratch (runs/).
  slot_exact.tex drafted (numbers to be synced with runs/ after run_all finishes).
- 00:47 run_all.sh complete (runs/exit_codes.txt): CHECK_rho0.005/0.008/0.01(L5) exit 0; negctl_family/joint all PASS; must-fail controls
  (tamper_bb, tamperconst, drop5, rho0.03, rho0.01@L4) all exit 1. slot_exact.tex compiled (build/slot_exact.pdf, 6 pages), tables synced with runs/.
  d4_arb: d(g)>0.99, N(g,1/10)<=7. Next (spare time): independent 2nd checker check2_vertex.py (vertex-based SAT, natural interval ext.,
  6-D subdivision, own E1 loader, own tree/cluster code) for stage 1 + stage 4 witness pairs + stage 5.
- 00:40 check2_vertex.py (independent 2nd checker: own E1 loader, vertex-form SAT with natural interval extension + 6-D bisection,
  own tree/cluster (bitsets+BFS)/bins/Morton-range coverage code). Trial rho=0.005 (stage-4 sample 3000/step): PASS in 39 s,
  all 181676 stage-1 exclusions re-verified (66 bisections). Full runs launched: rho=0.005 in 2 parts (runs/CHECK2_rho0.005_part*.log).
- 00:46 check2 full runs PASSED earlier for rho=0.005 (181676 excl + 3163469 pairs, 98 s) and 0.008 (186359 + 5064458, 148 s);
  check2 tree check then rewritten memory-light (int64 codes; level-5 sets used 3.2 GB/process) -> run_check2.sh relaunched
  for 0.01/0.005/0.008 + negative controls (TAMPERSLOT: E1 bin of 13 fake-removed with copied witnesses; TAMPERCONST; drop5).
- 00:58 FINAL: run_check2.sh all exit codes as required (runs/exit_codes_check2.txt); tex synced; MANIFEST written last.
- 01:00 d4_float_crosscheck.py (independent float, numpy): same d(g) and N(g,1/10) as d4_arb; identity correctly fails (negctl). MANIFEST regenerated.
