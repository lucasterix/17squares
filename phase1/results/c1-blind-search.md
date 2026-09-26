# Result: c1-blind-search

## label
c1-blind-search

## dir
/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C

## milestones
- {"name": "C-M1 calibration", "reached": true, "detail": "Done 23:12 (calib/calibration.json, produced by code/calib_summary.py). Records come from Ellsworth's catalogue: n=11 3.87708359002281, n=18 (7+sqrt7)/2, n=19 3+4sqrt2/3. Results: v1 p11=0.43, p18=0.69, p19=0/20 (grid trap); v2 p11=0.86, p18=0.80, p19=0.41. For n=17, v1 calibration gave E1 in 4/42 chains; the campaign gives p17=84/708=0.119, at 143 CPU-s per hit."}
- {"name": "C-M2 campaign launched", "reached": true, "detail": "Four workers, nohup + nice +10, thread limits. Phase a (tag camp17, 50/50 v1/v2) ran 23:05-23:25. Phase b (tag camp17b, 25% v1 / 75% v2, seedbase 2000000) has run since 23:25 via code/start_campaign.sh. Seeded, resumable, append-only JSONL. The workers stop themselves at 50 CPU-h total (BUDGET.md), on the file C/STOP, or on an ALERT. At 00:10: 4.96 CPU-h used, 0 alerts, 0 errors."}

## claims
- {"claim": "An E1-blind search rediscovers E1 at a measurable rate. In the campaign 84 of 708 blind chains end within 1e-7 of U after polishing: p17 = 0.119 [0.097, 0.145] (Wilson 95%), 143 CPU-s per hit. Engine v2: 69/465 = 0.148 [0.119, 0.184], 132 s per hit. Engine v1: 15/243 = 0.062 [0.038, 0.099], 194 s per hit. The v1 calibration alone gave 4/42.", "status": "FLOAT", "evidence": "The start is random or structured-but-E1-agnostic. There are no E1 coordinates or angles in core.py or engine.py (checked by grep); U is used only for hit measurement and the alert. Tilt multiset of the hits: 6 x 39.805 deg, 1 x 36.6238 deg, 9-10 axis-parallel squares plus rattler variants.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C/runs/camp17_w0.jsonl", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C/runs/camp17b_w0.jsonl", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C/calib/calibration.json", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C/code/engine.py"]}
- {"claim": "The worry that p17 is tiny or unknown (the old E1-blind MBH found 0 hits in about 800 local optimisations) is refuted for this engine: E1 is reached in about 12% of blind chains.", "status": "WIDERLEGT", "evidence": "84 blind hits, plus 2 in the first test and 4 in calibration. The blind hits are also exactly admitted as genuine packings (see the next claim). This refutes only the inference that blind reachability is tiny; the old engine's 0/800 observation stands as a fact about that engine.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C/STATUS.md"]}
- {"claim": "The blind-found E1 configurations are genuine packings of 17 closed unit squares in a square of side L_exact = U + 3.67e-10, with exact verdict ABOVE_U (as it must be; this says nothing below U).", "status": "VERIFIZIERT-EXAKT", "evidence": "Procedure: dilate by 1e-10, rationalise tau = tan(t/2) (reduced mod pi/2, an exact symmetry of the square) and the centres (denominator 1e12), then run the exact Fraction separating-axis test on the vertex projections. An independent exact octagon criterion 1/2 + (|cosD|+|sinD|)/2 - max|a.d| <= 0 plus exact containment gives the same result. Negative control: the same configuration compressed by 1e-4 is rejected. Two calibration hits and two campaign hits (seeds 1000016, 1000048) were admitted. The U interval is taken from the repo tex (60 digits).", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C/calib/E1_blind_admission_certs.json", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C/code/admit.py"]}
- {"claim": "Calibration of the engine on known records (p = fraction of independent chains reaching the record within 1e-6). v1: n=11 39/91 = 0.43 [0.33, 0.53], 10 CPU-s per hit; n=18 24/35 = 0.69 [0.52, 0.81], 20 s per hit; n=19 0/20 (trapped in the 5x5 grid). v2: n=11 30/35 = 0.86 [0.71, 0.94], 11 s per hit; n=18 16/20 = 0.80 [0.58, 0.92], 30 s per hit; n=19 9/22 = 0.41 [0.23, 0.61], 70 s per hit.", "status": "FLOAT", "evidence": "The raw runs are in runs/cal*.jsonl. The hit value is the SLSQP-polished L. The v2 axis start for n=19 is still grid-trapped (0/6).", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C/calib/calibration.json", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C/code/calib_summary.py"]}
- {"claim": "No float-feasible configuration with side < U - 1e-9 appeared in any run: 708 campaign chains, 285 calibration/test chains and 169 polished path records. No ALERT file was written.", "status": "FLOAT", "evidence": "The strict rule-8 check (dilation 1e-9 plus an explicit 1e-12 wall margin, float SAT) runs on every squeezed and every polished endpoint. The squeeze_below_U_false_alarm count is 0. This is search evidence only.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C/code/worker.py", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C/STATUS.md"]}
- {"claim": "The alert and budget paths work. With a fake threshold U' = 4.7072, a worker writes the ALERT file (to a test path), runs the exact admission (verdict ABOVE_U against the true U) and stops on the STOP file. With a monkeypatched cap it runs 0 chains and ends in 'stopped: budget exhausted'.", "status": "VERIFIZIERT-EXAKT", "evidence": "These are deterministic software unit tests (code/test_alertpath.sh; budget test inline). The negative control is the pre-fix run (calib/alerttest2_ALERT_before_fix.md), where float rounding at the walls (-2.2e-16) had hidden two candidates. Fixed by strict_float_feasible.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C/calib/alerttest_ALERT.md", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C/code/test_alertpath.sh"]}
- {"claim": "Every campaign endpoint below 4.70 is either E1 (84) or Burns 4.677648295 (60). The other 564 endpoints are in the 4+1/sqrt2 family (4.7071068, many variants).", "status": "FLOAT", "evidence": "Endpoint histogram at 00:10 (code/monitor.sh, snapshot recorded in STATE.md).", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C/STATE.md"]}
- {"claim": "The blind search found 17 distinct basins below 4.70, from endpoints plus polished phase-a path records: 4.6755301, 4.6776483, 4.6785748, 4.6789264, 4.6801253, 4.6827164, 4.6830283, 4.6834838, 4.6838313, 4.6872360, 4.6881034, 4.6884374, 4.6884692, 4.6898573, 4.6913365, 4.6924422 and 4.6946104. All of them are in the old, biased catalogue (match within 3e-7); none is new. 62 of the old catalogue's 79 basins below 4.70 have not been re-found blind so far.", "status": "FLOAT", "evidence": "Output of code/compare_catalogue.py, written to calib/catalogue_compare.json. Path records outside E1/Burns +-2e-4 were polished by code/pathpolish.py (876 CPU-s, logs/pathpolish_a.log).", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C/catalogue.jsonl", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C/calib/catalogue_compare.json"]}
- {"claim": "Among the 17 blind basins below 4.70, exactly E1 and Burns are chain-tight: L = f(tau) = (3 + 3cos tau + 2sin tau)/(cos tau + sin tau) at the dominant block tilt, to rounding. L3 (+0.0102), M2 (+0.0117) and the other 12 are slack by at least 0.01, with block tilts 40.4-44.4 deg where f(tau) < U. Cantrell 4.6801253 has L < f(tau) (-0.032), so it cannot contain this oriented chain.", "status": "FLOAT", "evidence": "calib/chain_check_blind_basins.json. This is a purely numeric comparison: the presence of the actual chain contacts was not checked.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C/calib/chain_check_blind_basins.json"]}
- {"claim": "Blind search paths to E1 pass through Burns-like states: 7 squares at a common 39.6-40.0 deg, L about 4.6777-4.678. From there they make the pocket move (one square to 36.6 deg, block to 39.805 deg). A deep end-phase (energy MBH at L(1-r), r = 1e-3 to 2.5e-4) started from 12 Burns endpoints converts 2 of them to E1.", "status": "FLOAT", "evidence": "Path records of 3 hit chains (seeds 1000016, 1000048, 100004); logs/test_endphase.log.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C/runs/camp17_w0_path.jsonl", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C/logs/test_endphase.log"]}
- {"claim": "The descent filter (K noise+dilation+re-polish trials) found 0 stalls in 179 filtered calibration endpoints. MBH endpoints are therefore float local minima, not the quench stalls jlevy observed.", "status": "FLOAT", "evidence": "nimp = 0 in every filtered endpoint in runs/*.jsonl. One stall was detected among the transient path records (logs/pathpolish_a.log), as expected for transients.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C/code/polish.py"]}
- {"claim": "Projection: at the 50 CPU-h cap the campaign reaches about 10,000 chains and about 1,300 E1 hits. Any sub-U basin whose per-chain endpoint probability is at least about 3e-4 (about 1/400 of E1's rate) would then be hit with probability at least 95% (rule of three, assuming independent chains).", "status": "VERMUTUNG", "evidence": "Phase-b rate: 133 CPU-s per E1 hit, 17.5 CPU-s per chain; 45.05 CPU-h left at 00:10, giving about 1,220 further hits in about 9,260 chains. This covers only basins that this move set can reach.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C/BUDGET.md"]}

## key_numbers
- U = 4.675530093604550951634 (degree 18); blind E1 hits polish to L - U ~ 1e-15 (FLOAT); exact admission at U + 3.67e-10 (VERIFIZIERT-EXAKT, ABOVE_U)
- p17 (campaign, blind) = 84/708 = 0.119 [0.097, 0.145], 143 CPU-s per E1 hit; v2 0.148 [0.119, 0.184], 132 s; v1 0.062 [0.038, 0.099], 194 s
- p11: v1 0.43 [0.33, 0.53] (10 s/hit), v2 0.86 [0.71, 0.94] (11 s/hit); record 3.87708359002281
- p18: v1 0.69 [0.52, 0.81] (20 s/hit), v2 0.80 [0.58, 0.92] (30 s/hit); record 4.82287565553229
- p19: v1 0/20 (5x5 grid trap), v2 0.41 [0.23, 0.61] (70 s/hit); record 4.88561808316412
- Engine: energy evaluation 1.25 us (n=17), gradient check error 3e-9; about 4 ms per local minimisation from a random start; old MBH 0 E1 hits in ~800 local optimisations
- Endpoints < 4.70: only E1 (84) and Burns (60); 4+1/sqrt2 family 564 of 708
- 17 distinct blind basins < 4.70, 0 new relative to the old catalogue (79 there); 0 below U; 0 alerts; 0 errors
- Budget: 4.96 of 50 CPU-h used at 00:10 (incl. calibration ~1.1 h, tests/interactive 0.43 h, path polish 0.24 h); expected ~1,220 further E1 hits in ~9,260 chains
- Chain check: E1 and Burns are chain-tight (L = f(tau)); L3 +0.0102, M2 +0.0117; Cantrell -0.032 (no oriented chain)

## open_issues
- The campaign is unfinished: it runs in the background until the 50 CPU-h cap (roughly 12-20 h wall at the current machine load of ~17). The numbers above are the 00:10 snapshot.
- Catalogue coverage: the catalogue holds chain endpoints plus polished phase-a path records outside E1/Burns +-2e-4. Phase-b path records (runs/camp17b_w*_path.jsonl) are not polished yet. 62 of the old catalogue's 79 basins below 4.70 have not been re-found blind, either because they are narrow or because MBH escapes them downward.
- The detection power is specific to this engine and move set. A sub-U basin with blind hit rate below ~3e-4 per chain, or one this move set cannot reach, could be missed. The campaign gives FLOAT evidence only.
- The U isolating interval in admit.py is taken from the repo tex (60 digits) and was not recomputed independently from P_L.
- The v1 n=17 calibration (cal17) sampled only the 'uniform' and 'bimodal' starts because of a seed/mode bug, since fixed; the campaign samples all four start modes.
- Budget overshoot is at most 4 in-flight chains (about 1 CPU-min). The CPU of killed chains is covered by a generous allowance in budget/interactive_w0.json (0.45 h), not measured.
- Engine v3 candidates (v2-only; a deep end-phase from Burns endpoints) are not deployed; the engine code is frozen during the campaign (SHA-256 in MANIFEST.json). The n=19 axis-start grid trap and the n=28 calibration are not done.
- The chain check compares numbers only. Whether L3/M2 actually contain the diagonal chain contacts, with slack at block tilt > 39.805 deg, is unverified.

## next_steps
- Monitor with /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C/code/monitor.sh (STATUS.md and BUDGET.md refresh after every chain). Any ALERT shows up at /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/ALERT_CANDIDATE_BELOW_U.md and creates C/STOP. Stop everything with: touch C/STOP. Resume with code/start_campaign.sh (skips seeds already done).
- After the cap: run code/pathpolish.py --skipnear 4.6755301,4.6776483 runs/camp17b_w*_path.jsonl, then code/compare_catalogue.py and code/manifest.py (MANIFEST.json is a 00:10 snapshot; catalogue.jsonl keeps growing).
- If more budget is granted, switch to engine v2 (twice as efficient as v1 per CPU for n=17) plus the Burns deep end-phase (test_endphase.py: 2/12 conversions at ~70 CPU-s each). Fix the axis-start grid trap and calibrate on n=28 (5.82444461667405).
- For strand B: test whether L3 (4.6785748) and M2 (4.6789264) contain the diagonal chain contacts. If they do, MAX-TILT must be conditional on chain-tightness. Treat chain-free basins such as Cantrell (margin 0.0046 over U) as a separate branch.

## route_assessment
Chain forcing is supported as one branch of a proof, not as a universal lemma (FLOAT evidence from the blind catalogue). In favour: among the 17 basins below 4.70 found E1-blind, the two deepest (E1 and Burns) are exactly the chain-tight ones, L = f(tau) with f(tau) = (3+3cos tau+2sin tau)/(cos tau+sin tau). Every other basin is slack by at least 0.010. Blind dynamics also reach E1 through Burns-like chain-tight states followed by the pocket move, which matches the chain+pocket (MAX-TILT) picture. Against a universal version: Cantrell (4.6801253, below 4+1/sqrt2) has L < f(tau) at its block tilt 37.05 deg, so it cannot contain the oriented chain; a chain-free branch is needed, with margin 0.0046 over U. L3 and M2 have block tilts 40.4-40.5 deg, where f(tau) = 4.667-4.668 < U; the chain inequality alone would put them below U, yet their L is higher. So either they do not contain the chain, or MAX-TILT (tau <= 39.805 deg) fails for chain-containing but chain-slack packings and must be stated for chain-tight packings only. The same holds for basins at 4.688 with tilts up to 44.4 deg. A chain-forcing proof therefore needs a case split: (i) chain present and tight, where the pocket bounds tau and gives L >= U with equality only for E1; (ii) chain present but slack, with steep blocks, needing an independent bound; (iii) chain absent (Cantrell type). This check is purely numeric; whether the actual contacts are present in L3/M2 is the decisive open check.

## summary
I built an E1-blind search engine, calibrated it, and started a background campaign that is still running (50 CPU-h hard cap, calibration included). All numbers below are FLOAT unless labelled otherwise.

**Engine** (code/core.py, engine.py).
- Overlap measure: the exact penetration depth of two unit squares. Their Minkowski sum is a tangential octagon, so depth = 1/2 + (|cos D| + |sin D|)/2 − max|a·d| over the 4 edge normals. Wall violations are added. Numba energy takes 1.25 µs per evaluation; a numba L-BFGS does the local minimisation.
- v1: random or structured-but-E1-agnostic start (uniform, axis, bimodal, random tilted r×c block). Squeeze by penalty continuation. Then monotonic basin hopping: a hop is accepted iff the configuration becomes overlap-free at L − 1e-5. Seven generic moves.
- v2 adds a shaken compression first (energy basin hopping at L(1−r), r from 2% down to 0.25%).
- Endpoints are SLSQP-polished to about 1e-15, pass a descent filter, and are deduplicated by (L, tilt multiset, WL contact-graph hash).
- There are no E1 coordinates or angles in the search code. U is used only to measure hits and for the alert.

**Calibration** (records from Ellsworth's catalogue).

| n | record | v1 | v2 |
|---|---|---|---|
| 11 | 3.87708359 | 0.43 [0.33, 0.53], 10 CPU-s/hit | 0.86 [0.71, 0.94], 11 s/hit |
| 18 | 4.82287566 | 0.69 [0.52, 0.81], 20 s/hit | 0.80 [0.58, 0.92], 30 s/hit |
| 19 | 4.88561808 | 0 of 20 (5×5 grid trap) | 0.41 [0.23, 0.61], 70 s/hit |

- **p17 (blind rediscovery of E1):** 84 of 708 campaign chains, p17 = 0.119 [0.097, 0.145], 143 CPU-s per hit.
  - v2: 0.148 [0.119, 0.184], 132 s per hit.
  - v1: 0.062 [0.038, 0.099], 194 s per hit.
- The old blind MBH found E1 0 times in about 800 local optimisations. The worry that p17 is tiny is refuted for this engine (WIDERLEGT).
- **Exact admission** (VERIFIZIERT-EXAKT): blind E1 hits are genuine packings of side U + 3.67e-10, verdict ABOVE_U.
  - Method: rational tan(t/2), Fraction separating-axis test, and an independent exact octagon re-check.
  - Negative control: the same configuration compressed by 1e-4 is rejected.

**Campaign.**
- Four niced workers. Since 23:25, tag camp17b with 75% v2 / 25% v1; this switch was made after phase a showed v2 twice as efficient.
- Seeded and resumable, append-only JSONL. Workers stop themselves at 50 CPU-h, on C/STOP, or on an alert.
- The rule-8 path was unit-tested with a fake threshold: ALERT file written, exact admission run, worker stopped. The budget stop was also tested.
- Two bugs were found and fixed before the long run:
  - Rounding at the walls could have hidden a genuine candidate from the strict check.
  - A KeyError would have dropped every v1 E1 hit.

**Snapshot at 00:10.**
- 4.96 CPU-h used, no alert, nothing below U.
- Every endpoint below 4.70 is E1 (84) or Burns (60). The other 564 are in the 4+1/√2 family.
- Expected by the cap: about 1,220 further E1 hits in about 9,260 chains, roughly 1,300 hits in total.
- Detection power (VERMUTUNG): any sub-U basin with at least ~3e-4 hit probability per chain would be seen with 95% probability. This covers only basins the move set can reach.
- Path-record polishing brought the blind catalogue to 17 basins below 4.70. All of them are already in the old catalogue; none is new.

**Structure.**
- Blind paths reach E1 through Burns-like 7-block states, then make the pocket move.
- A deep end-phase converts 2 of 12 Burns endpoints to E1. This is not deployed.
- Only E1 and Burns are chain-tight. Cantrell cannot contain the oriented chain.

**Monitoring.** Run code/monitor.sh; STATUS.md and BUDGET.md refresh after every chain. Witnesses are hashed in MANIFEST.json.

**Unfinished.**
- The campaign itself.
- Polishing of phase-b path records.
- Engine v3.
- The n=19 axis-start trap and the n=28 calibration.
- Recomputing the U interval (currently taken from the repo tex).
