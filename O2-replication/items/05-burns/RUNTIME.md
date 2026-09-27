# 05-burns: runtime

Sum of the CPU times of the full-run steps as recorded on the original Mac (Apple M-series, 10 cores, heavily loaded; Python 3.14.6, Node v26, Apple clang 21, rustc 1.98.1):

- steps in the full run: 33
- recorded CPU: 708 s = 0.20 CPU-h
- steps without a recorded time: 0
- estimate for the full item incl. unrecorded steps: 0.20 CPU-h
- data: 35 files, 66.2 MB uncompressed

Notes: The single-box controls NC1/NC1b/NC1c/PC/NC2 and NC8 of nc_all.py/nc_extra.py need the float-LP harness (primary code, HiGHS) to construct their boxes and are not replayed; NC5b (slab swap) was re-classified as INFO locally and is omitted.

Per-step values: expected.txt (column cpu). Sources of the original numbers: phase2/S4/s4-burns-scout/RESULT.md, phase2/S4/s42-burns/RESULT.md, runs/
