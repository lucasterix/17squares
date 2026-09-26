# Result: p2-s33-checker

## label
p2-s33-checker

## dir
/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s33-checker

## gate_report
foreign checker: language=Rust 1.98.1 (pure-Rust num-bigint integers, own exact K=Q[t]/(P_t), own outward-rounded dyadic intervals on 2^-320; no Python, arb, FLINT, GMP or JS), certificates checked=10/10 (classes 32/32 in each; a2 Hessian bound files checked at 6/6 radii), agree with a2/A3=yes (per class |own-A3| <= 1.1e-11; own <= a2 producer in 32/32 classes of every row; same pass/fail on every shared control and robustness run), neg controls=21/21 rejected with exit 1, cpu=about 1.1 CPU-h of 4

## milestones
- {"name": "Foreign checker implemented (Rust, own K and interval arithmetic)", "reached": true, "detail": "rust/src/{dy,kf,e1,chart,classes,cert,main}.rs. Build is offline, and crates are vendored in cargo_home/. Final binary sha256 prefix b741ccbb3c1d96cb. From other agents it takes only a2's integer multipliers Lambda and the class/row lists. It recomputes t0, the poses, the 63 rows, exact gradients and Hessians, the 128 branches and 32 classes, E_k, s_L and the Hessian box bounds itself."}
- {"name": "Self-tests and cross-checks against a1b", "reached": true, "detail": "selftest: 51 checks, 0 failures. Own exact gradients (63/63) and Hessians (263 nonzero entries) equal a1b's export in K. All rows vanish exactly at E1. 128 raw branches fall into 32 classes of 4. configs: 70 checks, 0 failures (G1/G2 feasible; G3 relaxed; G4 = E1 at U-1e-9 infeasible on 128/128 branches)."}
- {"name": "Hessian bounds at 6 radii", "reached": true, "detail": "Own K_max: 7.776136 (1/200), 7.788003 (7/1000), 7.793915 (1/125), 7.805696 (1/100), 7.817421 (3/250), 7.846485 (17/1000). Every a2 bound is >= the own rigorous upper bound; the ratio a2/own lies in [1, 1.032]. a2's signed enclosures contain the own ones 297/297. A tampered a2 entry (x9/10, x999/1000) is refuted."}
- {"name": "All ten certificates of Thm certs (rows 1-10) replayed", "reached": true, "detail": "32/32 classes, exit 0, for all 10 rows, including row 1 (fixed side, 1/100), rows 9 and 10 (0.006741 to 1/125 and 0.006 to 1/100, two-sided) and the robust rows 7 and 8 (0.0055 to 1/125 and 0.003 to 1/100, own bounds x1.01)."}
- {"name": "Comparison table vs a2 and A3", "reached": true, "detail": "compare/summary.md (per certificate, NEG, INFO, verbatim exit codes) and compare/per_class.md/.csv (per class x certificate: own, A3, a2 producer)."}
- {"name": "Negative controls", "reached": true, "detail": "21/21 rejected with exit 1 (logs/exit_codes.txt plus logs/exit_codes_extra.txt)."}
- {"name": "LaTeX independence paragraph", "reached": true, "detail": "tex/independence_s33.tex uses the manuscript's labels and macros. It compiles with tectonic through tex/wrap_independence.tex."}
- {"name": "MANIFEST", "reached": true, "detail": "MANIFEST.json: 197 own files and 56 external inputs, SHA-256 each."}

## claims
- {"claim": "Fixed-side radius certificate rho = 1/100 (row 1, eps = 0): a2's multipliers with the Rust checker's own E_k and own Hessian bounds at r = 1/100 give max beta < 1 in all 32 first-order classes, covering all 128 raw branches. Worst value 9.09e-13 (class 0). Row 2 (1/125) gives the same.", "status": "VERIFIZIERT-EXAKT", "evidence": "logs/R01_fixed_d100.log, logs/R02_fixed_d125.log: 32/32, 2756 checks, 0 failures, exit 0. This is the third independent code after a2 check_a2.py and A3 bootreplay.mjs, which agree (A3 2.9e-10 / 9.2e-10). Negative controls: S4, S13 or shelf dropped, vertex shelf, delta 17/1000 and 1/50, and Hessian x3 are all rejected.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s33-checker/out/replay_bootstrap_eps0_1_d1_100.json", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s33-checker/logs/exit_codes.txt"]}
- {"claim": "Growth certificates 0.006741 delta up to 1/125 (row 9, two-sided) and 0.006 delta up to 1/100 (row 10, two-sided) hold in 32/32 classes. Worst values: 0.674852 and 0.649527 (class 13, phi_7). One-sided rows 3-6 also pass: 0.629572, 0.805564, 0.745283, 0.315262.", "status": "VERIFIZIERT-EXAKT", "evidence": "logs/R03..R06, R09, R10: exit 0. Per class, the own result equals A3's to <= 1.1e-11 and is <= the a2 producer's value in 32/32 classes.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s33-checker/compare/summary.md", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s33-checker/compare/per_class.csv"]}
- {"claim": "Robust replacements hold with own Hessian bounds x1.01: 0.0055 delta up to 1/125 (worst 0.606500) and 0.003 delta up to 1/100 (worst 0.271061), 32/32 each. They still pass with own bounds x1.02 (0.613030 and 0.271843).", "status": "VERIFIZIERT-EXAKT", "evidence": "logs/R07_0055_d125_h101.log and R08_003_d100_h101.log exit 0; A3 gives 0.606500 and 0.271061. The x1.02 runs are single-code INFO runs (INFO_R07_hinf102, INFO_R08_hinf102).", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s33-checker/logs/exit_codes.txt"]}
- {"claim": "a2's Hessian box bounds are valid upper bounds at r in {1/200, 7/1000, 1/125, 3/250, 1/100, 17/1000}: every entry is >= the Rust checker's own rigorous enclosure. The a2/own ratio lies in [1, 1.032], and the signed enclosures contain the own ones 297/297. The 3/250 file is newly cross-checked (A3 had no value there).", "status": "VERIFIZIERT-EXAKT", "evidence": "logs/hess_*.log exit 0. Tampered entries (x9/10 on pair:8:1:7:3, x999/1000 on shelfmid:6) are refuted (exit 1). Own K_max equals A3's to 4 digits.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s33-checker/out/hess_1_100.json"]}
- {"claim": "The own exact gradients and Hessians at E1 of all 63 chart-B' rows, computed in K from e1_exact.json, equal a1b's export exactly. All rows vanish exactly at E1.", "status": "VERIFIZIERT-EXAKT", "evidence": "selftest 51/51. A tampered a1b gradient coefficient (NEG_selftest_rows_tamper) and a tampered E1 numerator (NEG_selftest_e1_tamper) are rejected. This is exact agreement of 3 codes (a1b, A3, Rust).", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s33-checker/out/selftest.json"]}
- {"claim": "Robustness figures of the manuscript are reproduced by the third code. Row 1 passes with bounds x1.1 and fails with x1.2 (30/32). Rows 5 and 6 fail with own bounds x1.01 (class 13). Rows 9 and 10 pass with 1% widening (0.678771, 0.655751). Row 9's multipliers at delta = r = 1/100 pass (0.902779) and fail with 1% widening.", "status": "VERIFIZIERT-EXAKT", "evidence": "INFO runs in logs/exit_codes.txt. The numbers match A3 exactly (0.678771, 0.655751, 0.902779). The c/2-to-1/100 statement itself remains VERMUTUNG, as in the manuscript, because it is near-critical.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s33-checker/compare/summary.md"]}
- {"claim": "Row 1's multipliers also certify fixed-side isolation at delta = r = 0.0101, 0.0105 and 0.011, with own Hessian bounds recomputed at that r. They fail at 0.012 (30/32, class 13).", "status": "VERMUTUNG", "evidence": "Exact computation by one code only (INFO_R01_delta_*), not re-checked by a second code. The claim is not needed, because the proof uses 1/100 and SLOT/SAT caps apply.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s33-checker/logs/INFO_R01_delta_11_1000.log"]}
- {"claim": "Per-class numerical agreement: the own final max beta minus A3's is at most 1.1e-11 in absolute value for all 320 (class, row) pairs of rows 1-10, and own <= a2 producer in 320/320.", "status": "FLOAT", "evidence": "Comparison of printed doubles of exact dyadic outputs (compare/per_class.csv). Pass/fail status agrees everywhere.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s33-checker/compare/per_class.csv"]}

## corrections_to_prior_work
- Own attempt 1 (not a2/A3): the replay mode did not re-check the bootstrap hypothesis g_p(E1) = 0. A replay on a tampered E1 file (one numerator of x_7 changed) was therefore accepted, with 32/32 classes and exit 0. Fixed in the final binary: every mode now checks that all chart rows vanish exactly at the base point and that the e1_exact.json SHA-256 equals the pinned .sha256. The tampered replay is now rejected with 2 failed [pre] checks. All positive results were re-run with the fixed binary. The certificates were never affected: the genuine E1 passes both checks.
- No correction to a2, A3 or the manuscript's numbers was found. Every value in Thm certs and in its robustness paragraph is reproduced.

## open_issues
- I did not check whether a2's check_a2.py and A3's bootreplay.mjs verify g_p(E1) = 0 inside the replay itself, or only in separate checks. Their E1 inputs are SHA-pinned elsewhere, so this is a documentation point, not a gap in the proof.
- The negated-multiplier control and the tampered-E1 control are rejected by the checked hypotheses (lambda >= 0; rows vanish at E1; SHA pin), not by the iteration. The iteration alone still reports 32/32 for them. The LaTeX paragraph says this.
- The checker's Hessian enclosure method (mean-value form with interval AD) is its own, but it follows the same mathematical definition of the bounds as a2 and A3. Its independence is independence of code and arithmetic, not of the lemma (Lemma rem / Thm boot, whose second reader is A5).
- Housekeeping: while stopping duplicate copies of my own pipeline, I used the process pattern 'run_all.sh' once. A ps listing just before showed only this agent's three instances. No other agent's process was visible, and the background campaign runs worker.py, not run_all.sh.
- The MANIFEST was written before the final STATE.md append, so the STATE.md hash in the MANIFEST may be stale. Every certificate, log and output hash is current.

## cpu_hours_used
```
1.1
```

## key_numbers
- rows 1-10: 32/32 classes each; own worst max beta 9.09e-13, 9.09e-13, 0.629572, 0.805564, 0.745283, 0.315262, 0.606500, 0.271061, 0.674852, 0.649527
- own K_max: 7.776136 (1/200), 7.788003 (7/1000), 7.793915 (1/125), 7.805696 (1/100), 7.817421 (3/250), 7.846485 (17/1000); a2/own entry ratio in [1, 1.032]
- |own - A3| per class <= 1.1e-11; own <= a2 producer 320/320
- negative controls 21/21 rejected; selftest 51/0; configs 70/0
- row 1 fixed side passes to r = 0.011, fails at 0.012 (single code)
- pipeline 54 steps, ALL_AS_EXPECTED=yes, binary b741ccbb3c1d96cb

## next_steps
- Insert tex/independence_s33.tex into sec:indep of local_e1_v2.tex. Add a 'Rust s33check' column to the 'Who checked what' table for Hessian bounds and bootstrap certificates, and update A5's caveat that cross-agent verification rests on one agent (A3).
- Optionally ask a2/A3 maintainers to confirm that their replays check g_p(E1) = 0, or add that check.
- If the manuscript wants the r = 0.011 slack, have A3 re-run row 1 at 11/1000 to upgrade it from VERMUTUNG.

## summary
I built a second foreign checker (S3.3) for the LOCAL-E1 radius and bootstrap certificates, and it reproduces every certificate with the same pass/fail results as a2 and A3. It is written in Rust and uses pure-Rust num-bigint integers, its own exact arithmetic in K = Q[t]/(P_t), and its own dyadic interval arithmetic on a 2^-320 grid with outward rounding. No Python, arb, FLINT, GMP or JavaScript is involved, so it differs from a2 (Python + flint/arb) and A3 (Node BigInt) in both language and arithmetic library.

**What it takes and what it recomputes.** From other agents it takes only a2's integer multipliers Lambda and the class/row lists of the certificate files. Everything else is recomputed from e1_exact.json and the chart definition: t0, the poses, the 63 rows of chart B', exact gradients and Hessians in K, the 128 raw branches and 32 first-order classes, E_k, s_L and the Hessian box bounds. The exact gradients and Hessians equal a1b's export (63/63 rows, 263 entries). The a1b rows and a2's bound files are used only for comparison.

**Results (VERIFIZIERT-EXAKT, now three independent codes):** all ten certificates pass in 32/32 classes each.
- **Row 1 (fixed-side radius 1/100):** worst 9.1e-13.
- **Growth, 0.006741 delta to 1/125 (row 9, two-sided):** worst 0.674852.
- **Growth, 0.006 delta to 1/100 (row 10, two-sided):** worst 0.649527.
- **Robust replacements with own Hessian bounds x1.01:** 0.0055 to 1/125 gives 0.606500 (row 7); 0.003 to 1/100 gives 0.271061 (row 8).
- **Rows 2–6:** also pass.
- **Hessian bounds:** a2's bounds are valid upper bounds at all six radii, including 3/250, which had not been cross-checked before.

**Agreement.** Per class, my values match A3's to within 1.1e-11 and are at or below the a2 producer's value in 320/320 (class, row) pairs. The manuscript's robustness figures are reproduced:
- row 1 passes with Hessian bounds x1.1 and fails with x1.2;
- rows 5 and 6 fail with bounds x1.01;
- rows 9 and 10 pass with 1% widening;
- row 9 at 1/100 passes at 0.902779 and fails with 1% widening.

**Negative controls: 21 of 21 rejected with exit 1:**
- a2 Hessian entries lowered to 9/10 and 999/1000;
- Hessian bounds x3;
- rows S4, S13 or the midpoint shelf row dropped, or the shelf row replaced by the refuted vertex row;
- the certificate's row list edited, one class removed, or one multiplier negated;
- a tampered a1b gradient coefficient and a tampered E1 coordinate;
- false eps values 0.0136, 0.0137 and 1.01 x 0.013572;
- delta = r of 17/1000 and 1/50 for row 1, and 1/100 for row 4.

These fail exactly where a2 and A3 fail.

**A bug I found in my own first version.** It accepted a replay run on a tampered E1 file, because the replay did not re-check that every row vanishes at E1. I added that check, plus a check that the E1 file's SHA-256 matches the pinned value, and re-ran the whole pipeline: all 54 steps behaved as expected. The published certificates were never affected. The tampered-E1 and negated-multiplier controls are caught by these hypothesis checks, not by the iteration itself; the LaTeX paragraph says so.

**Single-code result (VERMUTUNG):** row 1's multipliers still certify at r = 0.011 and fail at 0.012.

**Open:** I did not check whether a2 and A3 run the "rows vanish at E1" check inside their own replays. The MANIFEST's hash for STATE.md may be stale; all other hashes are current.

CPU used is about 1.1 of the 4 CPU-h.

Files are in /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s33-checker:
- run_all.sh
- compare/summary.md
- compare/per_class.csv
- tex/independence_s33.tex (compiles with tectonic)
- MANIFEST.json
- RESULT.md
- STATE.md
