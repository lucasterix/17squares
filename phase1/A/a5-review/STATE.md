# a5-adversarial-review STATE
Start: 2026-09-26 02:49:49 CEST. Budget 90 min -> hard stop ~04:15.
Status: fresh start. Reading local_e1.tex, a1b, a2, a4b, a3 artefacts.
03:00 Read local_e1.tex fully; a2 tex Sec 1-5 (bootstrap thms); a4b slot_exact.tex fully; CHART_Bprime.md.
  Human-lemma review so far: SAT (2.1), STRUT (4.1 i-iii), SHELF (5.1), a2 Thm boot + boot2, a4b Lemmas 1-2: no error found.
  Logical chain fixed-side: complete given numeric inputs (SAT 6.1 @17/1000, SLOT @1/100 L5, bootstrap eps0 @1/100).
  SLOT domain: centres in [1/2,17/4]^2 (covers L<=U+1e-4), angles [-1,5/8) (> pi/2): OK.
Next: own float model + adversarial genuine-packing searches (fixed-side min L; 78-direction side growth; power control).
03:08 Own FLOAT model a5_model.py (E1 from e1_exact.json via mpmath): E1 genuine, 22 contact pairs, S4=S13=shelfmid=0.
  a5_break.py (own SLSQP, vertex-form SAT, line re-selection, all-lines support-form re-check):
   - power controls (must find L<U): remove 4 -> L-U=-1.19e-4; remove 13 -> -2.73e-3; remove 2 -> -6.53e-4 (all at delta=0.01,
     matching A4 chart negctl slopes -0.01348/-0.2733/-0.0672 per unit); remove 9 -> -1e-14 (rattler, no gain). PASS.
   - fixed-side break: rho=0.01 big starts 294/300 genuine, min L-U=-4.9e-13 (at E1 family); rho=0.017 295/300, min -2e-14. NO BREAK.
   - 78-direction side growth (z_j=+-delta forced), genuine packings: min ratio (L-U)/delta = 0.013788 (d=0.002), 0.014703 (0.008),
     0.015007 (0.01), all at th7+; 0 violations of 0.006741. (11 directions infeasible: walls.)
  a5_target.py rho=0.01, L<=U+1e-4: extremes of SLOT quantities over genuine packings all well inside a4b Table 1
   (strut4 slack >= 0.1559 vs cert 0.0048; x2<=0.6119; |th2|<=0.10deg; S4,S13,shelfmid min 0). Agrees with a3 break4 numbers.
Next: chart-level adversarial search a5_chart.py (iso at dL<=0, growth, dropped-row power controls).
03:20 chart-level (own rows re-typed from CHART_Bprime.md; all 47 rows vanish at z=0 in all 128 branches):
   - iso (max sigma z_j at dL<=0, |z|<=0.01, 128 branches x 3): all 384 converge to |z|<=9.5e-11. NO counterexample to rho_B'>=1/100.
   - power: drop S4 / S13 / shelf -> |z|=0.01 feasible at dL<=0 in 16/16 sampled branches. PASS.
   - a5_power_chart.py: genuine 16-square packings at L<U (2/4/13 removed) satisfy all wall+pair rows of the best branch
     (min -4e-15) and violate exactly the underivable row (shelfmid -0.010, S4 -0.0075, S13 -0.0112). Consistent.
   - chart growth (all 128 branches, delta 0.008/0.01/0.002) running in background (bti2tcdpa).
03:22 more FLOAT falsification (all own code):
   - chart growth (a5_chart_growth.py, all 128 branches, th7+ and 1 random target each): delta=0.008 min ratio 0.014703,
     delta=0.01 min ratio 0.015007 (both th7+), 0 violations of the claimed 0.006741 / 0.006. Equal to genuine-packing minima.
   - a5_satvalid.py: max over the r=17/1000 box of min_k g for the 97 non-tight core lines: worst (7,8) line (7,3) = -0.00308
     (< certified bound -0.00219, consistent); 0 lines can separate; 23/23 tight lines reach >= 0 (control).
   - a5_swap.py: forcing 13/4 axis-parallel, 13 +-20deg, 4 +-15deg, 2 +-12deg, 9 at 45deg (core within 0.01, L<=U+1e-4):
     no genuine packing (best residual violation -0.0047 (9 at 45deg) .. -0.086). Consistent with SLOT.
   - hashes of the certificates on disk == hashes reported by a1b/a2 and recorded in a3's MANIFEST (same files checked).
REVIEW OF LOGIC (done): SAT 2.1, STRUT 4.1(i-iii), Cor 4.2, SHELF 5.1, Lemma 6.1 statement, a4b Lemmas 1-2 and stages 1-5,
   a2 Thm boot / boot2 (incl. delta-monotonicity, class alignment in a2common.align): no error found.
ISSUES (all minor): (1) local_e1.tex outdated (Thm 8.2 OFFEN, rho_s=0.005, crude radius step 4); (2) Lemma 2.3 radius
   1/(2 sqrt2) unproven (gap found by a4b; repair only rho<=1/30) -- not needed, step (1) only needs a minimising (g,pi);
   (3) side growth certified with kappa=0.006741 (<c/2) not c/2; (4) a3 c/2@1/100 = VERMUTUNG; (5) human lemmas had no
   second-agent check before a5; (6) Prop 3.2(d) FLOAT, unused; (7) certs_Bprime alignment caveat handled by a2 align().
VERDICT: accepted-with-repairs (fixed side rho*=1/100; side growth kappa 0.006741 (<=1/125), 0.006 (<=1/100)).
03:26 Re-ran a3's replay (scripts copied to a3copy/, hash-identical to a3's) on the current a2 certificates:
   eps0 delta=1/100: 32/32, max beta 2.93e-10, EXIT 0; two-sided c/2 (0.006741) delta=1/125: 32/32, max beta 0.67485, EXIT 0;
   NEG drop S4: 0/32, EXIT 1. (SLOT replays NOT re-run by a5: 1 GB npz extraction; relied on logs + matching hashes.)
03:27 DELIVERED. Verdict accepted-with-repairs. MANIFEST.json (57 own files incl. a3copy/, 20 external inputs, SHA-256).
  Unfinished: SLOT replays not re-run by a5 (relied on logs of 3 codes + hash match); E1 not re-derived from SOLUTION tex;
  all a5 tests are FLOAT falsification only (no new certificates).
