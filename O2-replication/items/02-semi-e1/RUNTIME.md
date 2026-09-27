# 02-semi-e1: runtime

Sum of the CPU times of the full-run steps as recorded on the original Mac (Apple M-series, 10 cores, heavily loaded; Python 3.14.6, Node v26, Apple clang 21, rustc 1.98.1):

- steps in the full run: 170
- recorded CPU: 11093 s = 3.08 CPU-h
- steps without a recorded time: 0
- estimate for the full item incl. unrecorded steps: 3.08 CPU-h
- data: 355 files, 1104.7 MB uncompressed

Notes: Steps without /usr/bin/time use the checker's own cpu_s field. The type-side inputs (s12a STRUT-4 D03 checks, s12b T1-T3, s12c SLIDE-4) are not part of this item.

Per-step values: expected.txt (column cpu). Sources of the original numbers: phase2/S1/s13-semi/RESULT.md, logs/, s4x/logs/
