# STATE c1-blind-search (strand C)
Started 2026-09-25 22:35 CEST. Wall budget 150 min (deliver by ~01:05); campaign keeps running in background; HARD cap 50 CPU-h incl. calibration.

## Milestones
- C-M1 calibration: DONE 23:12 (calib/calibration.json, code/calib_summary.py).
- C-M2 campaign: LAUNCHED. Phase a (tag camp17, engine mix 50/50 v1/v2) 23:05/23:12-23:25: 222 chains, E1 20 (p=0.090 [0.059,0.135]),
  v1 5/115 (p=0.043, 273 CPU-s/E1), v2 15/107 (p=0.140 [0.087,0.218], 143 CPU-s/E1), Burns 21, 0 errors, 0 alerts.
  Phase b (tag camp17b, engine mix3 = 25% v1 / 75% v2, seedbase 2000000) since 23:25 on 4 workers (code/start_campaign.sh).
  23:26-23:43 worker 3 paused for code/pathpolish.py on phase-a path records (169 coarse-distinct outside E1/Burns +-2e-4,
  876 CPU-s booked): 124 new catalogue entries; 17 distinct basins < 4.70 found blind (E1, Burns, 4.6785748, 4.6789264,
  4.6801253, 4.6827164, 4.6830283, 4.6834838, 4.6838313, 4.6872360, 4.6881034, 4.6884374, 4.6884692, 4.6898573,
  4.6913365, 4.6924422, 4.6946104) - ALL already in the old catalogue (FLOAT, match 3e-7); none new, none < U.
  23:44 all workers restarted with per-L catalogue cap (50) + cheap status count.
  Test (logs/test_endphase.log): deep end-phase from 12 Burns endpoints -> 2 reach E1 (~70 CPU-s per conversion) - candidate v3, not deployed.

## Done
- Records (FLOAT, Ellsworth catalogue kingbird.myphotos.cc/packing/squares_in_squares.html):
  n=11 3.87708359002281; n=18 (7+sqrt7)/2=4.82287565553229; n=19 3+4sqrt2/3=4.88561808316412.
- Engine (code/): core.py numba octagon/SAT penetration energy + numba L-BFGS; engine.py v1 mbh_chain / v2 compress_chain /
  target_chain; polish.py SLSQP polish + descent filter + WL contact hash; admit.py exact admission; worker.py campaign worker.
- Calibration (FLOAT; p = fraction of independent chains reaching the record within 1e-6, n=17: within 1e-7 of U; Wilson 95%):
  v1: n=11 39/91 p=0.43 [0.33,0.53] 10 s/hit | n=18 24/35 0.69 [0.52,0.81] 20 s/hit | n=19 0/20 (5x5 grid trap) | n=17 E1 4/42 0.095 [0.04,0.22] 169 s/hit
  v2: n=11 30/35 0.86 [0.71,0.94] 11 s/hit | n=18 16/20 0.80 [0.58,0.92] 30 s/hit | n=19 9/22 0.41 [0.23,0.61] 70 s/hit
  campaign first 49 chains (mix): E1 4/49 (v1 1/28, v2 3/21), all hits from 'uniform' starts so far.
- Descent filter: 0 stalls found in 179 filtered endpoints (FLOAT; MBH's 800 failed hops at L-1e-5 already act as a filter).
- Exact: blind E1 hits admitted exactly at side U+3.67e-10 (calib/E1_blind_admission_certs.json), verdict ABOVE_U,
  independent exact octagon re-check True (VERIFIZIERT-EXAKT that these are genuine packings; says nothing below U).
- Alert path unit-tested with fake threshold (calib/alerttest_ALERT.md); two bugs found+fixed (wall rounding; Lcomp KeyError).

- Chain check (calib/chain_check_blind_basins.json, FLOAT): f(tau)=(3+3cos tau+2sin tau)/(cos tau+sin tau) at the dominant block
  tilt; among the 17 blind basins < 4.70 exactly E1 and Burns are chain-tight (L = f(tau)); L3 4.6785748 (+0.0102), M2 4.6789264
  (+0.0117) and all others are chain-slack by >= 0.01; Cantrell 4.6801253 has L < f(tau) (-0.032) -> cannot contain this oriented chain.
- Budget-stop unit test (monkeypatched cap): 0 chains, 'stopped: budget exhausted'.

## Snapshot 2026-09-26 00:10 (FLOAT)
- campaign chains 708 (phase a 222 + phase b 486): E1 84, p=0.119 [0.097,0.145], 143 CPU-s/E1;
  v2 69/465 p=0.148 [0.119,0.184] 132 s/E1; v1 15/243 p=0.062 [0.038,0.099] 194 s/E1; Burns 60 endpoints;
  EVERY endpoint < 4.70 is E1 (84) or Burns (60); the rest is the 4+1/sqrt2 family (4.7071068, many variants). 0 errors, 0 alerts.
- budget used 4.95 CPU-h (incl. calibration, tests, path polish); left 45.05 h -> expect ~1220 further E1 hits in ~9260 chains
  (phase-b rate 133 CPU-s/E1, 17.5 CPU-s/chain); total ~1300 E1 hits in ~10000 chains when the cap is reached.

## Monitor / control
- code/monitor.sh (status, live workers, ALERT check, per-engine/mode E1 rates); STATUS.md, BUDGET.md auto-refreshed per chain.
- catalogue.jsonl (distinct descent-stable minima L<4.75; dedup (L 1e-7, tilt multiset 0.1 deg, WL contact hash); caps: 5 variants per
  basin id, 50 per L value); runs/camp17*_w*_path.jsonl (MBH path points L<4.70, unpolished; batch: code/pathpolish.py);
  code/compare_catalogue.py (vs old biased catalogue); code/calib_summary.py -> calib/calibration.json; test logs in logs/.
- stop: touch C/STOP ; resume: rm C/STOP; code/start_campaign.sh

## Next (for the next session)
- let camp17b run to the 50 CPU-h cap (workers stop themselves); watch code/monitor.sh; any ALERT -> phase1/ALERT_CANDIDATE_BELOW_U.md + C/STOP.
- afterwards: code/pathpolish.py on runs/camp17b_w*_path.jsonl (+ --skipnear 4.6755301,4.6776483), code/compare_catalogue.py, code/manifest.py.
- engine v3 candidates (not deployed; engine code frozen during the campaign): v2-only; deep end-phase from Burns endpoints (logs/test_endphase.log: 2/12).
- n=19 axis-start still grid-trapped (0/6 in v2); n=28 calibration (5.82444461667405) not done.
