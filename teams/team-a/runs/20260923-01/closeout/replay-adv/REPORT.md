# Report — closeout/replay-adv (wave 2, run 20260923-01)

- Claim ID / approach family: none (close-out replay, LAUNCH.md after-run checklist step 1). No claim filed.
- Producer and immutable base commit: wave-1 directories `adversary-struct`, `adversary-rp4o1` at `8a8f82d`.
- Status: COMPLETE. Reproducibility only; the mathematics is not judged.
- Domain: the six delivered checkers of the two directories, as committed at 8a8f82d.
- Statement (COMPUTED): all six checkers exit 0 with their documented PASS lines, and every output JSON is
  byte-identical (sha256) to its committed version at 8a8f82d, before and after the run.

## Reproduction

`/opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/closeout/replay-adv/run_replay.py` (from worktree root).
Each checker is run as `perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B <script>`, cwd = worktree root,
six concurrently. Full table and hashes: `REPLAY.md`; raw log: `replay_log.json`.

| directory | script | exit | seconds | identical |
|---|---|---|---|---|
| adversary-struct | check_W.py | 0 | 187.7 | yes |
| adversary-struct | check_W4_K_G.py | 0 | 133.3 | yes |
| adversary-struct | replay_witnesses.py | 0 | 83.4 | yes |
| adversary-struct | e1_control_audit.py | 0 | 0.1 | yes |
| adversary-rp4o1 | o1_audit_certificate.py | 0 | 11.7 | yes |
| adversary-rp4o1 | o1_exact_geometry_search.py | 0 | 31.4 | yes |

## Adversarial checks / findings

- No failure, hang or missing input. Nothing restored; `diffs/` empty. Target directories clean afterwards (git status).
- Documentation-only: adversary-struct time estimates lower than observed (concurrent load); adversary-rp4o1 has no
  REPORT.md/AUDIT.md at 8a8f82d (harness refusal recorded by that worker), replay commands taken from RESULT.md/claim.json.

## Coverage gained and exact remaining gap

None mathematically. A replay confirms determinism and exit status only; it is not an independent audit of
STRUCT, O1 or Lemma R (TEAM-A-R02-O1R still needs its non-author adversary).
