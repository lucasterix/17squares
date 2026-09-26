# a3-independent-checker STATE
Start: 2026-09-26 01:42 CEST. Budget 120 min -> deliver by ~03:35.
## Plan
1. Inspect stored data formats (e1_exact.json, a1b certs, a2 bootstrap, a4b slot)
2. Node.js checker: BigInt rationals, poly mod P_t, isolating interval for t0, rational interval sign eval
3. (a) E1 feasibility + zero set of active constraints
4. (b) chart-B' cone certs + moduli
5. (c) a2 radius chain
6. (d) a4b slot spot-check
7. float break attempts
## Progress
- [01:42] started, fresh (no prior STATE)
- [01:53] klib.mjs (K arithmetic, t0 refined to 2^-1100 by exact bisection, fixed-point interval Horner), geom.mjs (own rows/gradients from CHART_Bprime.md spec).
- [01:53] (a) e1check.mjs: 556 checks, 0 failures, exit 0. 22 contact pairs; 15 core contact pairs == chart spec; 4 core tight-but-not-contact pairs (5,6),(6,11),(6,12),(12,14) correctly dropped; 29 wall zeros (23 core).
- [01:53] (b) certcheck.mjs: 5849 checks, 0 failures, 16/16 negctl rejected, exit 0 (88 s). 128/128 branches, 32 classes, rank via ||I-XM||<1 (max 4.6e-15). moduli 2496 K + 2128 C + 368 F faces; min E_K 0.002767491000165461 (t7+), min E_C 0.013482034521812944 (t7+).
  NOTE: certs_Bprime member selections with (11,16) option 1 list rows in swapped vertex order vs lam; valid only after exact gradient matching (64 member row lists permuted). Not a math error; a format caveat.
- next: (c) own Hessian bounds + bootstrap replay; (d) a4b spot-check; float break search.
- [02:01] hessbound.mjs: own Hessian enclosures (63 rows). Own gradients == a1b rows_exact (63/63 exact K), own exact Hessians at E1 == a1b (263 nonzero entries exact). Own bounds never exceed a2's (max ratio 0.999999999); own Kmax(1/100)=7.8057 vs a2 7.8450.
- [02:01] bootreplay.mjs (one-sided + two-sided) with OWN rows/E_k/Hessian bounds, only a2's Lam taken. Results so far: eps0 d1/100 32/32 (max beta 2.9e-10), eps0 d1/125 32/32, c/2 d1/200 32/32 (0.62957), c/2 d7/1000 32/32 (0.80556). Negctl: drop S4/S13/shelf -> fail; delta 17/1000 -> fail; Hessian x3 -> fail.
- break search (FLOAT, breaksearch.py): side rho 0.01 (393 genuine runs) and 0.017 (295): min L-U = -5e-13 (float noise at E1, dcore 1e-13); rows S4/S13/shelfmid at L<=U+1e-4, rho 0.01: min -1.5e-13 (no violation). growth mode v1 was mis-formulated (delta free) -> discarded, to be redone.
- [02:03] one-sided replays (logs/replays.log): ALL 8 a2 one-sided certs 32/32 with own bounds: eps0 d1/100 (2.9e-10), eps0 d1/125, c/2 d1/200 (0.62957), c/2 d7/1000 (0.80556), 0.006 d1/125 (0.74528), 0.00337 d1/100 (0.31526), robust 0.0055 d1/125 x1.01 (0.60650), 0.003 d1/100 x1.01 (0.27106). Negctl (must fail) all fail: drop S4 / S13 / shelfmid (0/32), delta 17/1000 (0/32), c/2 cert at delta 1/100 (0/32).
- [02:03] two-sided (logs/replays2.log): (0.006741,1/125) 32/32 worst 0.67485; (0.006,1/100) 32/32 worst 0.64953; widened 1%: (0.006741,1/125) 0.67877 ...
- [02:03] slotcheck.mjs (own fixed-point interval SAT + bisection): rho 0.005: tiling exact at 5 levels, ALL 181676 stage-1 exclusions re-verified, 60003 sampled stage-4 pairs verified, TAMPERSLOT rejected, 13-E1-pose cell not excludable, genuine poses in kept cells. rho 0.008: ALL 186359 exclusions + 60003 pairs OK. rho 0.01 L5 running.
- breaksearch2.py: growth2 (fixed coordinate at delta0) and sep (maximise margin of non-tight lines) modes written.
- [02:13] rho 0.01 L5: first pass had 368 exclusions unverified because own test did not split the core box; with 6-D bisection (core box split too) ALL 686630 verified. Stage 2 capacity (own): 4-region diam 0.95610 (rho .005). Stage 5 (own angle-free STRUT/SHELF, all final bins): rho .005 STRUT4 slack >= 0.03671, STRUT13 >= 0.26565, SHELF >= 0.25408, case B f4 in [0.1877,0.2379], h >= 1.4753.
- [02:13] two-sided: widened 1% (0.006,1/100) 0.65575 OK; negctl drop S4 fails (0/32). NOTE: 2s c/2 cert (made for 1/125) replayed at delta=r=1/100 with OWN (tighter) Hessian bounds SUCCEEDS 32/32 (worst 0.90278, class 29) -- a2 reported FLOAT failure at 1/100 with its looser bounds. Single-code result -> VERMUTUNG.
- [02:13] hess_fd_validate.py (FLOAT, mpmath FD, 3780 samples incl. corners): 0 violations of own enclosures at r=1/100.
- [02:13] facecheck.mjs: a2 radius_face_1_125: 2496 faces all rho_F >= 1.2333e-3 with own K-hat; own min 1.23745e-3 (t7+). 0 failures.
- [02:13] extracheck.mjs: 96/96 a1b nonzero-cone directions of relaxed charts verified (v!=0, Av>=0, violates omitted row).
- [02:13] break2: growth2 min ratio (L-U)/delta: 0.0212 (1e-3), 0.01409 (4e-3), 0.01470 (8e-3) > 0.006741; sep (rho .017): max margin of any non-tight line over genuine packings -0.0640 < 0. No break.
- [02:20] genuinecheck.mjs (rule-5 controls, own interval rows 2^-256): G1 homothety genuine (all 128 branches) OK; G2 B'-feasible points dL/|z| = 0.016476/0.014081/0.013572 (c sharp) OK; G3 relaxed-chart configs at side U-1.1e-9 feasible, omitted row < 0 OK; G4 E1 at U-1e-9 infeasible in all 128 branches OK. 21 checks 0 fail.
- [02:20] false-claim control: 2s replay with eps=0.0137 at delta<=1/125 REJECTED 0/32 (and G2 shows ratio 0.013572 exists).
- [02:20] secondorder.mjs: 128 raw / 32 first-order / 128 second-order (own exact Hessians) == a1b.
- [02:20] d4float.py (FLOAT): D4 table d=1.1135,1,1,1,1.2042,1,1; N(g,1/10)=3,2,3,7,4,2,3 (max 7) == a4b.
- [02:20] break3 (FLOAT, genuine packings, phi7=+delta0 forced): (L-U)/delta = 0.013528 (3e-4), 0.013635 (1e-3), 0.014093 (4e-3), 0.014703 (8e-3), 0.015007 (1e-2); other faces >= 0.2266. All > 0.006741; c_B' essentially attained by genuine packings.
- final_chain.sh -> run_all.sh (exact pipeline, logs/final/) scheduled after slot + break4/5 finish.
- [02:24] slot full runs (logs/slot.log): rho .005/.008/.01: ALL stage-1 exclusions (181676/186359/686630) and ALL stage-4 (bin,node) pairs (3163469/5064458/5839251) verified with own interval test; stage 2 diam 0.95610/0.98886/0.98891; STRUT4 slack >= 0.03671/0.01353/0.00823; STRUT13 >= 0.26565/.../0.22214; SHELF ok; TAMPERSLOT rejected; genuine poses kept.
- [02:24] break4 (FLOAT extreme poses of 2,4,9,13 over genuine packings, core within rho, L<=U+1e-4): all inside a4b's certified enclosures (e.g. x2 <= 0.61189 vs 0.7266; |th2| <= 0.10 deg vs 1.343; y9 <= 0.5934 vs 0.797).
- [02:24] break5 sep (FLOAT): max margin of non-E1-tight lines: (7,8) line 7:3 -0.0640; (4,16) 16:2 -0.0990; (3,6) 6:0 relaxed -0.0545; (3,15) 15:0 relaxed -0.0478. No SAT-branch violation.
- [02:24] run_all.sh (final exact pipeline) started via final_chain.sh; slotcombi.mjs (stage 3 + stage-4 bookkeeping) written, to run after.
- [02:38] FINAL run_all.sh: all 28 steps exit as required (21 positive exit 0 except the robustness probe rp2s_c2_AT_d100_widen = 1; 7 NEG replays exit 1). logs/final/exit_codes.txt.
- [02:40] run_extra.sh: slotcombi x3 (stage 2/3/4 bookkeeping == a4b numbers), slotsat x3 (stage-5 SAT-branch validity, all final bins), coresat (A4 Lemma 6.1 input at r=17/1000, all 15 core contact pairs; binding (7,8) line 7:3 certified), FLOAT FD Hessian validation 1/100 & 1/125 (0 violations), d4float: all exit 0 (logs/final/exit_codes_extra.txt).
- [02:41] robustness probe (own bounds x hinf, a2 multipliers): eps0 d1/100 passes x1.1, fails x1.2 (30/32); eps0 d1/125 passes x1.3, fails x1.5 (30/32). 2s c/2 at d=1/100: passes with own bounds (0.9028) but fails with 1% widening (30/32) -> near-critical.
## DONE (deliverable complete). Unfinished: stage-5 (b,c) re-derivation of A4 Lemmas 4.1/5.1 (human proofs, not checked), labelling lemma only FLOAT cross-check, genuine-packing transfer of side growth needs SLOT at L>U (OFFEN, as a2 says).
- [02:42] removed derived a4b_npz/ (1.0 GB unzipped copies; run_all.sh re-extracts).
- [02:45] d4exact.mjs: exact centre-only upper bound N(g,1/10) <= 8 for all 7 g != id (reflection x->U-x gives 8: 0,1,6,7,8,10,14,16); identity 13 (negctl). Suffices for the repaired labelling proof (needs <= 8 < 9). run_extra.sh now self-extracts npz; rerun all exit 0; a4b_npz removed again.
- [02:47] familybins.py (FLOAT): E1-family poses (2 slid +x up to 0.11124; 4/13 slid along u_B over A4's coupled ranges; 9 at E1) all inside a4b final bins at rho .005/.008/.01 (181 poses each, 0 missing).
- [02:50] e1check: + 2 tamper negctls (container U-1e-9 -> wall violation certified; square 7 shifted 1e-9 into 8 -> no separating line, certified); 558 checks 0 fail; final log refreshed.
- [02:52] lemma_float.py (FLOAT): A4 Lemma 5.1 (SHELF) falsification: min of y(M6) - 1/cos(phi2) over the hypothesis set = -2e-13 (case A), -3.9e-11 (case B, constraint tol 1e-10): tight, no violation.
- [02:52] ASSEMBLY REMARK: a4b's SLOT is stated for L <= U + 1e-4. A genuine packing with 0 < delta <= 1/125 and L - U <= 0.006741 delta has L <= U + 5.4e-5, so SLOT + chart theorem apply -> contradiction. Hence the side-growth form for GENUINE packings (a2: OFFEN) follows: L - U > 0.006741 delta (delta <= 1/125), > 0.006 delta (delta <= 1/100), given the human lemmas (A4 4.1, 5.1, SAT, labelling repair).
- [02:49] DELIVERED. Budget used ~67/120 min. Final MANIFEST sha256 bf75b5cadb5dc0b4bd82a569143ee3ef976cc1b45870c44b443c85313f54f114 (192 files, 34 external inputs).
