# Brief — wp147-shard-* (replay a range of top tasks with the NON-AUTHOR kernel)

Use the kernel in `../wp147-kernel/` exactly: first verify the sha256 of every
kernel file against the list in its KERNEL report, and never modify it. Run
your assigned top-task range on the frozen certificate
`research/master/wp-review-20260923/inputs/WP_L1176_256.txt` (extract it with
`git show 04b96a7:<path>` into your own directory and check its sha256
against PROVENANCE.json). Use `--procs 2` at most. Run long jobs in the
BACKGROUND (Bash `run_in_background`), polling the output, and split your
range into checkpointed sub-ranges so an interruption loses little. Report:
tasks completed out of assigned, nodes, failures (with exact data for any
failure), minimum slack, wall time, and the output JSON paths with their
sha256. A failure is a RESULT: record it exactly, do not retry with changed
parameters, and continue with the rest of your range. Write in your own
directory `wp147-shards/<shard>/` only.
