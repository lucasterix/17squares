<!-- Transcribed verbatim by the Team B spawner on 2026-09-25 from the iface worker's stage-2b
final reply (workflow wf_d9a05d76-c45); the worker's REPORT_STAGE2B.md write was blocked.
Check: ../iface-2b-check/CHECK.md; erratum D1: ERRATUM_2b_D1.md. -->

# REPORT_STAGE2B: iface stage 2b (B-20260924-011 rev 5; rev-6 addendum)

- **Worker:** `iface` (Team B, run 20260924-07), 25 September 2026.
- **Nature:** author report, not an audit.
- **Base:** branch `codex/team-b` at `b92373ac`. Master inputs were read with `git show origin/main` at `c62907d0`; interface-integration is unchanged since `5c3aff0e`.
- **Git:** no git mutation and no `git fetch`. Stage-1/2 files are untouched.
- **Consolidation:** all adversary repairs are consolidated in `CONSOLIDATION_v2.md`.

## 1. Validity stage

The deliverable has three parts, each at its own stage.

| Claim | Stage | Checks |
|---|---|---|
| New claim TEAM-B-R0924-07-CAP (`claim_2b.json`): capacity projection, Prop 7.1, and its comparison with UNIT-CHORD-FENCE, Prop 7.3 | Author candidate, **not audited** | Full proof in `AVAILABILITY_v2.tex` §7; exact controls in `check_2b.py` §2-4 |
| Repairs W1, W2, C1-C3, N1, N2 (`iface-notch-adv`) | Versioned repairs of a non-author-audited candidate | Applied in `AVAILABILITY_v2.tex` |
| Repair R3(a), the R2 caps and C2 | Same | Applied in `INTERFACE_v3.tex` |

- The `iface-adv` boundary counterexample is recorded in INTERFACE_v3.
- Both TeX files compile in %TEMP% with no errors, no overfull boxes and no undefined references (10 and 9 pages).
- `check_2b.py` passes and is deterministic: two runs give an identical `CHECKS_2b.json`.
- No master admission is claimed.

## 2. Task 1: UNIT-CHORD-FENCE's centre-only condition versus my mechanism

The UCF condition is: a full four-core line has an empty central band of radius 3693/10000 and at most one other centre in the band of radius 1/2. For A ≥ 13, some line at each phase satisfies both.

**For A ≥ 13, my mechanism only recovers UCF.**
- My Cor 4.2 is the same result as UCF Lemmas 2-3 (repair N1). The constant is marginally sharper: 0.369307 against 0.3693.
- The chord formula is `lem:chord` of CHORD_CORE_THEOREM. The budget is the project's per-line chord budget.
- One addition (stage 2b, Prop 7.3). The capacity projection implies UCF (1) at every phase and is **strictly stronger**. Take x = (p, p, p+s, p+s) with p = 73827/40000. It passes (1) at every a in (d,s), because line 0's band is always empty. But at a₀ = 34457/40000 it gives κ = (4,2,2,4), sum 12 < 13.

**For A = 10 / k = 7, the mechanism addresses the class, but only with weaker necessary conditions.** Class: all packings of 17 closed unit squares in [0,L]², L ≤ V, with exactly ten squares of unsigned tilt ≤ 1/64. There is no condition on the other seven.

- **Cor 4.4** (non-author audited SOUND; not admitted). At every generic phase each direction has a full line or at least two exact three-core lines. On each such line: |P| ≤ 4, at most one member within (√2−1)/2, and |P| ≤ 2 if one is.
- **Prop 7.1** (new; author candidate). For every a ∈ (d,s):
  - all κ_k(a) ≥ 0 and Σ_k κ_k(a) ≥ A, where κ_k = min(4, ⌊L − E_k(a)⌋);
  - E_k(a) = Σ_{j non-designated} min(1, √2 − 2|x_j − a − ks|) over the centres with |x_j − a − ks| < 1/2.
  - Proof: at generic phases, n_k + E_k ≤ L on each line (owners have chord ≥ 1, others ≥ φ) and Σ n_k = A. Other phases follow by upper semicontinuity of κ_k.
  - It is not vacuous at A = 10. The seven coordinates a₀, a₀, a₀+s, a₀+s, a₀+2s, a₀+2s, a₀+3s give κ = (2,2,2,3), sum 9 < 10.
  - E1V meets it with slack exactly 1 at all 84 sampled phases, and usually three of its four lines are tight.
- **Not provided at A = 10:** a full line, an empty central band, or at-most-one. By Prop 5.1 with W1, E1V's row y = 37/10 has three owners and two further centres. So the universal linewise form fails; the existential per-phase form is open.

## 3. Task 2: linewise versus simultaneous offset choices

- **Prop 7.1 needs no choice.** Its coupling Σ n_k = A is valid because the four lines of one phase are counted in one packing.
- **A rejection needs one common phase** at which Σκ < A. Per-line violations at different phases do not combine. UCF's B₀ ∩ … ∩ B₃ has the same requirement.
- **The converse is not claimed.** Allocations n_k ≤ κ_k chosen separately at each phase (and separately for rows) do not give one simultaneous family of core intervals, distinct cells, owner offsets along each line, and pair constraints. Failure to reject is inconclusive. This is the RR-065 boundary.
- **Cor 4.4, Prop 5.1 and the W1 existential form are linewise.** Even a proof that "some line per phase has at most one further centre" would be a separate choice per phase, not one line or a compatible row/column choice.

## 4. Task 3: logical information versus evaluation savings

- **Logical information:**
  - Cor 4.2: none beyond UCF.
  - Prop 7.1/7.3: new centre-only exclusions relative to UCF (1). Also available for A ≤ 12, where UCF and admitted FULL-COLUMN-FENCE V2 give no full line.
  - None relative to a model that keeps the designated squares and all per-line chord budgets (7.1 is their projection).
  - Relative to the union of admitted scopes: no excluded unresolved domain is shown, and no consumer supplies boxes for the exceptional centres at k = 7.
- **Evaluation:** at most 4|X| exact sign tests per phase. There is no box implementation, no timing and no comparison with an existing certifier, so **no speed gain is claimed**. Where a model already has the per-line budgets, the rows of (7.1) are redundant.

## 5. Required rev-26 statement

- **Consumer: none.** Stages 1/2/2b supply **no unresolved k = 7 consumer**.
  - ISC (stage 1) is a local condition: frames at or near the rational u\*, with centre boxes.
  - Cor 4.4 and Prop 7.1 are actual necessary conditions valid throughout k = 7, with no demonstrated exclusion.
- **Added geometry:** three-core (or full) lattice lines at every generic phase with the band budget, plus the four-line capacity coupling.
- **Precise blocked premise:** "every k = 7 packing with L < U has, at some generic phase, a line whose owners carry chord ≥ L − 2(√2−1)" (a fourth owner or a full line). Equivalent availability premises remain blocked and are not restated as lemmas.
- **Separations** (CONSOLIDATION_v2 §4):
  - actual availability versus local basin conditions;
  - rational u\* versus the algebraic E1 frames. E1 deviates by up to 4.03e-13 rad and Φ\* − U ≈ 1.16e-13 (a measurement of the record), so the rational slice does not prove E1 optimal.

## 6. Result review (control/RESULT_REVIEW.md)

- **Exact new information:**
  - Prop 7.1: a centre-only four-line capacity condition, proved for every A, including A = 10.
  - Prop 7.3: an exact strictness example against UCF (1).
  - Example 7.4: an exact A = 10 non-vacuity point; E1V at slack 1.
  - Repairs: C1 transverse-overlap checks with values unchanged; C2's ten overlapping pairs; C3 distances; R2 unique caps; R3(a) slice wording; the closure counterexample re-verified.
- **Overlap:** Cor 4.2 = UCF Lemmas 2-3. Prop 7.1 is implied by full per-line budget models. Its overlap with C13 / FOLD-HM was not examined, and C13 was not replayed.
- **Bounds and domains:** unchanged, 461300/99853 < s17 ≤ U. No new excluded domain; k = 7 was tested only via the E1V control.
- **Remaining gap:** the k = 7 fourth-owner premise (blocked); a consumer for Prop 7.1; an audit of Prop 7.1/7.3.
- **Proposed labels (conditional):** "Kandidat für Fortschritt in Aufgabe B-011 (proof_ingredient) mit begrenzter Neuheit; Prüfung offen" (Prop 7.1/7.3); "Absicherung/Reparatur" (repairs); "Kein belegter zusätzlicher Gewinn" (Cor 4.2 against UCF). This is no breakthrough and no k = 7 closure.

## 7. Task 4: updated continue/stop decision

The stage-2 decision stands:
- STOP ISC: no torque LP, box work or census.
- Reopen k = 7 only with new geometry forcing a fourth owner.

Changes from this comparison:
- Cor 4.2 is dropped as an independent item; it is UCF's, and Team A owns that audit.
- The band-budget hand-over narrows to Cor 4.4 plus Prop 7.1/7.3.
- No application campaign. Reopening condition for 7.1: an unresolved input with rational boxes for exceptional centres (A = 10, or the larger-angle A = 13 remainder), plus a bounded gate showing that the consumer lacks the per-line budgets.

## 8. What an adversary should attack first

1. Prop 7.1 (ii): semicontinuity and the extension from generic phases to all phases.
2. Prop 7.1 (i): applying Lemma 4.1 to a designated subset, and the disjointness of owners and X.
3. Prop 7.3: the direction (7.1) ⇒ UCF (1) and the constants 6689 and 7071.
4. Remark 7.2: that no claim needs a simultaneous choice.

## 9. Replay

    python teams/team-b/runs/20260924-07/iface/check_2b.py
    -> PASS: stage-2b exact controls (capacity projection on E1V at 84 phases; violated at
       A=10 and at A=13 where UCF (1) holds; C1 on 14 notch instances; C3; R2 caps;
       closure counterexample; R3a measurement)

- The script needs only the stdlib and uses exact Fractions and a+b√2 sign tests. It runs in under 1 s.
- It imports the stage-1/2 modules for helpers only.
- Inputs are pinned by sha256: e1v, WITNESS_SIMPLE, RELAXATION_WITNESS_SIMPLE, COUNTEREXAMPLE_S1, iface-adv/AUDIT_CHECKS, CHECKS_STAGE2, and archive candidate_data.json.

## 10. Sources and independence

- No web sources.
- UCF was read only as the object of comparison; it is not audited and is not a dependency.
- MULTI-NOTCH V2, FULL-COLUMN-FENCE V2 and the B25/B26 briefs were read at `c62907d0`.

---
