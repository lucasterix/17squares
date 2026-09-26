# STATE p2-s12c-slide4
Start: Sat Sep 26 19:49:20 CEST 2026. Wall-clock 240 min -> deliver by 23:49; stop launching new computations at 22:49.
CPU cap 4 CPU-h. CPU used: 0.
## Done
- created dir
## Next
- read PLAN.md, G1_BERICHT, s12a-strut4 RESULT + tex + certs, s12b-types, a4 lemmas
## Log
- 19:49 start. Read s12a RESULT/tex (u4 := uB.(a4 - a8^E1), window Theta=[13/25,123/100], centre box), s12b RESULT/tex
  (T3: final bins of 2,9,13,4 at rho=0.03, L<=U+1e-3; bin (i,j,k) = [i/128,(i+1)/128]x[j/128,..]x[k/128-1,..], 9 at 1/64;
  every representative in [-1,5/8] is covered).
- 20:05 bins analysis (FLOAT): bins4: u4 >= -0.19164, 287 bins with umin<-0.18, 1696 with umin<-0.16; folded phi4 in
  [-21.10,16.53] deg (only 2 bins partly outside window [-20.40,20.28]). bins13: u13 := uB.(a13-a3^E1) >= -0.17592.
- DESIGN: three low-dimensional B&B lemmas (tree/arc-consistency structure, core squares as uncertain delta-boxes):
  Stage 0: every packing's square 2 contains rectangle R2 (3-dim B&B over bins2; wall, floor, core 6).
  Stage A: every packing's 13 has u13 >= c13 (6-dim B&B: bad bins of 13 x bounding box of 9; 9 floor, R2, core 6,12,3;
           13 core 3,12,8; pair (13,9)).
  Stage B: every packing's 4 has u4 >= umin and window (6-dim: bad bins of 4 x bbox of 13; 13 via bins13, stage A,
           core 3,12,8; 4 core 8,16,5,0,3; pair (4,13)).
  delta=0.02 follows from delta=0.03 (monotone); may also run separately.
- 20:07-20:13 Layer 1 (code/search.py, float): S0 (R2=[1/2,499/500]x[1/10,9/10]) 5555 leaves; SA c13=-0.15 296707 leaves,
  c13=-0.14 864649 leaves (1.2 CPU-s... few s), c13=-0.135 FAILS (resolution exhausted); SB umin=-0.16, c13=-0.14, window:
  579739 leaves (2.9 CPU-s).  => proposes u4 >= -4/25 + window at delta 0.03 (D03 hypotheses; implies D03u18, D02, D02u18).
- check1 (arb support form): S0_d03 exit 0 (5555); SA_d03_c14 exit 0 (864649 leaves, 1726183 tiling nodes, 91 CPU-s).
- check2 (numpy outward-rounded intervals + gmpy2/MPFR trig, vertex form, BFS tiling last coord + exact volume):
  S0_d03 exit 0 (0 bisections).
- written: code/negctl.py (genuine configs + exact point tests), code/tamper.py (TA-TG), neg-control domains in both
  checkers (SA_d03_c12, SB_d03_u12_c14_w genuinely false; *_noR2, *_nofloor, *_no13 neighbour removed).
## CPU used so far: ~0.05 CPU-h
- 20:20-20:32 check1 SA exit 0 (864649, 91 CPU-s), SB exit 0 (579739, 52 CPU-s); check2 SB exit 0 (3686 bisections,
  19.5 CPU-s); check2 SA first failed on codes 32/33 (vertex form needs bisection in 9's angle; bisection was
  capped/mis-directed) -> fixed (bisect only the coordinates the code depends on, chunked DFS, depth <= 20) -> exit 0
  (3244511 bisection sub-boxes, 35.9 CPU-s).
- FLOAT probes: SB with c13=-0.14 does NOT close at umin=-0.155 (6M nodes) nor -0.15 (chain-model min u4 ~ c13-0.0102).
- 20:33 launched code/run_all.sh: delta=0.02 certificates, both checkers on all six certificates (final code),
  negctl genuine, tamper TA-TG, presented-as (false/reduced domains), must-fail searches. -> logs/exit_codes_final.txt,
  logs/exit_codes_neg.txt
- inputs/final_bins_r0.03_L4.npz = copy of s12b-types/data (SHA f3c85de9...), used by search/check1/check2.
- 20:36 delta=0.02 Layer 1: S0_d02 5342, SA_d02_c14 371340, SB_d02_u16_c14 (no window) 207066 leaves.
- 20:38 code/witness.py exit 0 (EXACT, arb): W1 = without square 2 (R2) Lemma A is false (13 at u13=-0.144, 9 at
  (1.47,0.5005), core 3,12,6 shifted <= 0.002 in their boxes; all pairs certified disjoint; 13 in bins; SA leaf there has
  code 33); W2 = without square 13 Lemma B is false (4 at u4=-0.17 disjoint from 8,16,5,0,3; in bins4; SB leaves over
  that 4-pose have codes 20/31/40 only). W3 (no floor) informational only (outside Y0).
- final re-verification with final code: check1/check2 S0_d03 and SA_d03_c14 exit 0 (so far).
