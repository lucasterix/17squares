# Brief — sc1-audit (fresh adversarial audit of SC1: F > D is impossible)

Object: `archive/packing17_proof_7pc6f5x7/responses/r3_20260922/family-B/SAME_CELL.tex` (analytic lemmas + a
16,120-leaf continuum certificate `cert_k{0..3}r{0..3}.jsonl` with
`checker.py`, `exact_core.py`, `aggregate_replay.py`, `replay.sh`,
`SHA256SUMS.txt`), old audit `archive/packing17_proof_7pc6f5x7/responses/r3_20260922/xaudit-family-B/REPORT.md`,
master check `archive/packing17_proof_7pc6f5x7/reviews/master_update_check_20260922_r3/REPORT.md`.
SC1 statement (claims.json): within the fifteen-near-axis class, `F > D` is
impossible, so `F <= D`; both exceptional tilts are `> 2.40 deg` and one is
`> 18.19 deg`. STATUS Correction 5: the reported 0.0115 SAT slack was a
sampled leaf-centre value, NOT a uniform bound.

Tasks (verdict per item, own derivations, own Fraction code; producer code
read-only, and any run of a copy is disclosed):
1. Analytic lemmas of SAME_CELL.tex: re-derive each, including quantifiers,
   the regime split, the use of TA1/TKPG, and boundary conventions.
2. Certificate LOGIC: what each leaf asserts; the enclosure direction of every
   bound (interval arithmetic in Fraction or a proved Lipschitz/monotonicity
   bound); whether the leaves TILE the claimed parameter domain (write your own
   coverage checker: union of leaf boxes = domain, no gaps, handle the
   boundaries).
3. Independent leaf REPLAY with your own verifier: all 16,120 leaves if you can
   do it in checkpointed runs of 20 minutes or less (shard by file, save
   progress JSON). Otherwise replay every leaf of the tightest files plus an
   adversarially chosen set (minimal-margin leaves, domain boundaries, corners),
   and state the exact replayed fraction. Never call a sample full coverage.
4. The corollaries (2.40 deg and 18.19 deg): recompute each threshold exactly
   and check that it is rounded down.
5. E1 control and the known witnesses (PAIR-WITNESS, N1, the `s'` witness) are
   in `F <= D` or outside the class, so SC1 must not exclude them. Check this.
Deliverables: report, coverage checker, leaf verifier, replay JSON (small
summaries only), verdicts.
