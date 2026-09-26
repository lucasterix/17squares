# RESULT p2-s33-checker (S3.3: second foreign checker for LOCAL-E1 radius/bootstrap certificates)

gate_report: foreign checker: language=Rust 1.98.1 (num-bigint pure-Rust integers + own exact K=Q[t]/(P_t) + own outward-rounded dyadic intervals 2^-320; no Python/arb/FLINT/GMP/JS), certificates checked=10/10 (classes 32/32 each; Hessian bound files 6/6 radii), agree with a2/A3=yes (per class |own-A3| <= 1.1e-11, own <= a2 producer 32/32 in every row, same pass/fail on every shared control), neg controls=21/21 rejected (exit 1), cpu=~1.1 CPU-h (of 4)

## Files
- checker: rust/src/{dy,kf,e1,chart,classes,cert,main}.rs, rust/Cargo.toml, Cargo.lock; binary sha prefix b741ccbb3c1d96cb
- pipeline: run_all.sh (logs/exit_codes.txt: 54 lines, ALL_AS_EXPECTED=yes), run_extra.sh (logs/exit_codes_extra.txt: 2 more NEG, ALL_AS_EXPECTED=yes)
- comparison: compare/summary.md (per certificate, NEG, INFO), compare/per_class.md/.csv (per class x certificate: own, A3, a2 producer)
- LaTeX: tex/independence_s33.tex (paragraph for sec:indep), tex/wrap_independence.tex/.pdf (tectonic compile test)
- tampered inputs: neg_inputs/ ; hashes: MANIFEST.json

## Positive results (own Hessian bounds; rows 7/8 with own bounds x1.01)
| row | certificate | own 32/32 | own worst max beta | A3 worst | a2 producer | a2 checker |
|---|---|---|---|---|---|---|
| 1 | fixed side, 1/100 | yes | 9.09e-13 | 2.93e-10 | 9.09e-13 | 5.7e-14 |
| 2 | fixed side, 1/125 | yes | 9.09e-13 | 9.18e-10 | 9.09e-13 | 5.7e-14 |
| 3 | 0.006741, 1/200 | yes | 0.629572 | 0.629572 | 0.630086 | 0.630085 |
| 4 | 0.006741, 7/1000 | yes | 0.805564 | 0.805564 | 0.810350 | 0.810340 |
| 5 | 0.006, 1/125 | yes | 0.745283 | 0.745283 | 0.752458 | 0.752441 |
| 6 | 0.00337, 1/100 | yes | 0.315262 | 0.315262 | 0.315790 | 0.315788 |
| 7 | robust 0.0055, 1/125, x1.01 | yes | 0.606500 | 0.606500 | 0.608821 | 0.608816 |
| 8 | robust 0.003, 1/100, x1.01 | yes | 0.271061 | 0.271061 | 0.271415 | 0.271414 |
| 9 | two-sided 0.006741, 1/125 | yes | 0.674852 | 0.674852 | 0.676306 | 0.676304 |
| 10 | two-sided 0.006, 1/100 | yes | 0.649527 | 0.649527 | 0.652427 | 0.652421 |

Hessian bounds: own K_max 7.776136 (1/200), 7.788003 (7/1000), 7.793915 (1/125), 7.805696 (1/100), 7.817421 (3/250),
7.846485 (17/1000); every a2 bound >= own rigorous upper bound (ratio a2/own in [1, 1.032]); a2 signed enclosures contain own 297/297.

Full structured answer: see the StructuredOutput of this task (same content), summary below in STATE.md.
