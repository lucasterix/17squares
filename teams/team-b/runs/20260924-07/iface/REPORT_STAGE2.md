<!-- Transcribed verbatim by the Team B spawner on 2026-09-25 from the iface worker's
stage-2 final reply (workflow wf_2f641b79-9ed); the worker's REPORT_STAGE2.md write was
blocked by the harness. Adversary: ../iface-notch-adv/AUDIT.md. -->

# REPORT_STAGE2: iface stage 2 (B-20260924-011 rev 3; rev-4 addendum read)

Worker `iface` (Team B, run 20260924-07), 25 September 2026. Author report,
not an audit. Base: branch `codex/team-b` at 3f32fbe0. Master inputs read with
`git show origin/main` at 7228c84b (queue revision 24). No git mutation.

## 0. Adversary outcome for stage 1 (read first)

The non-author adversary `iface-adv` did **not** find the stage-1 lemma false.
Every item is SOUND. Prop 6.1 (S1) is SOUND-WITH-REPAIR, and Prop 5.4 needs a
wording repair. Its report text (AUDIT.md) is not in `iface-adv/`, so the repairs
below follow its `checkpoint.json` verdicts and `AUDIT_CHECKS.json`:

- **R1.** Theorem B also holds on the box (eta, rho) = (1/1000, 1/100) around the
  witness centres. (BF) holds, Delta = 1.0549e-3 and the bound is 4.674475 > 2337/500
  (exact, `check_availability.py` section 10; the adversary got the same value).
  The frame threshold for square 7 is now stated on this common centre box: it lies
  between 1e-3 and 2 atan(1/250) ~ 0.008 rad.
- **R2.** The S1 counterexample keeps exactly the witness short-neighbour edges among
  the ten squares: (3,8), (3,13), (4,8), (4,13), (7,8), (11,12), (11,16). This matches
  the adversary's list, so S1 is also false in its port reading.
- **R3.** Prop 5.4 no longer suggests that four components or all five cross interfaces
  are needed. Only (1,7), (4,16), (4,8) and (7,8) are shown to be individually necessary
  for the rho = 1/200 box (adversary's exact drop points; (4,16) is re-verified in
  section 11).

Versioned file: `INTERFACE_v2.tex`. It compiles offline in %TEMP% (8 pages, no errors).
`INTERFACE.tex`, `MECHANISM.md`, `check_interface.py`, `CHECKS.json` and `claim.json`
are unchanged. `checkpoint.json` was copied byte-identically to
`checkpoint_stage1.json` before the stage-2 update.

## 1. Validity stage

- Claim TEAM-B-R0924-07-LCB (`claim_stage2.json`): **author candidate, not audited**.
- The complete proof is in `AVAILABILITY.tex` (6 pages, compiles cleanly).
- The exact control `check_availability.py` passes: stdlib only, Fractions and exact
  a + b sqrt2 sign tests, explicit raises.
- A non-author adversary (`iface-notch-adv`) is still required.

## 2. Task 1: comparison (exact values in CHECKS_STAGE2.json)

NOTCH M^2 values use the actual axis-parallel owners at their positions. The intruder's
orientation is free, and M^2 < 1/4 means the intruder is excluded for every orientation.

| notch (owners / intruder) | E1V | joint witness | ceiling witness 4.6743 |
|---|---|---|---|
| column 15/1 / 7 | 0.250018 | **0.248618** | **0.248611** |
| row 1/10 / 7 | 0.250053 | **0.248353** | 0.250012 |
| row 10/14 / 0 | 0.250018 | **0.249636** | **0.249718** |
| row 9/12 / 13 | 0.258408 | **0.249274** | 0.250013 |
| MULTI-NOTCH at 7 (candidate, comparison only) | 0.2500179 | 0.248345 | 0.248611 |

Further exact values: M^2 = 1/4 exactly for the legal S1 counterexample, and M^2 =
0.250175 at the adversary's drop point '4-16'.

What each mechanism excludes that the others do not:
- **NOTCH (admitted).** It frees the intruder's orientation completely. It excludes the
  joint witness at four notches and the ceiling witness at two. ISC and the band budget
  cannot do this. ISC is frame-local: the S1 counterexample rotates 7 by 0.008 rad at
  L' = 4.67311, and there NOTCH holds with equality.
- **ISC (stage 1).** It aggregates ten squares with large centre boxes but fixed frames
  (within 1e-3 rad). New: the ceiling witness has frames exactly u*, lies in D(u*) and
  has L - Phi* = -0.00123, so ISC excludes it. ISC also excludes its (1/1000, 1/200) box,
  with bound 4.674561 > 4.6743. ISC excludes the '4-16' region, where the only
  intruder-hosting notch among its ten squares (15/1 at 7) is satisfied.
  Classification of the five cross interfaces: (1,7) and (7,15) are 7's contacts in the
  column notch 15/1; (12,13) is 13's contact in the row notch 9/12. (3,15) and (4,16)
  are not notch-type: the centres lie 0.648 and 0.572 from the fence edges.
- **Collective gap budget, FULL-COLUMN-FENCE and the new band budget.** These are
  counting couplings and exclude none of the witnesses. At x = 19/20 and y = 19/20
  every four-owner band holds exactly one further centre. The frame-free centre budget
  is at most 4.0662, 4.0637 and 4.0634 < L on E1V, the joint witness and the ceiling
  witness.
- **Shared-angle, wall-core and all-chord.** Stage-1 statements unchanged: the witness
  passes all 136 distance-angle rows; wall-core excludes radius-1e-6 neighbourhoods via
  single pairs; the all-chord failure uses squares 0 and 10. The ceiling witness passes
  all directed square/incircle rows, and NOTCH and ISC reject it.

## 3. Task 2: the statement (AVAILABILITY.tex)

- **Lemma 2.1 (chords).** Exact chord of a unit square of unsigned tilt t on the line
  x = x0 + delta: min(1/c, (w/2 - |delta|)/(cs)). It is >= min(1, sqrt2 - 2|delta|)
  for every orientation. It is >= 1 within (sqrt2 - 1)/2 of the centre (any tilt), and
  on the core projection of a near-axis square.
- **Theorem 3.2 (band budget).** Let owners O have total chord H on a line, and let P be
  the other squares with centres in the open band |x - X| < 1/2. Then
  sum_P min(1, sqrt2 - 2 delta_j) <= L - H. No rectangles, no angles.
- **Lemma 4.1.** The counting step of FULL-COLUMN-FENCE, reproved:
  F3 + F4 >= A - 8 and F4 >= A - 12.
- **Cor 4.2 (A >= 13 regime).** At L <= 2 + 2sqrt2, four owners with chord >= 1 allow
  at most ONE further centre in the whole two-sided band, at distance >= 0.3693 when
  L <= V. The owners may be near-axis cores on the line or squares of any tilt centred
  within (sqrt2 - 1)/2. The candidate's one-sided "one per half-strip" becomes one per
  band, at the same numerical threshold. E1V attains the bound (x = 19/20 with 7;
  y = 19/20 with 13).
- **Cor 4.4 (A >= 9, explicitly k = 7).** At every generic phase there is, in each
  direction, a full line or at least two lines with exactly three near-axis cores.
  These are actual forced rectangles: size s >= 4809/5000, one common line, no centre
  box, no XR/S1J input. On each such line: |P| <= 4, at most one member within
  (sqrt2 - 1)/2, and |P| <= 2 if one is.
- **Prop 5.1 (exact obstruction).** Refuted implication (P3): "at L <= V a line meeting
  three near-axis cores has at most one further centre in its band / half-strip".
  E1V (legal, L = V, A = 10, k = 7) is a counterexample: the generic lattice row
  y = 37/10 (phase 2989/4000) meets exactly the cores of 1, 10 and 14, and its lower
  half-strip holds squares 7 and 0. So at k = 7 the at-most-one coupling needs a fourth
  owner, which counting does not supply.
- **Example 5.3.** E1V's column x = 39/10 has three near-axis owners (11, 14, 16) plus
  the exceptional square 5 as a fourth owner (chord 1.28673 >= 1). So a fourth owner of
  arbitrary tilt occurs in E1. This is not claimed for other packings.

## 4. Exact gain versus accepted scopes

No excluded residual domain, no bound change (461300/99853 < s17 <= U unchanged).
New proved information: the band budget, which is orientation-free, two-sided and
takes mixed owners; actual availability of three-core lines in k in {5, ..., 8},
including k = 7; and the exact k = 7 obstruction for three-core lines. For A >= 13
the band budget sharpens the unadmitted FULL-COLUMN-FENCE conclusion; it adds no
coverage by itself.

## 5. Remaining gap (not renamed as a lemma)

Unproved: "every packing with k = 7 and L < U has a line whose owners carry chord at
least L - 2(sqrt2 - 1)". This is a fourth owner on a three-core line, or a full line.
It is a global availability claim; E1 satisfying it is no evidence. Also open: whether
|P| <= 4 is sharp on three-core lines. ISC (stage 1) does not reach the k = 7
complement.

## 6. Continue/stop decision

- **STOP** the ISC line. G1 (a torque-balanced certificate) would only enlarge local
  boxes that no theorem makes available, and NOTCH already covers the notch contacts
  orientation-free.
- **Hand over** the band budget for a non-author audit as a proof-ingredient
  candidate. Natural consumers: full-column branches (two-sided rule, mixed owners)
  and A in 9..12 branches (three-core coupling).
- Reopen k = 7 availability only with new geometry that forces a fourth owner.
- No pilot, census, LP, TLS or seam campaign.

Proposed classification (master decides):
- Band budget and three-core availability: "Kandidat für Fortschritt in Aufgabe
  B-011 (proof_ingredient); Prüfung offen".
- Prop 5.1: "Nachgewiesene Grenze eines Ansatzes (method_obstruction), exakt an
  E1V geprüft".
- R1-R3: repairs to an audited candidate.

## 7. Replay (repository root)

    python teams/team-b/runs/20260924-07/iface/check_availability.py
    -> PASS: stage-2 exact controls (Lemma 1 on 1400 instances; E1V A=10 obstruction at y=37/10; band bound attained; mixed fourth owner; NOTCH/ISC comparisons; R1/R2)
    python teams/team-b/runs/20260924-07/iface/check_interface.py   (stage 1, unchanged)

Inputs are pinned by SHA-256 in the script:
- `inputs/e1v.json`
- `inputs/WITNESS_SIMPLE.json`
- `inputs_stage2/RELAXATION_WITNESS_SIMPLE.json` (byte copy of
  research/master/centre-stars-20260924/ at 8ef36209, sha256 fb26342a..., matching the
  master MANIFEST)
- `COUNTEREXAMPLE_S1.json`
- `../iface-adv/AUDIT_CHECKS.json`

The script imports the stage-1 module `check_interface.py` for ISC functions only.

## 8. What an adversary should attack first

1. Lemma 2.1: the reduction to theta in [0, pi/4], delta >= 0, and the interval
   difference formula.
2. Lemma 3.1: open chords lie in the interiors; the owner and band sets are disjoint.
3. Lemma 4.1: exactly one lattice point per open core projection, and the phase
   interval (d, s).
4. Prop 5.1: that y = 37/10 is a lattice row of a GENERIC phase, and the one-sided
   reading.
5. The comparison table: the rotation conventions used to combine notches for
   MULTI-NOTCH (comparison only).

## 9. Sources and independence

No web sources were used. Stage 1 was written before any NOTCH or centre-star
material was read (checkpoint_stage1.json). FULL-COLUMN-FENCE (queue revision 24,
B-011 rev 4) was read after the stage-1 mechanism. Its counting step is reproved and
attributed. No Team A audit was duplicated, and NOTCH itself was not audited.

---
