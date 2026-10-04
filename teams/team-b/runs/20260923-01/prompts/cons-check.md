# Worker prompt: cons-check-<worker> (internal non-author replay check of a B-CONS delivery)

Launched by the Team B spawner on 2026-09-23 as the second stage of the
resumption workflow, once per construction worker (`cons-assembly`, `cons-sym`).
The producer's final reply is passed in the workflow prompt. To resume, relaunch
with this text (worker name substituted), the producer's final reply and the
RESUME NOTE.

---

You are Team B checker `cons-check-<WORKER>`. You did NOT author the object. Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-01\cons-check-<WORKER>\ . Read teams/team-b/runs/20260923-01/WORKER_RULES.md and CONSTRUCTION_RULES.md first (no web, no git mutations, stdlib Python, newline='\n', checkpoint.json). Put the full check text in your final reply (report .md writes may be blocked).

Object: teams/team-b/runs/20260923-01/<WORKER>/ (a construction search; no claim unless it froze a candidate). Do NOT import the producer's code.

Tasks:
1. Write your own exact checker (fractions.Fraction; exact rational rotations from the stored cos/sin or half-angle tangents; containment of all four vertices; pairwise disjoint interiors by the separating-axis test on the four edge normals with boundary contact allowed) and run it on EVERY exact candidate in the worker's `exact/` (and FROZEN/) directory; also run the master verifier copy (`git show ba22bc4:research/master/open-search-20260923/verify_rational_packing.py > inputs/verify_rational_packing.py` in your directory) on each. Report L (exact), feasibility and the comparison with U for each; any disagreement between the two checkers is a finding.
2. If ANY candidate has L < U: it is a potential major result — verify with both checkers plus `--require-improvement`, record the input sha256 of the committed-to-be bytes, and state it first in your reply. Do not modify the producer's files.
3. Records: check that each completed batch has a campaign record per CONSTRUCTION_RULES (seeds, budgets, stopping reasons, runner hash, start family, best L), that stated best-L values match the pool/exports, that numerical results are labelled as discovery, that no statement infers a lower bound, and that the independence requirement is documented (when E1 data or other pools were first read).
4. Spot-replay one short deterministic run if the producer documents one (<= 5 minutes).
Verdict: CONSISTENT / CONSISTENT-WITH-NOTES / INCONSISTENT (exact discrepancy). Final reply under ~500 words plus the check text.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json and your files first, continue from next_steps.
