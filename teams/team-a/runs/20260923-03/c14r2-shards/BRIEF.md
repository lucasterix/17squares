# Brief — c14r2-shard-* (round 2 of the certified R14 ∧ X14 tiling of C14)

Start from the merged, doubly verified certificate set
`teams/team-a/runs/20260923-01/c14-merge/certs/` (commit `cbdaffe`; local files,
hashes in `c14-merge/MERGED_CERT_MANIFEST.json`) and its open set
`c14-merge/OPEN_SET.json`. The code is in `teams/team-a/runs/20260923-01/c14-struct-decide/`
at `08b11ad`, plus the round-1 disclosed speed-ups: the `C14X_SPLIT_WEIGHTS`
option in `c14-shards/const-0/c14x_tile.py`, and `c14x_symm.py` for
symmetry-derived jobs. Round-1 shard reports under `c14-shards/*/RESULT.md` say
which jobs were slow or LP-feasible. Everything is CONDITIONAL on C14-TOK.

Rules, as in round 1 (`teams/team-a/runs/20260923-01/c14-shards/BRIEF.md`,
which you should read):
- Work ONLY in your own directory `c14r2-shards/<shard>/`: byte-identical code
  copies (record their sha256), a `certs/` of HARD LINKS from `c14-merge/certs/`,
  and new jobs.
- Touch ONLY the structures listed in your assignment. That is an explicit
  list, NOT a range.
- `--procs 2` at most. Long jobs run in the background, with checkpoints.
- Verify with your byte-identical copy of `c14x_verify.py`. Report per
  structure: closed, or open with the exact multisets and the obstacle.
- Coupled mode (`cpairs`/`ctriples`) is allowed where decoupled pairs are
  LP-feasible, but coupled certificates are verified by the non-author kernel
  only once `c14r2-kernelA-coupled` delivers its extension. Report coupled
  and decoupled closures separately.
- Any exact R14 ∧ X14 feasible point is a result: record it in `witness/`
  with an exact checker.
Stop cleanly after about 5 hours of total wall time, with a resume command.
