# Closeout replay — resolve/ group (worker closeout/replay-resolve)

- Claim ID / approach family: none (reproducibility replay only, closeout/BRIEF.md step 1)
- Producer and immutable base commit: wave-1 resolve/ directories @ 8a8f82d (codex/team-a); replayed at HEAD 479b329 with the five directories byte-identical to 8a8f82d
- Status: COMPUTED (replay complete)
- Exact domain: resolve/{xaudit-b-lp-f0, adversary-rp4o1-f0, xaudit-b-dtl-f0, xaudit-b-dtl-f1, adversary-struct-f0}
- Exact statement: all six delivered checker entry points exit 0 with the documented final lines; every committed output file they write is reproduced byte-for-byte (sha256 identical). No mathematical claim is made or judged.
- Dependencies: /opt/homebrew/bin/python3 (stdlib), archive/legacy_workspace/candidate_data.json, the lp-f0 inputs/ copies, read-only git objects c91f22d4, dc6dba0, 49d4f23 (read by check_item9.py).

## Proof or certified construction
Not applicable (replay only).

## Reproduction
See REPLAY.md (table, hashes, commands) and logs/. Harness: run_one.sh. Wall times: rf_check 1.48 s, check_item9 7.91 s, check_resolution 1.21 s, check_p4 183.43 s, crosscheck 10.50 s, check_X5 3.57 s (concurrent runs).

## Adversarial checks
No failures, hangs or missing inputs. Informational: check_item9.py part G diffs against the moving HEAD; two REPORT.md files are stale IN PROGRESS skeletons (final text in RESOLUTION.md); mixed -B/PYTHONDONTWRITEBYTECODE conventions; crosscheck R2 is sampling by the producer's own label.

## Coverage gained and exact remaining gap
Reproducibility of the resolve/ group at 8a8f82d is confirmed. Mathematical soundness of the resolutions is outside this brief and remains with their audits.
