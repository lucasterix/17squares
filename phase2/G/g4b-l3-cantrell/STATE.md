# STATE g4b-l3-cantrell

Start: 2026-09-26 18:39:48 CEST. Wall-clock budget 600 min -> deliver by 04:39 (27.09.); stop launching new
computations at 02:09. CPU cap 8 CPU-h.

## Done
- 18:40 read GLOBALPROGRAMM, PLAN 0a, G1 report, S4 template (RESULT, burns_open.tex, word.py), forcing_v2.tex
  (Props cantrell / l3), b4 cert trees. Copied basins_all_copy.json (B004 = L3, B006 = Cantrell after sorting by L).

## Key numbers (labels)
- (none yet)

## CPU used
- ~0 CPU-s

## Next step
- wlib.py: contacts + stress of B004/B006, generic word LP with independent angles, check G(basin) = L.

## 19:25 update
- Contacts/stress (runs/contacts.log): full-contact word LPs reproduce L (L3 4.678574827120, C 4.680125311320) with/without cells.
- NEW mechanisms (hand-derived, closed forms match sub-word LPs to 1e-15, code/closed.py):
  Cantrell double arch H_C(tR,tL) = (S/2 + cL K(tR) + cR K(tL))/(S + cL cR), K(t) = 2 + cos t/2 + 5 sin t/2 + sin t cos t
  (links 9->3->13->15->1<-16<-14<-4<-10, walls 9B,10B,13R,14L,1T); common tilt: (4 + c + 6s + 2cs)/(c + 2s).
  L3 pocket H_L3(th,ga) (links 11->0->6->14->8, 11->5->16 (p2), 16->2->3, 13->4->6->1->3 (v), walls 3T,4R,8T,11B,13B,14R,16L).
- FLOAT: exact-pattern G = max(F_C, H_C) (C) and G = max(F_L3, H_L3) (L3) at all tested angles; min over angles = L_basin.
- VERIFIZIERT-EXAKT (code/exact_pocket.py, runs/exact_pocket.log, EXIT 0): H_C > 4.6755301 on [0,85.228 deg]^2
  (min 4.6785735104 at tR=tL=32.935 deg, FLOAT) and H_L3 > 4.6755301 on [0,85.228 deg]^2 (min 4.6784072488 at
  (49.040, 34.122) deg, FLOAT). Path1 Bernstein exact (15 / 23 boxes), path2 arb (1.10e6 / 3.16e6 boxes), NCs rejected.
- F alone: F_C = U at tilt 37.7105 deg (min F_C 4.6213 at 45 deg); F_L3 min 4.5709 -> closed bounds alone do NOT beat U.
## CPU used: ~330 s

## 19:45 update
- FLOAT windows (runs/windows_pocket.log): C-arch (min over tilts [0,85]^2): per-direction min window 0.605 deg
  (sq3 clockwise / sq4 counter-clockwise, rate -0.284/rad); 9,10: 8.36; 13,15,14,16: 6.20 (2nd order); 1: >=20 (gain).
  L3-H: min 1.338 deg (sq3 -, rate -0.115/rad; +: 2.05); others >= 7.19 deg; 4, 11, 16 gain both ways.
- Cell margins (runs/margins.log): C-arch binding 0.2976 (1-15/1-16); L3-H binding 0.0486 (0-11); L3 link 14-15 has
  margin 0 (vertex-vertex) -> L3 word uses 8-15 (B4 tree); F-part of Cantrell 0.0396 (2-15/2-16).
- Relaxations (runs/relax_pocket.log): every link and every angle hypothesis load-bearing (min < U when dropped/freed);
  NOTE the first run minimised over [0,85]^2 where the nearest-normal LP representation flips (artefacts at 82.05 / 4.59);
  rerun relax2 with domains C [5,80]^2, L3 [5,85]x[0,80] queued in chain2.
- common box v1 (vertex heuristic) was WRONG for V-shaped gains (sq1): fixed (worst point 0 for gain squares), rerun queued.
- RIGOROUS attempt (new): Cantrell double arch open type with S4.2 machinery: code/s42c (geom.py arch LP, rig/flp verbatim,
  bb_arch.py), checker/check_arch.cpp (S4.2 C++ checker adapted: link table, subs, domain, KM=9). Test: 256 roots,
  5606 node certs verified (partial), 0.2 s/root at w=0.1 deg, slab 1/4. Production queued via code/switch.sh:
  tau_R <= tau_L in [35,39] deg, w_rel = w_fr = 0.1 deg (136 slab pairs x 128 orthants = 17408 roots, est. ~1 CPU-h).
  Half-arch split (code/s42h) ABANDONED: splitting at square 1 loses the coupling -> first-order loss in r13/r14.
## CPU used: ~0.9 CPU-h (estimate incl. chain1 so far)

## 20:00 update
- Structural: KKT stress split Cantrell 0.0955 F_C + 0.9045 H_C (Burns 0.095/0.905!), L3 0.029 F + 0.971 H
  (gradients exactly antiparallel). Pocket words flat (<= 0.04/rad) and globally > U; basins = crossing points.
- L3 rigorous probe: code/s42l3 (geom for pocket network, 25 vars, 164 rows, 64 branches, 12 params, 1024 orthants),
  checker/check_l3.cpp; probe 1.9-2.7 s/root; production queued in chain2: one slab pair t=phi6 in [49.5,49.75],
  g=phi5 in [36,36.25], w=0.1 (1024 roots, ~0.55 CPU-h) + checker + NCs (code/nc_l3.py).
- Queue: switch.sh (waits for chain1 NLPs) -> run_bb.sh (arch production [35,39]^2 + check_arch + nc_arch + validate)
  -> run_chain2.sh (common box pocket v2, relax2 pocket, L3 production+check+NC, windows full, common box full, relax2 full).
- tex parts: tex/g4b_words.tex (main), sec_open.tex, sec_open_l3.tex, sec_numbers.tex, sec_plan.tex (placeholders %%..%%).

## 20:16 update
- ARCH CENSUS (code/arch_census*.py, runs/arch_census_margins.log, FLOAT): 10 of 194 catalogued basins contain a proper
  double arch (all 8 cells, margins 0.04-0.30): Cantrell 4.680125 (37.05,37.05), 4.681980 (35.93,41.09), 4.681990
  (35.93,41.10), 4.682716 (38.33,41.01), 4.693320-4.693328 x4 (50.7,38.1), 4.697247 (50.68,44.22; rel 0.27 deg),
  4.730015 (64.96,39.28); in 9 of them L = H_C(tau_R,tau_L) to 1e-15 (arch is THE tight mechanism): "arch family".
- Orchestration now: switch3.sh (pid 52084): waits for run_bb.sh (arch main [35,39]^2 i<=j + check_arch + nc_arch +
  validate) -> kills paused chain1 rest -> run_ext.sh (arch extension pairs i<16, 16<=j<25: tau_L up to 41.25, covers
  basins 4.681980/4.681990/4.682716; +144 pairs ~1.2 CPU-h) -> check_arch_ext on both files -> nlp L3 B -> common box v2
  -> L3 rigorous (bb_l3prod, check_l3, nc_l3) -> relax2 pocket -> windows full -> common box full.
- NLP results so far: Cantrell A (26 frozen), C (8 relative): all L - L_C >= +6e-5; B: 13_axis start -> E1 (L=U to 1e-15),
  15_axis -> 4.7678, 1_rot -> 4.6915, others back to Cantrell. L3 A: 18 frozen so far, all L - L_L3 >= +1.1e-4.

## 20:25 update -- WORD ATLAS FINDINGS (FLOAT census, light CPU)
- code/closed_census.py (runs/closed_census.log): side = closed-form word at the basin's own angles (|diff|<1e-9) for 60 of
  194 basins: h_burns 26, F_L3 19 (incl. E1!), H_C 9 basins, f_chain 8, F_C 3, H_L3 1 (L3 only). EVERY catalogued basin
  in (U, 4.683) is tight for a pocket word that is > U for all angles: Burns x3 (h), L3 (H_L3), M2 (h at b=49.499!),
  Cantrell (H_C), 4.681690 x2 (h at 48.07), 4.681980/4.681990/4.682716 (H_C).
- code/burns_pocket_census.py (runs/burns_pocket_census.log): 22 basins below 4.70 CONTAIN the Burns pocket sub-word
  (L1, L6-L11) with all 7 contacts tight and open cells (margins 0.07-0.16), incl. M2 (b=49.4992, margin 0.1288),
  4.681690 x2 (48.07), 4.683028/4.683484/4.683831 (47.2-47.5), 4.686381, 4.688103 x4, ..., 4.692759 (44.32), 4.696565 (43.33).
  => S4.2's POCKET certificates (b in [10,50.5], w=0.1) already prove an open-type theorem for all of them (the pocket
  node certificates use only pocket rows): M2's neighbourhood is covered WITHOUT new computation (corollary, see tex).

## 20:45 update
- M2 detail (runs/m2_pocket_detail.log): M2 contains the Burns pocket word exactly (D4 element 5, b = 49.499240 deg,
  7 contacts with gaps <= 5e-11, frames exactly axis-parallel), L_M2 - h(b) = 4.2e-12 -> Corollary pocketfamily (tex).
- mirror check (runs/mirror_check.log): G_A(p) = G_A(mirror p) to 2.7e-15 at 40 random points (FLOAT support of Lemma mirror).
- branch-free relaxation probe (runs/branchfree_probe.log): replacing each parallel-pair disjunction by one bisector
  constraint loses <= 6.8e-4 at w = 0.1 deg (arch and L3) -> node tests with 1 LP instead of 16 / 64 (proposal).
- Orchestration: switch5.sh (pid 56293): after run_bb.sh -> L3 B&B+check+NC -> common box v2 -> run_ext22.sh (arch
  extension tau_R in [35,39], tau_L in [40.5,41.25], 48 pairs, + check_arch_ext22) -> NLP L3 B -> relax2 -> windows full.
- arch main run: 3712/17408 roots at 20:40, 0 failures, ETA ~22:40.
