# ext461-replay-2: the ONE retry of the EXT461 fresh complete replay (A-20260924-010, run 20260924-04)

Status: IN PROGRESS (guard v2 written and self-tested; r2 about to start). This file is updated after every result.

## Progress log
- 01:37Z guard v2 written (`ext461_guard_v2.py`, diff `ext461_guard_v2.diff`); self-test `guard_v2_selftest.py` = SELFTEST PASS
  (T4 forces killpg EPERM: per-member fallback kills the tree, rc 124, sidecar written).
- 01:38Z plan copy `ext461_replay_plan_v2.sh` (diff `ext461_replay_plan_v2.diff`: guard v2, 04 at 14400 s, --jobs 2 only).
- 01:38Z `ps`: no EXT461 verify/replay/secondary process running (ext461-indep sweeps had ended; only unrelated c14x_verify).
- 01:38:32Z setup: PREFLIGHT PASS. 01:38:38Z run phase started in background; 02 and 03 rc=0.
