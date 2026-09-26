# STATE g2-sixtilt-charge
Start: 2026-09-26 18:39:48 CEST. Wall-clock 600 min -> deliver by 2026-09-27 04:39; stop launching new computations at 02:09 (75%).
CPU cap 20 CPU-h. CPU used so far: 0.

## Done
- 18:40 read GLOBALPROGRAMM, G1_BERICHT, S8 RESULT, Kleddamag METHOD, S6 scout result, S8 engine source.

## Next
- Written check of the class-conditioned argument (D4, tilt conventions).
- Build LP with cutting planes at T=V for 12*Gs+5*Ga-M.
- 18:55 infrastructure: src/design.py (designs in unit-parent coords, Kleddamag transport modes scale/split/stretch,
  float + numba rows), src/exact_sep.py (S8 path-A engine wrapper; reproduces Kleddamag minima 998727933 @1207,
  998797422 @547, 1000000031 @0 on the identity design), src/lpclass.py, src/cp_lp.py, src/cp2.py (warm-start LP).
- 18:50 FLOAT grid-row LP upper bounds at V (Kleddamag rules, every 64th interval, h=0.1):
  split a20 0.99399 (universal 0.99168); scale 0 (corner collapse); stretch 0.98460; split a10 0.99653; a25 0.99211;
  a=1/64rad 0.99854; +lattice points 0.05: a20 0.99661 (univ 0.99608).  => class leverage tiny (0.2-0.6%).
- 19:00 cp_lp exact-separation run a20 at V (24+24 intervals): UB fell 0.9924 -> 0.9742 (it 6), LB 0.936.
  => FLOAT: Kleddamag-transported rules cannot certify SIX-TILT(20;V) (UB<1). Killed at it 6 (slow, load 45).
- 19:08 launched scan1.sh: T-scan class A (a20) at T=4.65,4.645,4.655 then universal at 4.645,4.65.
CPU so far ~0.25 CPU-h.
- 19:14 class A (a20) T-scan, 16+16 sampled intervals, exact separation (cp2.py):
  T=4.65: UB 0.99864 at it4 (<0.999, stopped)  => FLOAT: no certificate at 4.65 with these orbits.
  T=4.645: converged LB=UB=0.999712 (it 25)       => FLOAT: T_c(A,20deg) < 4.645 for Kleddamag-transported orbits.
  Dual (fractional obstruction) at 4.65: ring-like: small mass 12 = corners 3.59 + walls 5.95 + interior 2.46;
  large mass 5 mostly interior (41-45 deg). => FULL-RING-like, class-blind (src/dual_report.py).
- Wrote tex/sixtilt_charge.tex (reduction lemma, BEWIESEN draft), src/certio.py (export), src/verify_class_a.py
  (path A verifier), src/cg.py (column generation: point sites + 2-of-3 triangle clique rules).
- queue2.sh running: universal@4.645, classB@4.645, class A at V for alpha 0.8952,10,15,25.
CPU so far ~0.6 CPU-h.
- 19:25 universal @4.645: UB 0.99881 at it 8 (<0.999).  class B (>=6 tilted>20deg, 6Gl+11Ga) @4.645: UB 0.99879
  (gs=ga throughout, identical to universal) => class split at 20deg gives NO new lower bound; class A leverage only
  ~0.001 in LP value / ~0.003-0.004 in T (T_c(A) ~ 4.644 vs universal ~4.640-4.641).
- 19:20 exact_sep now returns an exact point in the INTERIOR of (argmin cell ∩ envelope) (earlier: cell midpoint,
  which can lie outside the envelope; LP rows were still valid, but dual certificates need interior points).
  Test: engine min == exact recomputation at that point (12/12), point strictly inside.
- dual_cert.py (exact LP-dual obstruction for a FIXED orbit set) + check_dual.py (independent: own parser/transport,
  FLINT fmpq, direct rules). First test certificate (clamped points, lambda=1.2133) -> both paths agree exactly,
  checker rejects (lambda>=1) = negative control OK.
- queue3: CG at V (a20; +40 points +40 triangle 2-of-3 rules per outer): outer0 UB 0.9715 -> outer1 0.9756.
CPU so far ~1.2 CPU-h.
- 19:30 BEWIESEN (tex prop:cap): for ANY charge at T>=U: 12Gs+5Ga <= (57/56) M (mixture 5/7 E1 + 17/56 grid16).
  => any class certificate at V needs >= 98.25% of the cap; Kleddamag universal reaches 94.1% of its cap 17/16.
- E1 control (src/e1_control.py) with V class-optimised weights (cp_lp best): total 0.9983 M <= M (consistent);
  E1 nearly saturates the class-optimised charge.
- Dual structure at V (CG outer 2): small 12 = corners 3.47 + walls 6.81 + interior 1.72, mostly at 0 deg;
  large 5 interior at 40-44 deg => E1/Burns-like frame with a 5-square tilted block (not only FULL-RING).
- path B (S8 pathb.py) reproduces path-A minima on an exported class certificate (intervals 0, 1207).
- 19:41 KEY: FOUR-TILT(1/64 rad; V) (class >=14 squares with tilt<=1/64 rad, objective 14Gs+3Ga; closes repo k=3):
  converged LP (Kleddamag orbits, 32 sampled intervals) = 0.998962 (LB=UB), 17Gs/M=1.0345, 17Ga/M=0.833.
  Only 0.1% short of 1 -> CG push planned (cap for this class: 29/28 = 1.0357, BEWIESEN same mixture argument).
- CG at V for SIX-TILT(20) stopped after outer 4: 0.9715 -> 0.9756 -> 0.9774 -> 0.9792 -> 0.9808 (+160 points,+40 tri).
- 19:52 VERIFIZIERT-EXAKT dual obstruction certificates (dual_cert.py + independent check_dual.py, exit 0 each), for the
  Kleddamag v1.1.0 orbit set, split transport, T=V:  FOUR-TILT(1/64rad) lambda=679294415/679999988=0.998962;
  FIVE-TILT(1/64) 0.989345; SIX-TILT(1/64) 0.980960; FOUR-TILT(20deg) 0.975617.  (certs/dual/dual_V*.json)
- 19:48 CG for FOUR-TILT(1/64;V) (cg4.sh: 39 small + 32 large intervals, +40 pts +40 tri per outer):
  outer0 UB 1.0 (unconverged, integral-looking obstruction), outer1 converged 0.99939.
CPU so far ~1.9 CPU-h.
- 20:00 !!! CG FOUR-TILT(1/64;V) outer 3: converged UB = LB = 1.001016 > 1 on 71 sampled intervals (ALL 39 small
  intervals + 32 large), exact minima with rounded integer weights (17Gs/M=1.0355, 17Ga/M=0.8400). Next: fullpass over
  all 2048 intervals -> certificate -> path A (all) + path B (sample) + controls.  (FLOAT until verified)
- 20:06 CG FOUR-TILT(1/64;V) trajectory (converged per outer, 71 sampled intervals): 0.99937, 1.0 (plateau, integral
  fake packing), 1.00102, ~1.0046, 1.00587, 1.00611 (pricing ratio 1.017, saturating). Stopped after outer 6.
  Extension: out/cg4_final_ext.json (point orbits + 2-of-3 triangle orbits). Fullpass over all 2048 intervals started
  (queue_cert4.sh -> out/fp4*).
- 20:12 !!! fullpass pass 3 (all 2048 intervals, exact S8 path-A minima over the quarter envelope, integer weights):
  M = 999999999664, Gamma_small(14-class, tilt<=0.8952deg intervals 0..38) = 60894071276 (argmin interval 18),
  Gamma_all = 50726139634 (interval 1012); 14*Gs + 3*Ga - M = +4695417102 (0.47%).  => certificate candidate
  FOUR-TILT(1/64 rad; V). Fullpass stopped; now: make_cert -> path A full verify -> path B sample -> controls.
- 20:14 PATH A PASS (verify_class_a.py, all 2048 intervals, FULL envelope, exact): certs/fourtilt_164_V.json
  sha256 12173fffc31ad494aa91cd499901aa4816788e08b99383b49dac03baeca1d7b8; M=999999999664; Gs=60894071276 (int 18);
  Ga=50726139634 (int 1012); surplus 4695417102; u_alpha=6137254964/781789865589 > tan(1/128) (arb). 79.5 s.
- 20:18 PATH B (S8 pathb.py: independent parser, FLINT geometry, direct rule evaluation) on 135 intervals (all 39
  small + 48 smallest overall + 48 random): 135/135 agree with path A incl. both binding intervals (18, 1012).
  Path B on the remaining 1913 intervals launched (out/verB_fourtilt_rest.jsonl).
- 20:24 negative controls FOUR-TILT cert (certs/controls_fourtilt/): path A rejects weight+1 (budget), u_alpha below
  tan(1/128), interval removed (chain gap), core side not formula, first point orbit removed (not D4-closed),
  D4 image dropped, multiplicities != 17, weight x10 with budget recomputed (declared minima differ; surplus would be
  hugely negative). Path B (--static) rejects weight+1, interval removed, D4 image dropped; its static mode needs
  Kleddamag's 'minimum_units' field -> not applicable to the class format (KeyError) -> reported, not counted.
  Cross-family control: same weights/ext re-targeted to T=4.7072 > 4+1/sqrt2 -> REJECTED (surplus -406165117150).
  Removing the LAST point orbit (unreferenced sites) is harmless and correctly still passes (not a tamper).
- 20:25 path B full (rest) paused at 238/1913 (all so far to be compared); CG for FIVE-TILT(1/64;V) started
  (init = Kleddamag + cg4 extension; ns=13, na=4) -> closes repo k=4 too if certified.
- 20:30 E1 control with FOUR-TILT certificate weights (float): sum over E1 = 0.99908 M <= M (E1 has k=7, outside the
  class; its 10 axis squares carry 1.0357 M/17 each).  tex compiles (tectonic, exit 0).
- CG5 (FIVE-TILT(1/64;V), init with cg4 extension): outer0 unconverged UB 0.99815 at pricing (+29 pts, +40 tri).
- 20:39 FIVE-TILT CG stalled at ~0.9971 (points/triangles saturating). Found and fixed a weakness in triangle pricing:
  adjacency used only centre distance (<1.42), so most triangles had non-overlapping pairs and were discarded; now a
  SAT overlap test. Added odd 5-cycle pricing (2-of-5 rule, budget 2 = odd-hole inequality). Restarted as cg5b
  (init ext = 365 items: out/cg5_stage1_ext.json). Path B full for FOUR-TILT: 373/2048 done, all agree; rest later.
CPU so far ~3.0 CPU-h.
