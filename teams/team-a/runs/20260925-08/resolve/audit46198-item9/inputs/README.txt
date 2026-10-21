The files in this directory are byte copies of blobs at a0672b0, from research/master/global-geometry-20260925/.
The two large copies (candidate_46198.json, global_gate/range-0-3926.json and global_gate/range-3926-7853.json) are NOT committed, because they are duplicates of the master blobs.
To regenerate them before a replay of check_item9.py, run from the worktree root:
  for f in candidate_46198.json global_gate/range-0-3926.json global_gate/range-3926-7853.json; do
    git show a0672b0:research/master/global-geometry-20260925/$f > teams/team-a/runs/20260925-08/resolve/audit46198-item9/inputs/$f; done
Then check them against SHA256SUMS.
