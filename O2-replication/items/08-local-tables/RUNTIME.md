# 08-local-tables: runtime

Sum of the CPU times of the full-run steps as recorded on the original Mac (Apple M-series, 10 cores, heavily loaded; Python 3.14.6, Node v26, Apple clang 21, rustc 1.98.1):

- steps in the full run: 457
- recorded CPU: 4189 s = 1.16 CPU-h
- steps without a recorded time: 0
- estimate for the full item incl. unrecorded steps: 1.16 CPU-h
- data: 451 files, 273.9 MB uncompressed

Notes: Per-certificate times are wall seconds from logs/checks.jsonl (single-threaded). The final checker code never ran on all 448 certificates locally (earlier records predate the root-choice guard and the EMPTY-leaf fix): this replication is the first complete run.

Per-step values: expected.txt (column cpu). Sources of the original numbers: phase2/G/g10-local-tables/RESULT.md, logs/checks.jsonl
