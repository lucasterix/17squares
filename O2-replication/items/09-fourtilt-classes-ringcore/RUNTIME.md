# 09-fourtilt-classes-ringcore: runtime

Sum of the CPU times of the full-run steps as recorded on the original Mac (Apple M-series, 10 cores, heavily loaded; Python 3.14.6, Node v26, Apple clang 21, rustc 1.98.1):

- steps in the full run: 95
- recorded CPU: 24761 s = 6.88 CPU-h
- steps without a recorded time: 0
- estimate for the full item incl. unrecorded steps: 6.88 CPU-h
- data: 35 files, 11.1 MB uncompressed

Notes: Path-B times are in-process wall seconds (single-threaded numba). The g9 E runs are estimated for an empty checkpoint directory (the shipped out/ contains no checkpoints, so nothing is replayed from cache).

Per-step values: expected.txt (column cpu). Sources of the original numbers: phase2/G/g2-sixtilt-charge/RESULT.md, phase2/G/g9-charge-bundles/RESULT.md, phase2/N/n3-ringcore/RESULT.md
