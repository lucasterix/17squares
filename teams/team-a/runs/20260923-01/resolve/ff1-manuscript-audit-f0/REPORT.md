# Objection resolver: ff1-manuscript-audit, finding T2 (manuscript faithfulness)

- Claim ID / approach family: resolution of finding T2 about SOLUTION.tex lines 708-1491 (the FC1/FF1/M1/TKPG/TA1/SC1
  write-up), against FIVE_CHAIN, F1_THEOREM, RESEARCH_LEMMAS, TOKEN_STRUCTURE and SAME_CELL.
- Producer and immutable base commit: worktree HEAD `479b329` (branch codex/team-a). SOLUTION.tex sha256 `abaf43c9…e25e17916`.
- Status: RESOLVED, resolution **repair**, severity **proof-gap**. No theorem, threshold or dependency changes.
- Domain: the manuscript text only. Inside it: `L <= L0 = 11689/2500`; closed squares; interiors disjoint;
  boundary contact allowed; generic phases avoid all projection endpoints (Correction 9).
- Statement: the theorems in lines 708-1491 are valid as stated and faithful to the audited sources. The following
  do not hold as written, and the repairs below fix them:
  - M1 (line 1443) is FALSE. An exact counterexample has class deficit 0.01058 < 0.0115.
  - M2 (line 1442) and M3 (lines 1299-1303) claim more than was proved.
  - M6 (the statement of thm:fivechain) and M9 (the proof text of lem:corner) are written-proof gaps.
  - M11 (`eps_n` undefined) and M12 (rounded-up decimals) are precision defects.
- Dependencies used: FC1, FF1, M1 (lem:twotilts), TKPG/TA1, SC1 as audited (inherited). None of RP3/RP4/MP6/MP7,
  TEAM-A-R01-STRUCT or RP4O1 is used.

## Proof

See `RESOLUTION.md`. It gives a derivation for each item and a proof that each repair is sufficient. In short:
- **M1.** In cell (0,1), take `theta1 = 0` and the frame `(21107271/28892729, 19730000/28892729)` (about
  43.068 degrees; `f1+f2 > D`). Over the exact individual-condition regions, the infimum of the SAT deficit is
  `m* = 6115003153/577854580000 ≈ 0.0105822`. It is attained at exact rational admissible centres, which I
  checked directly without octagons. This refutes "true separation slack ≈ 0.0115" under both the directional
  reading and the sup-norm-displacement reading.
- **M2.** The same pair has exact intersection area `0.000112 < 1.6e-4`, so the universal reading of line 1442 is
  false. The literal statement is about 30 sampled leaves; replace it with the auditor's sampled wording.
- **M3.** SC1 proves only that `f1+f2 > D` is impossible. The certificate skips boxes with `f1+f2 <= D`. Same-cell
  configurations with `f1+f2 <= D` are therefore not excluded by anything proved. I found no counterexample (all
  trials give `m* > 0.033`). New lemma (PROVED): lem:pinnedcols and lem:corner need only `k1 = k2`, not `f1+f2 > D`.
  So the stronger sentence becomes a well-posed certificate extension. That would be new work, not a repair.
- **M6/M7/M9/M11/M12.** Re-derived line by line. The auditor's replacement texts are correct. My additions:
  - lem:corner must cite the standing band-box assumption;
  - `eps_n = eps_owner` (a larger bound is also sound);
  - line 1083 needs "δ < δ*, 0.8958548° < δ* < 0.8958549°", because the printed "δ < 0.8958548°" is stronger than
    what is forced.

## Reproduction

Run from this directory with `PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 <file>`. Everything uses Fraction
and the standard library.

| Script | Expected output | Label |
|---|---|---|
| `check_constants.py` | `DONE 49 checks, 0 FAIL` | COMPUTED_RIGOROUS (own Machin/Taylor enclosures, outward rounding) |
| `certify_m1_m3.py` | `DONE 10 checks, 0 FAIL`, plus 4 M3 attempts with `m* > 0` | COMPUTED_RIGOROUS for the stated exact configurations |
| `check_pair_witness.py` | chord sum `511433/400000 > gamma`; contained; disjoint; `y ∈ C2` | COMPUTED_RIGOROUS; input read from the archived JSON |
| `e1_control.py` | E1 has 7 tilts `> 1/64`, lies in class (c), and has a five-chain of cost `4.13 <= L` | COMPUTED control |
| `scan_discovery.py` | `scan_discovery.out`: boundary cells 0.010585, corner cells 0.011159, interior 0.4367 | DISCOVERY; exact values on a grid; about 5-15 min with 8 processes |
| `scan_samecell_le_D.py` | `scan_samecell_le_D.out`: minimum `m* = 0.0338` in cell (0,1) | HEURISTIC grid |

`sat_slack.py` is the exact region and slack library. For a Pythagorean frame and a cell, it builds the region
from vertices of the arrangement: the closed box minus the open octagons and open quadrants.

## Adversarial checks

- The region code reproduces the SC1 cross-audit's independent float values (0.010582, about 0.0112). It also
  gives identical values in cells that are images of each other under the reflection symmetry. This is a
  consistency check of the model.
- Every final configuration is re-checked directly: containment, the fat-interval box, open-rectangle SAT for all 24
  rectangles, corner quadrants, and pair SAT or clipping.
- Negative control: E1 at `U < V` is not excluded by any repaired text.
- Rounding check: FC1's certified lower bound is 4.67565846499…, so writing 4.675658465 would be a round-up.
  The manuscript's 4.675658464 is safe.

## Coverage gained and exact remaining gap

No new exclusion. The manuscript's section 708-1491 becomes promotable once M1-M3, M6, M9, M11 and M12 are applied,
with the additions in RESOLUTION.md. One new PROVED observation: SC1's individual conditions hold throughout the
same-cell case (`k1 = k2`) for every `f1+f2`. This opens a certificate extension that could exclude same-cell
configurations in the surviving branch `F <= D`. That extension is not done. G remains unresolved.

## Log
- [start] Read WORKER_RULES, AGENTS, PROBLEM, STATUS, PROTOCOL, claims.json, templates, PLAN, ff1-manuscript-audit BRIEF/REPORT/PROPOSED_MANUSCRIPT_EDITS.
- [read] SOLUTION.tex lines 700-1500 (sha256 abaf43c9...e25e17916), SAME_CELL.tex (full), F1_THEOREM.md (conditions),
  master_update_check_20260922_r3/REPORT.md (U1-U3), xaudit-family-B/REPORT.md sections [5], [6], [9] (source of 0.0115,
  19607, 1.6e-4). Read (not run, not used as evidence) the eps_n assignment in family-B/exact_core.py: eps_n = eps of the owner.
- [plan] own Fraction kernel: check_constants.py (thresholds and decimals), sat_slack.py (exact admissible-centre
  regions and SAT slack; tests M1 numerically-exactly and gives an exact relaxation pair for M3).
- [result 1] check_constants.py (own kernel): 49 checks, 0 FAIL. All load-bearing thresholds of lines 708-1491 are
  certified and rounded in the safe direction (7.45, 8.031, 8.141, 8.289 with sigma >= b_min, 13.8259, 2.40, 18.19);
  the decimals 0.89525 deg (line 1065) and 0.98424661... (line 1082) are round-ups; delta* = 0.8958548... deg lies
  ABOVE 0.8958548, so "i.e. delta < 0.8958548 deg" (line 1083) is also slightly stronger than forced (harmless remark).
- [result 2] certify_m1_m3.py, part M1 (exact): in cell (0,1) at theta1 = 0 and the Pythagorean frame
  (21107271/28892729, 19730000/28892729) (theta2 = 43.0684 deg; f1+f2-D = 0.0165 > 0), the exact infimum over the
  admissible centre regions of the SAT deficit is m* = 6115003153/577854580000 = 0.01058225..., attained at exact
  rational centres a1 = (1/2, 22071/10000), a2 = vertex (printed in certify_m1_m3.out). Both squares satisfy every
  individual condition (checked directly, not via octagons), overlap (consistent with SC1), and are separated by a
  displacement of sup-norm <= 0.01059. So the class infimum is <= 0.01059 < 0.01151 = the leaf-centre sample minimum:
  line 1443's "true separation slack ... about 0.0115" is FALSE at its printed precision, under both the directional
  SAT reading and the sup-norm-displacement reading.
- [attempt] M3 relaxation witness (same cell, f1+f2 <= D, disjoint pair): four exact trials all have m* > 0.09, so no
  witness; the manuscript's stronger sentence is UNPROVED, not refuted (see resolution).
- [done] RESOLUTION.md written; resolution = repair (M1 refuted exactly; M2/M3 unproved; M6/M9 proof-text gaps repaired).
