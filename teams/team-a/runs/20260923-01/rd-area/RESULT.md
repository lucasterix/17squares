<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_ada48bba-bae). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — rd-area

## Summary

WORKER rd-area (Team A, run 20260923-01, wave 5). Inputs at 7bac6d4. Full report: REPORT.txt. Full proofs: RD_AREA.txt. The harness refused .md writes, so both are plain text. All claims are candidates; none is independently audited.

MAIN RESULT. Regime R-D is EMPTY. No admissible packing of 17 unit squares in [0,L]^2 with L <= V = 11689/2500 has all unsigned tilts <= 8.28 deg. The extension RD-EXT raises this to 9 deg, so every packing at L <= V has a tilt > 9 deg. This result uses none of RP3/RP4 (Team-A audited, not master-accepted), MP6/MP7, STRUCT, RP4O1, FC1 or BGA. It supersedes FC1's 7.45 deg. Every count rule with beta <= 8.28 (FF1, RP3, RP4, O1, MP6, MP7) is now implied.

MECHANISM (the joint certificate of task 2 combines area, chords and packing geometry):
(1) Theorem WB. For any band weight W >= 0 (s-periodic, supported on the band grid, unit integral per period), the 17 squares have total W-integral <= 16.
(2) Lemma Z. A square whose centre coordinate (mod s) lies outside (l/2-h, s-l/2), with l = w - s(w^2-1), has chords >= s across a whole band column. Hence its W-integral is >= 1, for every such W.
(3) Lemma C. The walls keep centres out of the outer zone cells, because g(w) >= s for w <= w* (about 12.7 deg).
(4) Theorem ZC. The nine interior zone cells have diameter < 1. Centres of disjoint squares are >= 1 apart, so at most 9 squares have a deficit. Hence 16 >= 17 - 9(1-theta), and a weight with m_W > 8/9 on [0,T] excludes all tilts <= T.
The certificate: an explicit rational 8x8 D4-symmetric weight has m_W >= 9005/10000 on [0, 8.28] deg. This is exact branch and bound with rational inner rectangles and a symmetry reduction: 3 bins, 15,166 leaves. A 10x10 weight gives 8895/10000 on [0, 9] deg: 4 bins, 19,320 leaves. rd_zone.py reports ZONE THEOREM CHECK PASS for both.

TASK 1. rd_map.py (from BGA/BGA-CURVE, Team-A audited, not master-accepted): before this result, R-D had min k = 10/9/8/7 by tau_1 band. All 45 L0-L2 count rules are implied by BGA inside R-D; the tightest is MP7b at 0.914. The uniform weight with Theorem ZC alone gives 7.5 deg.

TASKS 3-4. The weight was optimised only for the named sub-domain; the float frontier is about 9.1-9.2 deg.
Controls:
- An independent chord-integration area routine agrees exactly with the kernel.
- A second-kernel rerun of one bin gives the identical leaf hash.
- All three main bins, and T90_c/T90_d, give identical leaf hashes on replay.
- E1 at V (exact): budget 15.06 <= 16.
- The 4x4 axis grid has budget exactly 16.
- An actual 16-square packing with all tilts at 8.279 deg fits, with every square at exactly 1 and total exactly 16.
- The FC1 20-box relaxation witness has overlapping squares and budget 16.29 > 16.
- The negative control fails at theta 0.912 and passes at 0.9005.

HEURISTIC negatives: FC1 chain pins add <= 0.01. Before the zone count, the weights alone gave only k >= 11-14.

## Status: theorem

### TEAM-A-R03-RD-ZONE — PROVED

Theorem WB: for every band weight W (measurable, >=0, s-periodic in x and y, zero off the band grid, unit period integral) and every packing at L<=V, sum_i I_W(Q_i) <= 16. Lemma Z: a unit square of width w<=w*=(1+sqrt(1-s^2))/s whose centre coordinate mod s lies outside (l/2-h, s-l/2), l=w-s(w^2-1), has I_W>=1. Lemma C: such squares in [0,V]^2 cannot have a centre coordinate in a zone cell of index outside {1,2,3}. Theorem ZC: if w(T)<=w*, 2 sigma_T^2<1 (sigma_T=s+h-l_s(w(T))) and m_W(t)>=theta on [0,T], then a packing at L<=V with all unsigned tilts <=T forces theta<=8/9.

Domain: All admissible packings of 17 closed unit squares in [0,L]^2, L<=V=11689/2500; disjoint interiors, boundary contact allowed; unsigned tilts in [0,45] deg; open chords; s=3937/4000, d=V-4s, h=s-d.

Replay: `cd teams/team-a/runs/20260923-01/rd-area && PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 rd_zone.py 8.28 weights/W_T8.28.json certs/T828_lo.json certs/T828_mid.json certs/T828_hi.json`

### TEAM-A-R03-RD-EMPTY — COMPUTED_RIGOROUS

No admissible packing with L<=V has all unsigned tilts <= 8.28 deg; regime R-D (k>=5, beta_FC1<theta_max<=8.28) is empty at every level.

Domain: L<=V; all unsigned tilts in [0,8.28] deg (closed); no restriction on counts, positions or signs.

Replay: `cd teams/team-a/runs/20260923-01/rd-area && PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 rd_run.py jobs_rdempty.txt 3 (after moving certs/T828_*.json away) && PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 rd_zone.py 8.28 weights/W_T8.28.json certs/T828_lo.json certs/T828_mid.json certs/T828_hi.json`

### TEAM-A-R03-RD-EXT — COMPUTED_RIGOROUS

No admissible packing with L<=V has all unsigned tilts <= 9 deg (8.8 deg certified separately); every packing at L<=V has a tilt > 9 deg.

Domain: L<=V; all unsigned tilts in [0,9] deg; 10x10 D4 weight, theta=8895/10000.

Replay: `cd teams/team-a/runs/20260923-01/rd-area && PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 rd_zone.py 9 weights/W10_T9.0.json certs/T90_a.json certs/T90_b.json certs/T90_c.json certs/T90_d.json`

### TEAM-A-R03-RD-MAP — CONDITIONAL

Inside R-D every L0-L2 count rule (45 rules, including FF1, RP3, RP4, MP6, MP7 and O1) is implied by the BGA budget with the BGA-CURVE bins. BGA gives k>=10/9/8/7 for tau_1 in (beta_FC1,7.5]/(7.5,7.75]/(7.75,8.25]/(8.25,8.28]. Corollary ZC-UNIF: the uniform weight plus Theorem ZC excludes all tilts <=7.5 deg.

Domain: L<=V; R-D as in COVERAGE_A.md.

Replay: `cd teams/team-a/runs/20260923-01/rd-area && PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 rd_map.py`

### ZONE-FRONTIER — HEURISTIC

With D4-symmetric 8x8 and 10x10 weights, the plain zone count (m_W>8/9) stops near 9.1-9.2 deg (float optimum 0.887 at 9.3 deg).

Domain: float discovery only

Replay: `PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 flt_wopt.py 10 3,5,6,7,8,8.5,9,9.3 8 out.json`

### CHAIN-PIN-NEGATIVE — HEURISTIC

FC1 chain pinning adds <=0.01 per pinned square to the weighted band minimum; joint weight optimisation with the pins did not buy k>=12 at 8.28.

Domain: float discovery only

Replay: `PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 flt_wopt_pin.py 8 8.28 12 6`

### Witness C5 tilted 4x4 block

An actual exact 16-square packing in [0,V]^2 with every tilt equal to 8.27900 deg (rational rotation (5816099,846300)/5877349). Every square has I_W* exactly 1, the total is exactly 16, and no centre lies in a zone. RD-EMPTY is therefore about the 17th square and is not vacuous.

### Witness E1 at V (Team B exact rational, 49d4f23)

An actual packing with theta_max about 39.8 deg, outside every exclusion. Rotations are exactly unit, containment and disjointness hold exactly, and the budget is 15.058 (uniform) and 15.064 (W*), both <= 16.

### Witness FC1 20-box relaxation witness

A relaxation, not a packing: 31 pairs of its actual squares overlap, and every 17 of its 20 squares have budget >= 16.29 > 16.

### Witness Negative control and second kernel

The certifier fails at theta 0.912, above the true minimum, and passes at 0.9005. An independent chord-integration exact kernel reproduces the identical leaf hash, and replays are deterministic.

## Remaining gap

G is unresolved. RD-EMPTY/RD-EXT remove every packing with theta_max <= 9 deg. The regimes still open are R-A (k=2, F<=D), R-B and R-C, and R-E. For R-B and R-C, theta_max > 11.18 comes from the C13-AREA candidates, which are not master-accepted. R-E (k>=5, theta_max > 9) contains E1 at U < V. Going past about 9.2 deg with this method needs a refined zone count, for example over pairs of adjacent zone cells; it was not built. An FC1-style companion bound (tau_2 <= 8.28 forces a large tau_1) is proposed but not certified. Every claim needs a non-author adversary and master review. The certificates were replayed only by the producer, although the replay used two exact kernels.

## Adversary should attack

Attack these points, in this order:
1. Lemma Z (RD_AREA.txt Sec. 3): the mod-s bookkeeping of which band column lies within l/2 of the centre; the use of y-periodicity on chords of length >= s; that W vanishes on gaps, so a band column times one period has integral exactly 1; and the hypothesis l >= 2h.
2. Lemma C: g(w) = w - s(w^2-1)/2 >= s on [1, w(T)], and the open/closed conventions at the walls.
3. Theorem ZC: nestedness of Z(t) inside Z(T); that a deficit square's centre lies in one of the nine interior cells; at most one centre per cell (cell diameter sigma*sqrt2 < 1, inscribed discs); and the final inequality.
4. Theorem WB: the total 16.
5. Certificate soundness in rd_kernel.py and rd_cert.py:
   - Lemma IR, i.e. rotation erosion lam = 1/(1+TD) plus box erosion r(c+sn);
   - the D4/90-degree rotation reduction to orientation +t with centres in o+[0,s/2]^2;
   - the outward tangent bounds;
   - bin coverage of [0,8.28] and [0,9];
   - exact clipping.
6. Try to construct any 17-packing at L <= V with all tilts <= 9 deg, or a counterexample to Lemma Z with an arbitrary non-symmetric weight.
7. Confirm that no RP/MP/FC1/BGA result is imported by rd_zone.py.
Replay with your own kernel.

## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/rd-area/REPORT.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/rd-area/RD_AREA.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/rd-area/rd_kernel.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/rd-area/rd_cert.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/rd-area/rd_run.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/rd-area/rd_zone.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/rd-area/rd_map.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/rd-area/rd_controls.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/rd-area/rd_negctl.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/rd-area/rd_second_kernel.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/rd-area/rd_coverage_update.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/rd-area/rd_coverage_update.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/rd-area/rd_map.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/rd-area/rd_controls.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/rd-area/rd_negctl.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/rd-area/claim_rd_zone.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/rd-area/claim_rd_empty.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/rd-area/claim_rd_ext.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/rd-area/claim_rd_map.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/rd-area/weights/
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/rd-area/certs/
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/rd-area/jobs_rdempty.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/rd-area/jobs_t90.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/rd-area/jobs_ext88.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/rd-area/flt_wopt.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/rd-area/flt_zone_test.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/rd-area/flt_check_weight.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/rd-area/flt_pin.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/rd-area/flt_wopt_pin.py
