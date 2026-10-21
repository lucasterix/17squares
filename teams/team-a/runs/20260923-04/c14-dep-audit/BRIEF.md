# Brief — c14-dep-audit (A-20260923-007: compact dependency audit of C14-TOK and C14X for master)

Master asks: "Supply a compact dependency audit of C14-TOK and C14X for
master's review, reusing existing proofs." This is NOT a new full audit.
Assemble, check and present what exists:
- C14-TOK: `teams/team-a/runs/20260923-01/fourteen-core/FOURTEEN.tex` (and
  claim_c14_tok.json); its adversary `xaudit-fourteen-core/` (hand proofs of
  (c) and (h)); the resolvers `resolve/xaudit-fourteen-core-f0..f2`.
- C14X (W14, X14, G14, typing, sub-labels, Lemma M, poke/linked rows,
  closure): `teams/team-a/runs/20260923-01/c14-struct-decide/C14X.md`; adversary
  `xaudit-c14-struct-decide/`; the wave-6 merge `c14-merge/` (two kernels agree
  on decoupled jobs); the round-2 shards; and the coupled-row status
  (`teams/team-a/runs/20260923-03/c14r2-kernelA-coupled/`, in progress).
- Upstream: TKPG and TA1 (fresh audit `teams/team-a/runs/20260923-01/chain-audit-tkpg-ta1/`),
  STRUCT W1-W5 (discharged in master's F15 acceptance), and the F15 acceptance
  itself (`git show be99299:control/STATUS.md`, `control/claims.json`).
Deliver `C14_DEPENDENCIES.md` (or `.txt`):
1. One table per statement: exact statement, proof location, which audits
   checked it (with verdicts and commits), which statements it uses, and
   whether a non-author has audited it. Mark any statement that no non-author
   has audited: this is the key output.
2. A dependency graph (text) from the packing hypothesis to "orbit excluded",
   separating decoupled rows (non-author-kernel-checked) from coupled rows
   (not yet).
3. The exact current C14 residual (constant and moving), keeping decoupled
   common closure and coupled claims apart. Do NOT count C14 fractions as
   fractions of the unrestricted problem.
Do not rerun millions of leaves; cite the existing replays.
