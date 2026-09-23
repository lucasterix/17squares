<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_ada48bba-bae). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — xaudit:rd-area

## Summary

Claim or experiment -- xaudit-rd-area: non-author adversary of worker rd-area (Team A, run 20260923-01)
(Plain text. The harness refuses .md report writes for this worker. The full text is in REPORT.txt.)

- Claims audited: TEAM-A-R03-RD-ZONE, TEAM-A-R03-RD-EMPTY, TEAM-A-R03-RD-EXT, TEAM-A-R03-RD-MAP.
- Producer input: working-tree files in ../rd-area/. No producer commit exists yet, so the spawner must pin one. Weight files: W_T8.28.json sha256 5d5fa46c...e355, W10_T9.0.json 6dec5ac8...a197.
- Status: audit complete. There is no load-bearing gap. I raise two non-load-bearing objections, each with an exact repair.
- Domain: all admissible packings of 17 closed unit squares in [0,L]^2 with L <= V = 11689/2500. Interiors are disjoint, boundary contact is allowed, unsigned tilts lie in [0,45] deg and chords are open. Constants: s = 3937/4000, d = 3693/5000, h = 4913/20000.
- Dependencies:
  * RD-ZONE, RD-EMPTY and RD-EXT use nothing outside rd-area. rd_kernel, rd_cert, rd_run and rd_zone import only each other and the standard library; I checked this with grep.
  * RD-MAP uses BGA and BGA-CURVE. Both are Team-A audited SOUND but NOT master-accepted. The input hashes match the ones pinned in rd_map.py.
  * None of the claims uses RP3/RP4, MP6/MP7, STRUCT or RP4O1.

VERDICTS
- RD-ZONE: SOUND.
- RD-EMPTY: SOUND. I re-certified it independently.
- RD-EXT: SOUND. I re-certified it independently at 9 deg, which implies the 8.8 deg statement.
- RD-MAP: SOUND as a CONDITIONAL statement.

RE-DERIVATION (my own)
- WB: squares with disjoint interiors inside [0,V]^2 and W >= 0 give a total of at most 16. The 16 band cells inside [0,V]^2 each carry integral 1; the other cells meet the square only on lines.
- CH: the chord is >= H exactly when |u| <= l_H/2, because 2 sin t cos t = w^2-1.
- Z: write c_x = ks+u. The band column k lies within l/2 of the centre when u is in [s-l/2, d+l/2]; column k-1 does when u is in [0, l/2-h]. When l >= 2h this set is exactly the complement of the zone. Chords of length >= s, y-periodicity, W >= 0 and Fubini then give I_W >= 1. The hypothesis l >= 2h holds on all of w <= w*: exactly, w* < 1.1957 and l_s(1.1957) = 0.7728 > 2h.
- C: both wall inequalities reduce to g(w) >= s. g is concave, so it is enough to check both ends of [1, w(T)].
- ZC: apply Lemma Z and Lemma C with each square's OWN tilt. Its zone cell then lies inside the corresponding Z(T) cell. Each cell has diameter < 1 and centres are >= 1 apart, so |D| <= 9 and 16 >= 17-9(1-theta).
- The producer's Lemma IR, D4 reduction, tangent bounds, bin coverage and clipping are all correct. I checked all 16 stored m1/m2 values exactly against my own pi/sin/cos brackets.

INDEPENDENT REPLAY (own code; the producer's code is not imported)
- Kernel: an exact Green's-theorem integral, checked equal to a brute-force clipping exactly. The inner square is also my own: midpoint tangent (not Pythagorean) and rational bounds on 1/sqrt(1+T0^2).
- Everything else is also mine: tangent-space bins, Machin/series bounds, subdivision.
- W_T8.28 at theta 9005/10000 on [0, tan_upper(8.28)]: 11 jobs PASS, 16,034 exact leaves, worst leaf 0.9005002.
- W10_T9.0 at theta 8895/10000 on [0, tan_upper(9)]: 15 jobs PASS, 22,389 leaves, worst leaf 0.8895011.
- Uniform weight at 8895/10000 on [0, 7.5 deg]: 8,092 leaves PASS. This makes ZC-UNIF independent of BGA-CURVE.
- xa_zone.py prints ALL PASS. A fresh re-run gives identical leaf hashes for all 26 jobs.

ADVERSARIAL CHECKS
- Exact Lemma Z counterexample search: 360 squares, non-symmetric weights (including single hot sub-cell, column and row), centres outside the zone including the exact endpoints. Every I_W >= 1; no counterexample. Inside the zone, 78 of 360 squares have a deficit, so the lemma is not vacuous.
- Symmetry reduction: exact equality holds for both certified weights. A non-D4 control weight breaks equality in 16 of 25 cases, so the test can detect asymmetry.
- E1 at V (git show 49d4f23): exact checks pass. theta_max is 39.805 deg, so E1 lies outside every exclusion. Budgets are 15.058 (uniform), 15.064 (W_T8.28) and 15.072 (W10_T9.0), all <= 16.
- The producer's C5 witness, rebuilt: 16 squares at 8.279 deg fit in [0,V]^2, each with I_W == 1 exactly. So RD-EMPTY is about the 17th square and is not vacuous.
- Sharpness: exact squares give I_W = 0.908392 at 8.28 deg (W_T8.28) and 0.896322 at 9 deg (W10_T9.0).
- Negative controls: my branch and bound FAILs at theta 0.912 and at theta 0.9, as it must.
- HEURISTIC construction attempt (17 squares, tilts <= 9 deg, L = V): minimum overlap penalty 1.97e-2 over 6 restarts. The 16-square positive control reaches 0. This proves nothing either way.
- Disclosure: I ran the producer's rd_zone.py and rd_run.py only on a scratch copy, for information. The rerun of T828_lo reproduces its stored hash.

OBJECTIONS (each with an exact repair)
- O1: Theorem ZC's phrase 'By Lemma C ... in one of the nine C_kl' holds only in the order own-tilt Lemma C, then nesting. Applied directly to Z(T) cells it fails. Exact case: a tilt-0 square at c_x = 13/25 is contained, and 13/25 lies in the k=0 cell (0.18088, 0.55772) of Z(8.28). That square is not a deficit square, because 13/25 is outside its own zone (0.2544, 0.4843). Repair: state the order explicitly.
- O2: rd_map.json's merged row (7.75, 8.25] reports Dbar(8) = 0.128565 instead of Dbar(8.25) = 0.142199. k >= 8 is unchanged. Repair: report Dbar(hi).

REMAINING GAP
If master accepts these claims, every packing at L <= V has a tilt > 9 deg. G remains unresolved: R-A, R-B, R-C and R-E remain with theta_max > 9, and E1 lies in R-E. RD-MAP's rule-implication part stays conditional on BGA and BGA-CURVE.

Replay (from teams/team-a/runs/20260923-01/xaudit-rd-area; PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3):
- xa_bb.py xa_jobs.txt 7 out, then xa_zone.py
- xa_bb.py xa_jobs_unif.txt 3 out, then xa_map.py
- xa_exact_tests.py; xa_controls.py; xa_negctl.py; xa_tanbounds.py
- xa_bb.py xa_jobs_neg.txt 2 out_neg
- xa_bb.py xa_jobs.txt 6 out_replay, then xa_determinism.py

### TEAM-A-R03-RD-ZONE — SOUND

I re-derived WB, CH, Z, C and ZC from the definitions.
- WB: the total is 16 because only the band cells i,j = 0..3 lie inside [0,V]^2; cells -1 and 4 meet it only on lines.
- Z: the mod-s bookkeeping is exact (column k for u in [s-l/2, d+l/2], column k-1 for u in [0, l/2-h], column k+1 impossible). It uses chords of length >= s, y-periodicity, W >= 0 and Fubini. The hypothesis l >= 2h holds for all w <= w*, checked exactly (w* < 1.1957, l_s(1.1957) = 0.7728 > 2h).
- C: both walls reduce to g(w) >= s, and g is concave, so the two endpoint checks suffice.
- ZC: nesting holds because l decreases in t. Cells have diameter < 1 and inscribed discs keep centres >= 1 apart, so at most 9 deficit squares.
- Exact tests: 360 squares with arbitrary non-symmetric weights and centres outside the zone, including the exact endpoints, all give I_W >= 1. Inside the zone, deficits exist.

Repair / gap: Wording only (O1). The ZC proof must apply Lemma C with each square's own width and nest afterwards. The wall exclusion applied directly to Z(T) cells is false. Exact case: a tilt-0 square at c_x = 13/25 is contained, and 13/25 lies in the k=0 cell (0.18088, 0.55772) of Z(8.28). It is not a deficit square, because 13/25 is outside its own zone (0.2544, 0.4843). Repair: state the order explicitly. The proof is otherwise unchanged.

### TEAM-A-R03-RD-EMPTY — SOUND

Independent re-certification with my own exact kernel and branch and bound (no producer code imported):
- Kernel: Green's-theorem integral, equal exactly to brute-force clipping. The inner square uses the midpoint tangent (not Pythagorean) with rational bounds on 1/sqrt(1+T0^2), with my own proof.
- Bins, trig and pi bounds are my own; tangent bins cover [0, tan_upper(8.28)].
- W_T8.28 at theta 9005/10000: 11 jobs PASS, 16,034 exact leaves, worst leaf 0.9005002.
- Zone constants (exact): 2 sigma^2 = 0.2840 < 1, g = 0.99332 >= s, theta > 8/9.
- Symmetry reduction: exact equality, with a non-D4 control that detects asymmetry.
- The producer's stored tangent bounds are outward.
- A fresh re-run gives identical hashes.
- Negative control at 0.912 FAILs. An exact square has I_W = 0.908392 at 8.28 deg.
- E1 at V has theta_max 39.805 deg, outside the exclusion; its budgets are <= 16.
- The C5 witness (16 squares at 8.279 deg, each I_W == 1) shows the claim is about the 17th square.

Repair / gap: None needed.

### TEAM-A-R03-RD-EXT — SOUND

Independent re-certification of W10_T9.0 at theta 8895/10000 on [0, tan_upper(9)] with my own kernel:
- 15 jobs PASS, 22,389 exact leaves, worst leaf 0.8895011.
- Zone constants at 9 deg (exact): 2 sigma^2 = 0.3041 < 1, g = 0.99205 >= s, theta > 8/9.
- A fresh re-run gives identical hashes.
- Negative control at 0.9 FAILs. An exact square has I_W = 0.896322 at 9 deg.
- The 8.8 deg statement follows from the 9 deg one.
- E1 (theta_max 39.805 deg) is not excluded.
- HEURISTIC search found no 17-packing with all tilts <= 9 deg (penalty 1.97e-2; the 16-square control reaches 0).

Repair / gap: None needed.

### TEAM-A-R03-RD-MAP — SOUND

SOUND as a CONDITIONAL statement on BGA and BGA-CURVE (Team-A audited SOUND, not master-accepted). I replayed it with my own code from the hash-pinned bga_bins.txt and coverage.json.
- Minimum k is 10/9/8/7, reproduced.
- 45 rules meet R-D and all are implied (worst sum: MP7b, 0.9139).
- beta_LO <= beta_FC1 checked exactly.
- ZC-UNIF from the bins is reproduced (theta 0.897093).
- My own uniform-weight branch and bound (8,092 leaves, theta 8895/10000 on [0, 7.5 deg]) certifies ZC-UNIF without BGA-CURVE; it still depends on RD-ZONE.
- The FC1 companion rows in rd_map.py are not part of the claim and were not re-derived.

Repair / gap: Cosmetic (O2). rd_map.json's merged row (7.75, 8.25] reports Dbar = 0.128565, which is Dbar(8), instead of the slice supremum Dbar(8.25) = 0.142199. k >= 8 is unaffected (1/0.142199 = 7.03). Repair: report Dbar(hi). Strengthening: my own uniform-weight certificate removes the BGA-CURVE dependency of ZC-UNIF.

## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-rd-area/REPORT.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-rd-area/xa_kernel.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-rd-area/xa_bb.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-rd-area/xa_zone.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-rd-area/xa_zone.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-rd-area/xa_exact_tests.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-rd-area/xa_exact_tests.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-rd-area/xa_controls.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-rd-area/xa_controls.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-rd-area/xa_map.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-rd-area/xa_map.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-rd-area/xa_negctl.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-rd-area/xa_negctl.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-rd-area/xa_tanbounds.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-rd-area/xa_determinism.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-rd-area/xa_jobs.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-rd-area/xa_jobs_unif.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-rd-area/xa_jobs_neg.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-rd-area/weights/uniform_m1.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-rd-area/out/
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-rd-area/out_replay/
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-rd-area/out_neg/
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-rd-area/flt_pack_search.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-rd-area/flt_pack_search_N17.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-rd-area/flt_pack_search_N16.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-rd-area/xa_bb_run.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-rd-area/xa_bb_replay.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-rd-area/xa_bb_unif.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-rd-area/xa_bb_neg.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-rd-area/flt_pack_search_17.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-rd-area/flt_pack_search_16.log
