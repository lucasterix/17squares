# replay46198: spawner note (the runner of the replay)

- Run window: 2026-09-25 01:28:16Z to 02:05:20Z, 2224 s wall time. Two processes, 47632 (rows 0..3926) and 47633 (rows 3927..7852).
- Exit codes: 0 and 0. The watchdog did NOT fire; out/run_meta.txt has no "CAP REACHED" line.
- CPU accounting: `cpu_total=4364s` (72.7 CPU-min) is the sum of the LAST 20-second `ps` samples of each process.
  - It is therefore a lower bound. The undercount is at most about 20 CPU-s per process, i.e. the last sampling interval before each exit.
  - Upper estimate: about 4404 CPU-s (73.4 CPU-min).
  - Both values are within the master cap of 100 CPU-min and 120 min wall time.
- Rows: fullA.jsonl has 3927 lines and fullB.jsonl has 3926, 7853 in total.
- Fresh outputs: `rm -f` ran before the start, and `--spot 0` was used. The output files were not edited after the run.
- Python 3.14.6 was run without -O. The kernel and certificate hashes are in run_meta.txt.
- This note is not a reconciliation. A separate non-author worker (`../reconcile46198`) does that.
