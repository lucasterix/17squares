<!-- Materialized by the Team A spawner from the worker's structured final output (wf_53dad7be-c5f). -->

# Result — rd-zone-2 (resumed in run 20260923-04)

Status: **partial**

## Report

REPORT (rd-zone-2, resumed in run 20260923-04; run-03 results unchanged in REPORT.txt / RD_ZONE2.md s.0-11). The harness refused the REPORT.md write, so this text is the report; the on-disk REPORT.md is an earlier progress log.

Claim TEAM-A-R04-RDZ2-ZB (candidate, claim_zb.json). Domain: every admissible packing of 17 closed unit squares in [0,L]^2 with L <= V=11689/2500. Interiors are disjoint and boundary contact is allowed. Tilts are unsigned, in [0,45] deg, sorted tau_1>=...>=tau_17, with closed conditions. k = #{tau > 1/64 rad}; s=3937/4000. Uses none of CM9, WP147, F15, RP3/RP4, MP6/MP7, STRUCT, RP4O1, FC1, BGA, C13-AREA, C14, H16-R3 or S1/S2/W+. Dependencies: RD_AREA Lemmas CH/Z/C/WB-A and Theorem WB (061367e; adversary SOUND, not master-accepted), and the run-03 certifier rdz_cert.py (Lemma IR, D4 reduction; unaudited).

1) Theorem ZB (PROVED, RD_ZONE2 s.12). Take certified bins giving Lam(y)=min{theta_b : a_b<y} <= m_W(t) for all t<=y. Let bound=0 up to 1/64 rad and (1-Lam)^+ above it, T_z=25/2 (admissible) and j=#{tau>T_z}. Then sum over m=1..min(k,9+j) of bound(tau_m) >= 1. Proof: nonzone squares have N_p>=1 almost everywhere. At most 9 zone squares plus the j exceptional ones satisfy sum(1-N_p)>=1. Integrate against W and use monotonicity. Orthant corollary checked exactly by r04/rdz4_profile.py.

2) Two new 12x12 D4 weights, certified exactly: WA has m>=451/500 on [0,9] (219,967 leaves), plus 20 tail bins to 22 deg. WB has m>=447/500 on [0,9.5], plus 14 tail bins to 20 deg.

3) Sixty orthants are excluded (r04/spec_ZB.json; PROFILE CHECK PASS). All of them lie outside the accepted CM9 cube, and 38 are not inside the run-03 cubes. Headline: tau_2<=9 => tau_1>10.5; tau_3<=9 => tau_1>9.75; tau_2<=9.5 => tau_1>9.9. For k=3..9 tilted squares with all but one <=9 deg, the remaining one exceeds 21/19/17/16/14/11.75/10.5 deg. This improves the COVERAGE_A2 staircases, e.g. for k=4: tau_1<=19 forces tau_2>9 (A1 had 6.0 at 18).

Controls (exact): E1 at V lies outside all 60 orthants, and S_W(E1)=15.099<=16 for both weights. The run-03 Z95 and K4 cubes are re-derived. Two negative controls are rejected. The certifier rejected one float-approved bin (WA [18,19] at 0.324); it was re-certified at 0.312.

Replays: second kernel for the run-03 top bins K7/K8/K4b: all AGREE, so every run-03 bin now has a two-kernel replay. New third exact kernel r04/rdz4_kernel3.py (1-D chord integration): every used run-04 bin AGREES except WA [8,9], which has only the primary kernel.

HEURISTIC: band period s gives nothing at 10 deg (best float value 0.886 < 8/9). Single weights stop near (11 ; 9^16). The C4 covering search found no witness for (12.5 ; 9^8). All-k cube stays 9.5 deg; milestones 10/11.05/11.18 (all-k) not reached. Disclosed: single runs up to 75 min (WA [8,9]); one read-only `git status`. G is unresolved; E1 is never excluded.

## Exact statements

- **ZB-THM** [PROVED] (All admissible packings, L<=V, closed squares, disjoint interiors, boundary contact allowed, unsigned tilts in [0,45] deg, closed tilt conditions): Theorem ZB: for a band weight W (s=3937/4000) with certified bins giving Lam(y)=min{theta_b: a_b<y} <= m_W(t) for all t<=y, admissible T_z=25/2, sorted tilts tau_m, k=#{tau>1/64 rad}, j=#{tau>T_z}: every packing with L<=V and tau_1 in the certified range satisfies sum_{m=1}^{min(k,9+j)} bound(tau_m) >= 1 (bound=0 at tilts <=1/64 rad, (1-Lam)^+ otherwise). Orthant (y_1>=..>=y_n; tail) is empty if sum_{m<=9+j*} bound(y_m)<1.
  Replay: -
- **ZB-1EXC-9** [COMPUTED_RIGOROUS] (All admissible packings, L<=V): No admissible packing with L<=V has tau_2<=9 deg and tau_1<=10.5 deg (orthant (21/2; 9^16), weight WA, deficit sum 0.994).
  Replay: cd teams/team-a/runs/20260923-03/rd-zone-2/r04 && PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 rdz4_profile.py spec_ZB.json
- **ZB-2EXC-9** [COMPUTED_RIGOROUS] (All admissible packings, L<=V): No admissible packing with L<=V has tau_3<=9 and tau_1<=9.75 deg (orthant (39/4,39/4; 9^15), WA, 0.974).
  Replay: cd teams/team-a/runs/20260923-03/rd-zone-2/r04 && PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 rdz4_profile.py spec_ZB.json
- **ZB-1EXC-9.5** [COMPUTED_RIGOROUS] (All admissible packings, L<=V): No admissible packing with L<=V has tau_2<=9.5 and tau_1<=9.9 deg (orthant (99/10; (19/2)^16), WB, 0.995).
  Replay: cd teams/team-a/runs/20260923-03/rd-zone-2/r04 && PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 rdz4_profile.py spec_ZB.json
- **ZB-KTABLE** [COMPUTED_RIGOROUS] (All admissible packings, L<=V): 60 orthants (y^e ; x^(k-e) ; (1/64 rad)^(17-k)) and (y^e ; x^(17-e)) are empty for x in {9, 9.5, 10, 10.5, 11, 12}, k=3..9 or any, e=1..3; e.g. x=9, e=1: y=21,19,17,16,14,11.75,10.5 for k=3..9. 38 of them are not contained in the run-03 cubes; all contain profiles with tau_1>9.026 deg (outside the CM9 cube).
  Replay: cd teams/team-a/runs/20260923-03/rd-zone-2/r04 && ./final_checks_r04.sh
- **KERNEL-REPLAYS** [COMPUTED_RIGOROUS] (Certificate files): Second kernel: run-03 top bins K7_top, K8_top and K4b_top AGREE, so every run-03 certificate bin is now two-kernel replayed. Third kernel: every bin used in spec_curves.json AGREES (leaf hash) except WA [8,9].
  Replay: cd teams/team-a/runs/20260923-03/rd-zone-2 && ./r04/run_kernel2d.sh && ./r04/run_kernel3_P1.sh && ./r04/run_kernel3_P3.sh && ./r04/run_kernel3_P4.sh
- **LIMITS** [HEURISTIC] (Float discovery): The float plain count at 10 deg stays below 8/9 for s in [0.97, 0.989] (best 0.886, m=16). Single 12x12 weights stop near (11 ; 9^16). No C4 covering witness was found for (12.5 ; 9^8).
  Replay: -

## Remaining gap

The all-k cube is still 9.5 deg. The 10 / 11.05 / 11.18 all-k milestones need an exact infeasibility certificate for the pointwise covering problem (PW), or pairwise disjointness of the zone squares; neither exists. The orthants are restricted-profile exclusions and do not cover the large-angle class that contains E1. G is unresolved, and the interval stays 147/32 <= s_17 <= U.

## Adversary should attack

1. Replay WA [8,9] (201,051 leaves) with an independent kernel; it is the only bin checked by the primary kernel alone. 2. Theorem ZB: adding the exceptional squares E (tilt > T_z) to the deficit sum, the reduction to the min(k,9+j) largest terms, and nonzone squares of tilt <= T_z being handled by Lemmas C/Z' at their own tilt. 3. Lam uses a strict inequality (a_b < y). Also check the drop_bins handling and the symbolic 1/64rad tail in rdz4_profile.py. 4. Run-03 foundations: Lemma IR, the D4/rotation reduction and the outward tangent bounds of rdz_cert.py. 5. The 1-D chord integration in rdz4_kernel3.py (kink set, envelope classification).
