# Brief — c14r2-merge (round-2 merge, verified by two kernels)

As in `teams/team-a/runs/20260923-01/c14-merge/BRIEF.md`, starting from
`c14-merge/certs/` (`cbdaffe`) plus every round-2 shard's verified `certs/`
(`c14r2-shards/*/`), with the coupled verdicts of `c14r2-kernelA-coupled/`.
Hard-link everything into `c14r2-merge/certs/`. Run the non-author kernel
(decoupled, plus the coupled extension from c14r2-kernelA-coupled for cpairs
and ctriples) and the producer verifier. Recompute the closure under each
kernel. Report the orbits excluded (constant /21, moving /190) under (i)
decoupled-only, both kernels; (ii) including coupled certificates, with the
non-author coupled verdicts; the exact open set; and every kernel
disagreement. CONDITIONAL on C14-TOK.
