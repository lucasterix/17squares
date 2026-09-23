# Brief — adversary-sc1u (non-author adversary of TEAM-A-R02-SC1U)

Object: candidate `TEAM-A-R02-SC1U` from worker `sc1-audit` at commit `f505750`:
`teams/team-a/runs/20260923-01/sc1-audit/claim.json`, `RESULT.md`, `REPORT.txt`,
`leaf_replay.py`, `coverage_check.py`, `sc1_exact.py`, `aggregate.py`, `out/`,
`logs/`. Claimed: every OK leaf of SC1's 16,120-leaf certificate has an exact
own margin `>= 0.0047427`, and every `(theta1, theta2)` with `F > D` lies in an
OK leaf. Hence the SAT overlap (penetration depth) is `>= 47/10000` for all
branches and all centres in the individual-condition sets. This is meant to
replace the retracted sampled 0.0115 (STATUS Correction 5). SC1's source is
`archive/packing17_proof_7pc6f5x7/responses/r3_20260922/family-B/`
(`SAME_CELL.tex`, `cert_k*r*.jsonl`).

You authored none of this. Tasks, with a verdict each:
1. Definition: what exactly is the "margin", and does `c_n - sigma n.dz >= 47/10000`
   for every branch mean a uniform overlap depth in the SAT sense for every pair
   of positions allowed by the individual-condition sets (not only at leaf
   centres)? Re-derive it from SAME_CELL.tex.
2. Own verifier (do not import the producer's code or sc1-audit's): recompute
   every leaf's certified margin lower bound with proved enclosure directions,
   for all 16,120 leaves, in checkpointed shards of 20 minutes or less. Report
   the exact minimum and its leaf. If time forbids all of them, do every leaf
   of the file holding the minimum plus all near-minimal leaves, and state the
   exact replayed fraction. Never call a sample the uniform bound.
3. Coverage: an independent check that the leaves cover `{F > D}` in every
   cell; handle boundaries.
4. Scope: SC1U is conditional on TKPG, TA1 and SC1's lemmas (fresh audits:
   chain-audit-tkpg-ta1 and sc1-audit, both SOUND). Check that the claim says
   so, that nothing claims an exclusion beyond F > D, and that E1 and the known
   witnesses are unaffected.
