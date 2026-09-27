# 01-local-e1: runtime

Sum of the CPU times of the full-run steps as recorded on the original Mac (Apple M-series, 10 cores, heavily loaded; Python 3.14.6, Node v26, Apple clang 21, rustc 1.98.1):

- steps in the full run: 80
- recorded CPU: 2800 s = 0.78 CPU-h
- steps without a recorded time: 0
- estimate for the full item incl. unrecorded steps: 0.78 CPU-h
- data: 1271 files, 452.1 MB uncompressed

Notes: A3 times are the node wall clocks printed by the checkers (single-threaded); S3.3 times are the per-step wall seconds of run_all.sh (single-threaded Rust).

Per-step values: expected.txt (column cpu). Sources of the original numbers: phase1/A/LOCAL_E1_ASSEMBLED.md, phase1/A/a2-radius/STATE.md, phase1/A/a3-checker/STATE.md, phase2/S3/s33-checker/RESULT.md
