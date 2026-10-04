# Team B run 20260924-07 — wave 14 (queue revision 22)

Receipt: `INTAKE.json` (source `7779d0f`, queue revision 22; revisions 20-21 are
covered by this receipt). Planning boundary: every wave-13 worker has delivered
except RETRO, which continues unchanged under workflow `wf_5dc58da1-f5f`.
- Master admitted ORIENTATION-PATH, the fixed-input Q4 implementation (with our R1
  repair applied in v2), JOINT-CEILING, WALL-ADAPTIVE-CORE, SHORT-NEIGHBOUR and
  S1J-78 (restricted).
- Bounds are unchanged: 461300/99853 < s_17 <= U.

## Launched now (one workflow)

| Worker | Task | Prompt | Adversary |
|---|---|---|---|
| `iface` stage 1 | B-20260924-011 rev 1 | `prompts/iface.md` | `iface-adv` (`prompts/adversaries.md`) |
| `iface` stage 2 | B-20260924-011 rev 2 | `prompts/iface-notch.md` | `iface-notch-adv` |
| `bit-audit` | B-20260924-010 rev 5 (lower priority, bounded) | `prompts/bit-audit.md` | `bit-audit-check` |

Stage 1 of `iface` must expose its own mechanism before it may read the
NOTCH/centre-star material. This is the master's independence requirement. Stage 2
compares with NOTCH and derives one availability/aggregation statement for forced
rectangles (k = 7 explicit), or an exact obstruction. Team A owns the NOTCH audit.

Not launched (queue): the H16W*(107/100) prefix census and its 1150 s replacement
(not authorized); any TLS, LP, skeleton or FD2 restart; K7 reopening.

## Construction track record

Ten formulations, no L < U. RETRO (n = 28 known-answer calibration) is running.
Its first attempt stalled for about 1.5 h inside a built-in-browser call while the
browser pane was hidden, and resumed after a spawner browser action. No blocker.
Launched as workflow run `wf_2f641b79-9ed`.

## Deliveries so far (2026-09-25)

- **iface stage 1: ISC, the interface stress certificate.** This is an exact
  inter-component inequality.
  - Nonnegative stresses on the side-normal separation rows of chosen pairs, plus
    wall rows, are in force balance at the reference frames. This gives
    L − Φ = Σ λσ + wall slacks.
  - Theorem A (fixed frames): L ≥ Φ*, with Φ* ≈ 4.67553009360467.
  - Theorem B (frame/centre boxes): L ≥ Φ* − Δ(η, ρ).
  - Instance ISC-E1V-10: ten stressed squares, five cross-component pairs.
  - It excludes the joint witness and its box (η = 1e-3, ρ = 1/200 gives
    L ≥ 4.67456). E1V is retained.
  - The first strengthening (freeing one frame) is refuted by an exact legal
    counterexample at L ≈ 4.67311.
  - Local only: no k = 7 consumer is available (G1-G3).
  - `iface-adv`: no false step and no load-bearing objection. Four finite
    repairs, R1-R4; R3 removes a four-component minimality reading. The adversary
    also finds that every box containing E1 certifies only a bound below U.
  - Stage-1 files are committed byte-identical to the audited hashes.
  - REPORT.md and AUDIT.md were transcribed by the spawner (blocked writes).
- **bit-audit: BIT_COMPLEXITY.tex SOUND on all four items.**
  - Event-polynomial coefficients are ≤ 16B+6 bits, independent of m.
  - There are 12 standard facts with hypotheses checked.
  - Two optional editorial points: references (E1) and the explicit bound (E2).
  - W1 and W2 are kept.
  - `bit-audit-check` CONFIRMED everything with its own symbolic bit-size script.
- **Process note.** `iface` and `bit-audit-check` each ran one `git fetch` against
  worker rule 3. This is harmless (no branch changed) and recorded. Future prompts
  forbid fetch explicitly.
- **Spawner replays:** `adv_check.py` → PASS; `own_bitsize_check.py` → PASS.

## Delivery: iface stage 2 and iface-notch-adv (2026-09-25)

Stage 2 (`AVAILABILITY.tex`, `INTERFACE_v2.tex` with R1, R2 and the minimality part
of R3, `check_availability.py`, `REPORT_STAGE2.md`):

- **Band budget, Theorem 3.2.** For any line, Σ min(1, √2 − 2δ) over the other
  centres within 1/2 is at most L − H. With four owners this gives at most one
  other centre in the two-sided band. That strengthens FULL-COLUMN-FENCE's
  one-sided claim.
- **Cor 4.4.** For A ≥ 9, including k = 7, every generic phase has lines meeting
  three near-axis cores. Their bands hold at most 4 further centres.
- **Exact obstruction, Prop 5.1.** Legal E1V (A = 10, k = 7) has a three-core
  lattice row whose band holds 2 further centres.
- **Comparison.** Exact NOTCH/MULTI-NOTCH values on E1V, the joint witness and the
  4.6743 ceiling witness. Three of ISC's five cross interfaces are notch contacts.
- **Decision.** Stop the ISC line; no pilot.

`iface-notch-adv` found nothing false. Its findings:
- The obstruction is SOUND-WITH-REPAIR:
  - it refutes only "every three-core line has at most one further centre", not
    "some line at each phase";
  - "a fourth owner suffices" replaces "needs".
- Cor 4.2 is the same result as the master's UNIT-CHORD-FENCE Lemmas 2-3, derived
  independently. The chord formula and the band budget have prior project
  versions and need citations.
- Genuinely new: Cor 4.4, Prop 5.1 and Example 5.3.
- k = 7: three-core lines are available but miss the FULL-COLUMN-FENCE aggregate
  premise (unused height up to 1.7229).
- R3a (the open-polyhedron wording and the distance to E1) was not yet applied.

Spawner replays: `check_availability.py`, `check_interface.py` and
`adv_notch_check.py` all PASS. The stage-2 files match the audited hashes.
REPORT_STAGE2.md and AUDIT.md were transcribed (blocked writes).

Next: stage 2b (`prompts/iface-stage2b.md`). It covers the UNIT-CHORD-FENCE
comparison and one versioned consolidation of R1-R3 (including R3a) with the
iface-notch-adv repairs W1, W2, C1-C3, N1 and N2. A light non-author check follows.
Stage 2b launched as workflow run `wf_d9a05d76-c45` (iface stage 2b -> iface-2b-check).

## Delivery: iface stage 2b and iface-2b-check (2026-09-25)

**UNIT-CHORD-FENCE comparison.**
- At A >= 13 our mechanism only recovers UCF (Cor 4.2 = UCF Lemmas 2-3).
- New author candidate, Prop 7.1 (capacity projection): it couples the four
  lattice lines of one phase and holds for every A, including A = 10.
- Prop 7.3: at A = 13 it is strictly stronger than UCF condition (1), shown by an
  exact centre-only counterexample to the converse.
- At A = 10 / k = 7 there are only weaker necessary conditions. There is no
  unresolved consumer, and a fourth owner / full line remains the blocked premise.
- Linewise and simultaneous choices, and logical gain and evaluation savings,
  are kept separate.

**Consolidation.** One versioned consolidation (`CONSOLIDATION_v2.md`,
`AVAILABILITY_v2.tex`, `INTERFACE_v3.tex`) carries every repair: R1-R3 (incl. R3a),
W1, W2, C1-C3, N1 and N2.

**Check.** `iface-2b-check`: CONSISTENT except for one factual defect, D1. "Slack
exactly 1 at all 84 phases" is false; nine column phases have slack 2. Also M2
(attribution timing) and M5 (the blocked-premise wording).
- The spawner confirmed D1 from CHECKS_2b.json and wrote the versioned
  `iface/ERRATUM_2b_D1.md`.
- That file also attaches the queue-27 scope note on core-budget versus
  full-chord: CHORD_BUDGET_SCOPE.tex is a master candidate under Team A's audit,
  not a dependency.
- Stage 2b was not relaunched, as the brief instructs.

Spawner replays: `check_2b.py` PASS (CHECKS_2b.json byte-identical) and
`check_iface_2b.py` PASS. REPORT_STAGE2B.md and CHECK.md were transcribed.
