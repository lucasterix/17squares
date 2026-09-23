# Brief — wp147-merge (completeness accounting of the independent 147/32 replay)

Inputs: `../wp147-kernel/` (kernel, KERNEL report, hashes) and the six
`../wp147-shards/*/` result JSONs. Check that:
- the kernel files the shards used have the recorded hashes;
- the union of the completed ranges is EXACTLY the full list of top tasks
  (no gap, no overlap, or an overlap consistent in both results);
- every task completed with 0 failures, and no give-up;
- the certificate hash matches PROVENANCE.json.
Recompute totals: nodes, minimum slack, and total weight versus 17 W0. Write
`REPLAY_VERDICT.md` (or `.txt`): the certificate is VERIFIED by the
independent kernel, or it is not, with the exact failing tasks or missing
coverage. Also state what remains before master promotion: WP-1 against the
repaired producer commit (Team B), the analytic audit (`wp147-analytic`),
and the article.
