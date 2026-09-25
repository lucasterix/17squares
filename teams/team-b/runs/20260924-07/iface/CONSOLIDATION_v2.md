# CONSOLIDATION_v2: iface, B-20260924-011, stages 1, 2 and 2b

Worker `iface` (Team B, run 20260924-07), 25 September 2026. This is an author
consolidation, not an audit and not a master admission. It collects every repair
required by the two non-author adversaries in one versioned place:
- `iface-adv` (stage 1): R1-R3, plus its exact boundary counterexample;
- `iface-notch-adv` (stage 2): W1, W2, C1-C3, N1, N2, R3a.

It also covers the stage-2b comparison (queue revision 25, B-011 rev 5) and the rev-26
addendum (B-011 rev 6). No earlier consolidation file exists; "v2" follows the queue's
naming. Master inputs were read with `git show origin/main` at `c62907d0`. The
interface-integration files there are unchanged since `5c3aff0e`. No git mutation and no
`git fetch`.

## 0. Evidence map (frozen files untouched)

| Stage | Frozen files (unchanged) | Versioned repair files (new) |
|---|---|---|
| 1 (ISC) | INTERFACE.tex, MECHANISM.md, check_interface.py, CERTIFICATE.json, COUNTEREXAMPLE_S1.json, CHECKS.json, claim.json, REPORT.md | INTERFACE_v2.tex (R1-R3b), **INTERFACE_v3.tex** (R3a, caps, closure, C2) |
| 2 | AVAILABILITY.tex, check_availability.py, CHECKS_STAGE2.json, claim_stage2.json, REPORT_STAGE2.md | **AVAILABILITY_v2.tex** (W1, W2, C1-C3, N1, N2, and Section 7 of stage 2b) |
| 2b | none | check_2b.py, CHECKS_2b.json, claim_2b.json, this file, REPORT_STAGE2B.md |

Checkpoints: `checkpoint_stage1.json` and `checkpoint_stage2.json` are byte copies of
the earlier checkpoints. As `iface-notch-adv` noted, the stage-1 checkpoint was never
committed, so its byte-copy claim cannot be verified from git. Both TeX files compile
offline in %TEMP% with no errors, no overfull boxes and no undefined references:
AVAILABILITY_v2 has 10 pages, INTERFACE_v3 has 9.

## 1. Stage 1: interface stress certificate (ISC), consolidated

**Statements.** Closed unit squares, closed container, contacts allowed; hypotheses only
on the listed pairs and walls.
- **Theorem A:** frames exactly u\*, centres in D(u\*), stressed pairs interior-disjoint,
  stressed walls respected ⇒ L ≥ Φ(u\*).
- **Theorem B:** on explicit frame/centre boxes, L ≥ Φ\* − Δ(η,ρ).
- **Instance ISC-E1V-10:** squares {1,3,4,7,8,11,12,13,15,16}; 10 pairs, 5 of them cross
  pairs; 7 walls; Φ\* ≈ 4.6755300936.

`iface-adv` rated everything SOUND. Repairs:

- **R1** (applied in v2). Theorem B also holds on the box (η,ρ) = (1/1000, 1/100) around
  the witness: bound 4.674475 > 2337/500. On this common centre box, the frame threshold
  for square 7 lies between 1e-3 and 2·atan(1/250) ≈ 0.008 rad.
- **R2** (v2; caps added in v3). The S1 counterexample keeps the witness's seven short
  edges among the ten squares: (3,8), (3,13), (4,8), (4,13), (7,8), (11,12), (11,16).
  Each edge keeps exactly one cap at each end: 0/2, 3/1, 1/3, 2/0, 3/1, 2/0, 1/3. This is
  checked with my own code (`check_2b.py` §7) and equals the adversary's list. S1 is
  therefore also false in its port reading.
- **R3(b)** (v2). The four-component description is not a minimality claim. Exactly
  (1,7), (4,16), (4,8) and (7,8) are shown to be individually necessary for the ρ = 1/200
  box. The other drop tests were inconclusive.
- **R3(a)** (v3, INTERFACE_v3 remark `rem:slice`; it was missing from v2, as
  `iface-notch-adv` found). D(u\*) is an open polyhedron *in centre space at frames exactly
  u\**. It is not a neighbourhood in pose space; frame changes go through Theorem B.
  - The rational slice is not E1. In the 60-digit E1 record, the axis-parallel squares
    have exactly the frames u\*. The six tilted squares 0, 3, 4, 5, 8, 13 deviate by
    1.45e-13 rad and square 7 by 4.03e-13 rad. Φ\* − U ≈ 1.16e-13 > 0. These are
    measurements of the record: by `iface-adv`, re-measured in `check_2b.py` §9.
  - Every Theorem-B box that contains E1 and satisfies (BF) gives a bound of at most U,
    because the theorem applies to E1 itself. `iface-adv` measured the smallest such box
    at about 2.15e-13 below U.
- **Boundary counterexample** (`iface-adv`; recorded in v3 remark `rem:closure`,
  re-verified in `check_2b.py` §8). Replacing the open D by its closure is wrong.
  - Configuration: A = Q((1/2,1/2), e_x), B = Q((19/14,19/14), (3/5,4/5)), L = 72/35.
  - Certificate: pair (A,B) with owner A, normal e_x and λ = 1, plus left wall 1 on A and
    right wall 1 on B, giving Φ = 12/5.
  - The configuration is legal. Its only non-designated normal with σ ≥ 0 is
    (3/5,4/5), where σ = 0. The designated gap is −12/35, and moving B by −t(3/5,4/5)
    enters D. So the point lies on the boundary of D, yet L = 72/35 < Φ.
- **C2** (v3). ISC's exclusion of the ceiling-witness *point* is trivial: at u\* it
  overlaps in (0,10), (0,14), (1,7), (3,6), (3,15), (4,16), (7,10), (7,15), (9,13),
  (12,13) (`check_2b.py` §6). Only the box statements carry content.
- **R4** (optional kink-aware Δ) is not applied.
- **S1 obstruction** (preserved). An exact legal ten-square configuration rotates square 7
  by 2·atan(1/250) and has L′ ≈ 4.67311 < 2337/500. This blocks any angle-independent
  promotion of the ten-square skeleton.

## 2. Stage 2: band budget and three-core availability, consolidated

`iface-notch-adv` found nothing false. Repairs are applied in AVAILABILITY_v2.tex.

- **N1 (attribution and honest novelty).**
  - The chord formula (Lemma 2.1) is `lem:chord` of
    `research/master/reflected-probes-20260922/CHORD_CORE_THEOREM.tex`.
  - The line budget (Lemma 3.1) is the project's existing per-line (long-)chord budget.
  - Cor 4.2 is **the same result as UNIT-CHORD-FENCE Lemmas 2-3**: at most one further
    centre in the two-sided band and an empty central band. I derived it independently
    from inputs at `7228c84b`, before UCF appeared at `5c3aff0e`. My constant is
    marginally sharper (0.369307 against 3693/10000). The two-sidedness is new relative
    to FULL-COLUMN-FENCE at 7228c84b, but not relative to queue revision 25.
  - Genuinely new (per the adversary): Cor 4.4, Prop 5.1 with W1/W2, Example 5.3, and
    the refinement F3 + F4 ≥ A − 8.
- **N2.** Three-core lines give a common-line stack of height 3s only. The unused height
  can reach V − 3s = 34457/20000 > 1, so FULL-COLUMN-FENCE's hypothesis B < 1 fails, and
  the four-core gap-budget threshold does not apply. Only the conclusions of Cor 4.4 hold:
  |P| ≤ 4, at most one member within (√2−1)/2, and |P| ≤ 2 if one is.
- **W1.** Prop 5.1 refutes the *universal* statement P3 ("every three-core line has
  at-most-one"). It does not refute the existential per-phase form, which E1V satisfies
  because it has a full row and a full column at every phase. A fourth owner suffices;
  it is not shown to be necessary. Reading: "a three-core line alone does not give
  at-most-one; any k = 7 at-most-one statement must select lines using further
  information, and a fourth owner suffices."
- **W2.** The exact counterexample is at L = V > U.
  - The adversary sees the same pattern numerically in the E1 record at L = U: 147 of 199
    phases, not certified.
  - Nothing refutes P3 restricted to L < U; if G holds, that restriction is vacuous.
  - What is shown: no argument valid up to L = V, and numerically up to L = U, proves P3.
- **C1.** Every evaluated notch instance (14) now has positive transverse overlap and
  correct ordering checked (`check_2b.py` §5). All M² values and hypothesis flags are
  identical to CHECKS_STAGE2.json.
- **C3.** The (4,16) fence-edge distance 0.572 is the E1V value; both witnesses have
  0.601. The (3,15) distance is 0.648 in all three configurations. All exceed 1/2, so
  "not notch-type" stands. "As a legal configuration must" now reads "consistent with the
  necessary condition M ≥ 1/2".
- **Status updates.** MULTI-NOTCH (RR-062) and FULL-COLUMN-FENCE (RR-064) are now
  admitted in their V2 scopes. They are used only for comparison.

## 3. Stage 2b: centre-only projection and UNIT-CHORD-FENCE

This section is new (AVAILABILITY_v2 §7) and has no audit yet.

- **Prop 7.1 (capacity projection).** Setting: L ≤ V, A designated squares of tilt
  ≤ 1/64, and the other squares X of any tilt. Define
  - E_k(a) = Σ_{j∈X} φ(x_j − a − ks), with φ = min(1, √2 − 2|t|) on |t| < 1/2 and 0
    otherwise;
  - κ_k = min(4, ⌊L − E_k⌋).

  Then for every a ∈ (d,s): all κ_k ≥ 0 and Σ_k κ_k ≥ A. The same holds with V, with
  rows, and with any subset of X.
  - Proof: at a generic phase, n_k + E_k ≤ L by Lemmas 2.1, 3.1 and 4.1, and
    Σ n_k = A. At other phases it follows by semicontinuity.
- **Prop 7.3.** At A ≥ 13 the projection implies UCF condition (1) at every phase. It is
  strictly stronger: x = (p, p, p+s, p+s) with p = 73827/40000 passes (1) at every phase
  but has κ = (4,2,2,4) at a₀ = 34457/40000.
- **Example 7.4.**
  - At A = 10 the projection is not vacuous: a₀, a₀, a₀+s, a₀+s, a₀+2s, a₀+2s, a₀+3s give
    κ = (2,2,2,3), sum 9 < 10.
  - E1V satisfies it with slack exactly 1 at all 84 sampled phases, and usually three of
    its four lines are tight (n_k = κ_k).
  - The model witnesses satisfy it at the sampled phases, so it gives no exclusion of them.
- **Linewise versus simultaneous (Remark 7.2).**
  - The coupling Σ n_k = A is valid because all four lines are counted in one packing at
    one phase.
  - A rejection needs one common phase. Violations at different phases do not combine.
  - The converse is not claimed. Per-phase allocations, even with separately chosen
    offsets, do not give one simultaneous choice of core intervals, cells, owner offsets
    and pair constraints.
  - Cor 4.4, Prop 5.1 and the W1 existential form are linewise statements.
- **Information versus evaluation (Remark 7.5).**
  - Cor 4.2 adds nothing to UCF.
  - (7.1) adds centre-only exclusions over UCF (1) and exists at A = 10. It adds nothing
    over a model that keeps the designated squares and the per-line budgets.
  - No unresolved domain is shown excluded.
  - No timing was done and no speed gain is claimed.

## 4. Separations required by queue revision 26

- **Actual k = 7 availability versus local basin conditions.**
  - Lemma 4.1, Cor 4.4 and Prop 7.1 are theorems about *all* packings with exactly ten
    near-axis squares at L ≤ V; this is actual geometry.
  - ISC's D(u\*) and its Theorem-B boxes are local basin conditions. No theorem places a
    k = 7 packing there.
- **Rational reference frames versus exact algebraic E1 frames.** u\* is rational. E1's
  frames differ from it by up to 4.03e-13 rad, and Φ\* > U. A local proof on the rational
  slice does not prove E1 optimal.

## 5. Required statement: consumer or local condition?

- **Consumer.** Stages 1, 2 and 2b supply **no unresolved k = 7 consumer**:
  - stage 1 (ISC) is a local condition;
  - stages 2/2b supply necessary conditions valid throughout the k = 7 class (Cor 4.4,
    Prop 7.1) with no demonstrated exclusion.
- **Actual added geometry.** At every generic phase, in each direction, there is a full
  line or at least two exact three-core lines. On each: |P| ≤ 4, at most one member
  within (√2−1)/2, and |P| ≤ 2 if one is. The four lines of a phase are coupled by
  Σκ_k ≥ 10.
- **Precise blocked premise.** "Every packing with k = 7 and L < U has, at some generic
  phase, a lattice line whose owners carry total chord ≥ L − 2(√2−1)", i.e. a fourth
  owner or a full line. It is not proved and not restated as a lemma. Equivalent
  premises stay blocked: a forced full line at k = 7, at-most-one at every phase, or
  placement in an E1 basin.

## 6. Decisions (author proposal; master decides)

- **ISC:** stopped. No torque-stress LP (not authorised), no box subdivision/expansion,
  no census. Reopen only for a concrete unresolved consumer that supplies these boxes;
  if E1 itself is the target, the exact algebraic frames are needed.
- **Band budget / Cor 4.2:** no separate continuation. It duplicates UCF Lemmas 2-3,
  whose audit A-019 rev 2 belongs to Team A and is not duplicated here.
- **Capacity projection (Prop 7.1/7.3):** hand over as a small author candidate, with
  no application campaign. A non-author check is worthwhile only if a consumer appears.
  Reopening condition: an unresolved input carrying rational boxes for the exceptional
  centres, either at A = 10 or in the larger-angle A = 13 remainder, together with a
  bounded gate showing that the consumer does not already retain the per-line budgets.
- **k = 7 availability:** blocked. Reopen only with new geometry that forces a fourth
  owner, or that selects lines per phase using information beyond lattice counting.

Proposed labels (conditional):
- Cor 4.4 and Prop 7.1/7.3: "Kandidat für Fortschritt in Aufgabe B-011
  (proof_ingredient) mit begrenzter Neuheit; Prüfung offen (7.1/7.3), Gegnerprüfung
  erfolgt (4.4)".
- Prop 5.1 with W1/W2: "Nachgewiesene Grenze eines Ansatzes (method_obstruction), exakt an
  E1V; nur universelle linienweise Form".
- ISC: "Kandidat (lokale Beweiszutat), unabhängig geprüft; gestoppt".
- Cor 4.2: "Kein belegter zusätzlicher Gewinn gegenüber UNIT-CHORD-FENCE".

Bounds unchanged: 461300/99853 < s17 ≤ U.

## 7. Replay (repository root; stdlib only, exact arithmetic; never -O)

    python teams/team-b/runs/20260924-07/iface/check_interface.py      (stage 1)
    python teams/team-b/runs/20260924-07/iface/check_availability.py   (stage 2)
    python teams/team-b/runs/20260924-07/iface/check_2b.py             (stage 2b, repairs)

The last prints "PASS: stage-2b exact controls (...)" and writes a deterministic
CHECKS_2b.json. It pins inputs by sha256, including
`archive/legacy_workspace/candidate_data.json` (3928c7e5…) for the §9 measurement.
