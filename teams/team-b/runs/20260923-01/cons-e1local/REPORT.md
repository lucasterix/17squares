# cons-e1local — labelled E1-neighbourhood comparison track (B-CONS)

- Claim ID / approach family: B-CONS, labelled local comparison track (queue B-20260923-004, rev 3). No claim yet.
- Producer and immutable base commit: Team B worker `cons-e1local`; checkout at `4ea6138`; master policy `ba22bc4`; input producer `00050cf`.
- Status: IN PROGRESS (heuristic / numerical discovery only unless stated otherwise).
- SCOPE WARNING: this track is LOCAL to E1. It cannot substitute for the independent
  searches far from E1 (`cons-free`, `cons-assembly`). No local finding proves global
  optimality of E1 or any lower bound on s_17.

## Setup

- Exact verifier copied from `ba22bc4:research/master/open-search-20260923/verify_rational_packing.py`
  to `inputs/`, with `reference_U.json` and `control_packing_at_V.json`.
- Control check: `python inputs/verify_rational_packing.py inputs/control_packing_at_V.json` -> exit 0,
  geometry PASS, comparison `greater`; with `--require-improvement` -> exit 1 (as required).
  Outputs: `exact/control_plain.json`, `exact/control_reqimp.json`.

## Results

(pending)
