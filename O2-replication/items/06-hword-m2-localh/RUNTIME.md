# 06-hword-m2-localh: runtime

Sum of the CPU times of the full-run steps as recorded on the original Mac (Apple M-series, 10 cores, heavily loaded; Python 3.14.6, Node v26, Apple clang 21, rustc 1.98.1):

- steps in the full run: 57
- recorded CPU: 6664 s = 1.85 CPU-h
- steps without a recorded time: 0
- estimate for the full item incl. unrecorded steps: 1.85 CPU-h
- data: 34 files, 210.8 MB uncompressed

Notes: Region C checks were not timed locally (wall times used). The mpmath checker wordcertC_check.py ran locally only on 5 of the 16 region-B branches and the mpmath word checker never ran on B012 (4.682975): the package replays exactly what was run.

Per-step values: expected.txt (column cpu). Sources of the original numbers: phase2/G/g4a-atlas-m2/RESULT.md, STATE.md, runs/, s42copy/runs/
