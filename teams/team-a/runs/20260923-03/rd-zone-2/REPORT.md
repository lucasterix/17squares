# Claim or experiment — rd-zone-2 (area/zone route past 9 degrees), resumed in run 20260923-04

Status: IN PROGRESS (run-04 continuation; the run-03 results are in REPORT.txt and RD_ZONE2.md and
are unchanged). This file is updated after each run-04 result. Run-04 work lives in `r04/`.

Run-04 objective (master update): every new statement must add an explicit domain OUTSIDE the
accepted CM9 cube (all unsigned tilts <= 9 deg). Z95 (all tilts <= 9.5) and K3-K8 already do.

Run-04 steps:
1. finish the second-kernel replays that the interruption left open (K4b_top, K7_top, K8_top);
2. band period s as a free parameter (float sweep, HEURISTIC);
3. profile form of the zone count (sum of the nine largest deficits) + certified deficit curves.

## Progress log (run 04)

- 2026-09-24 ~00:40: second kernel (rdz_kernel2.py) replayed K7_top [19/2, 10]: PASS, 4684 leaves,
  hash 0317cbe04ad73810 = stored: AGREE (r04/kernel2d.log). K8_top and K4b_top running.
- Band period s (HEURISTIC, r04/disc/sweep_*.log): float plain-count value at T = 10 deg:
  m=10: s=0.97 0.795, 0.98 0.842, 0.98425 0.855, 0.9865 0.873, 0.989 0.877; m=12: 0.98425 0.880,
  0.989 0.881; m=16: 0.989 0.886. All < 8/9 = 0.8889: changing s does not bring the plain count to
  10 deg. Not pursued further.
- Theorem ZB (profile form of the zone count, with a bounded number j of squares above T_z) PROVED:
  RD_ZONE2.md Section 12; exact orthant checker r04/rdz4_profile.py (regression: re-derives the Z95
  and K4 cubes from the stored certificates; negative control k = 5 fails as it must).
- Float LP designer found that the run-03 oracle (flt_wopt2 best responses) can miss dips by ~0.01
  (a mixed weight claimed 0.908 at 9 deg had true float minimum 0.8975); a full-quadrant oracle
  (r04/disc/mixlp2.py, mixlp3.py) is used from now on. Float values are HEURISTIC; only exact
  certificates count.
- 2026-09-24 ~01:50: second kernel replayed K8_top [37/4, 39/4] (6707 leaves, hash 48fd5c8988ffb420) and
  K4b_top [11, 12] (1424, a85db86cf13825e5), [12, 25/2] (8925, 666132a0f375c785): all AGREE. With
  run 03's kernel2*.log, EVERY bin of every run-03 certificate (Z95, K4-K8, weighted k=3) is now
  replayed with identical status, leaf count and leaf hash by the second exact area routine.
- Weight A (r04/weights/WA_9x8_105.json, 12x12 D4, designed for the orthant (10.5 ; 9^16)):
  13 tail bins on [9, 20] certified (r04/certs/WA_tail.json, all PASS); plateau [0, 9] at
  theta = 451/500 in progress.
