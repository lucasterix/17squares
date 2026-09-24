# REPORT — TEAM-B-R02-RTI (robust transversal integrality; TI levels H0-H4 obstruction)

Provenance: transcribed by the Team B spawner from the final reply of `rti` (wave-5 workflow `wf_eb7965eb-8f4` (queue revision 4, 2026-09-23/24)); report `.md` writes are blocked for subagents. The internal adversary `rti-adv` wrote `../rti-adv/AUDIT.md` itself.

**RTI worker (resumed): final reply for queue task B-20260922-002 rev 2**

Outcome: **(B2)** is reached for TI/RTI levels H0–H4, as exact nonlinear families. **(C)** is delivered as an exact first-order record. **(B1) is not claimed.** Candidate claim TEAM-B-R02-RTI; nothing is audited yet and no git mutations were made. Nothing here excludes any configuration domain, and nothing excludes E1, E1V or E1R.

**Proved (candidate)**
- **P1, RTI theorem.** For any admissible packing, any subfamily F, any frame (d,n) and cuts H whose lines miss every F-interior:
  Σ_{X∈F, X⊄H} ℓ(w_X) ≤ cap_d(L, H, P∖F) = ∫ Σ_σ ⌊|σ|⌋ dw.
  - w_X = |u_X·d| + |u_X·n| is the width relative to the frame, and ℓ(w) = 1 + w − w².
  - It rests on Lemma A of H16-R3 at `370fcae`, moved into the frame, where |M_X| = ℓ(w_X) exactly. The corollary gives the integer split form of the fault-line inequality and monotonicity in h.
- **P2, exact in K.** E1 is TI-tight at the unshifted height h = 1 (repair R3 settled): band(1) = 4 and above(1) = 6 exactly. After square 13 is flexed onto square 9, the vertical capacity is exactly 10.
- **P3, exact (B2) families.** Translation families C(τ) = E1 + τv with L = U − τ satisfy, for every τ in (0, τ0]: seven closed unit squares with disjoint interiors inside [0, L]², vertical and horizontal capacities ≥ 10, and every inequality of the level at the unshifted fault heights (R4).
  - Family A: τ0 = 2⁻¹⁰, and it also holds for h ∈ [1, 1 + τ/4].
  - Ray families: H1 and H2 with τ0 = 2⁻¹²; H3 and H4 with τ0 = 2⁻¹³. H4 covers all ten tight TI capacities.
  - Consequence: these levels cannot exclude any neighbourhood of E1 below U.
  - The missing datum is the 2-D consistency of the axis family. Along the H4 family the cells of squares 14 and 16 fail (c14 = 1 − 2.2τ, c16 = 1 − 33.34τ) while their strips stay feasible.
  - These are relaxation witnesses, not 17-square packings.

**Evidence only**
- The scan of the 42 single motions: at each of 3 flex states, no motion keeps every capacity and the cluster admissible.
- (C): H0–H5 are not first-order rigid. H5 has rays only with rotations, and no exact H5 family was built.
- The comparison level H6 (actual windows) is first-order rigid, with an exact Farkas certificate and no zero multipliers. H6 is a stratum, not a necessary condition.

**Contact inventory (documentation, not offered as an active set)**
- E1 has exactly **22** closed-intersection pairs, indexed 0-based in the order of `candidate_data.json`.
- My earlier "24" counted pairs whose first separating edge line has a zero margin; it included (1,9) and (12,14), which have no common point.
- E1p has 23 such pairs and E1pp has 24.

**Replay (all run fresh today)**
- `rti_check.py` → `RTI CHECK: ALL PASS`
- `tight_e1.py` → `TIGHT E1: PASS`
- `b2_family.py` → `B2 CERTIFICATE: PASS` (259 s)
- `contacts_inventory.py` → `CONTACT INVENTORY: DONE`
- `fo_hier.py` → `FO HIERARCHY: DONE` (1353 s; earlier run)
- `RTI.tex` compiles to 9 pages in `%TEMP%\rti_tex` with no warnings.

**Remaining gap**
- **(a)** The local question near E1 is still open. H5 has no exact family, and H6 is rigid only on its stratum.
- **(b)** A new necessary constraint is needed: a proved placement of every axis square of every nearby packing into its E1 cell, with windows in actual positions (the full 51-parameter problem). (B1) would then also need nonlinear remainder control, including the flat directions and the kinks.
- **(c)** The no-fault-line case is open.
- **(d)** There is no global bridge, and G is unchanged.

**What an adversary should attack first**
1. The RTI chord claim in the frame for nearly common orientations.
2. The cut hypothesis (C) when F-squares are tilted.
3. Whether the `lin` mode of `cap_kernel` really routes every comparison through the jets, which is what keeps the structure constant on (0, τ0].
4. The fault-height conventions.
5. The sign enclosures in `kfield.py`.

---

## FULL REPORT (REPORT.md text)

# TEAM-B-R02-RTI: robust transversal integrality and the local TI question at E1

- **Claim ID / family:** TEAM-B-R02-RTI; B-STRUCT void budget (coupling across contacts).
- **Producer:** Team B worker `rti`, run 20260923-01, resumed under the rev-4 notes. Branch `codex/team-b`, working tree on top of `1d02937`. The files are uncommitted; the spawner commits them.
- **Status:** candidate.
  - P1–P3 have exact replays.
  - Section (C) is evidence only.
  - Nothing is independently audited.
- **Inputs (pinned):**
  - TI at `fdb7ade` and its adversary at `43c3251` (repairs R3–R5). No code of either is imported.
  - H16-R3 Lemma A at `370fcae`: audited SOUND by both teams, master review pending. It is a dependency, not an accepted result.
  - E1: the formulas in `archive/legacy_workspace/root_exact2.py` (committed with `c317736`), rebuilt in K = Q[t]/(P_t). The 60-digit data agree to 4.9e−60.
  - E1V (sha256 e6198777…) and E1R (sha256 80517f41…).

### Statements and domains

**P1, Theorem RTI.**
- Domain: every admissible packing P in [0,L]² (closed unit squares, contact allowed, interiors disjoint), any subfamily F with no orientation hypothesis, and any orthonormal frame (d,n).
- Cuts: H = H₋ ∪ H₊ with H₋ = {d·z ≤ h₋} or ∅ and H₊ = {d·z ≥ h₊} or ∅.
- Hypothesis (C): no cut line meets the interior of an F-square.
- Obstacles: O = (ℝ² ∖ (0,L)²) ∪ (P ∖ F) ∪ H.
- Statement: Σ_{X∈F, X⊄H} |M_X ∩ (w₁,w₂)| ≤ ∫_{w₁}^{w₂} Σ_{σ∈Σ(w)} ⌊|σ|⌋ dw.
  - M_X = {w : the open chord of X on ℓ_w has length ≥ 1}.
  - |M_X| = ℓ(w_X), with ℓ(w) = 1 + w − w² and w_X = |u_X·d| + |u_X·n|.
  - With tilts ≤ ε relative to the frame: #{X} ≤ cap/ℓ(cos ε + sin ε).
- Corollary: the split fault-line form (k ≤ band(h) and |F| − k ≤ above(h)); band is non-decreasing and above non-increasing in h.
- Proof outline:
  - Chords of F-squares with X ⊄ H miss O. For obstacle squares: a closed square is the closure of its interior. For cuts: int X is connected and misses the cut line.
  - Chords of distinct F-squares are disjoint, so a component σ holds at most ⌊|σ|⌋ chords of length ≥ 1.
  - Tonelli over w completes the inequality. f is a finite step function.
  - Lemma A moves into the frame via the isometry z ↦ (d·z, n·z).

**P2, Proposition (exact in K).**
- Setting: the ten axis squares are the family, the seven tilted squares {0,3,4,5,7,8,13} are obstacles, L = U, and the fault line is y = 1.

| | vertical | horizontal | band(1) | above(1) |
|---|---|---|---|---|
| E1 | 10.037570791824… | 10.634780546854… | 4 exactly | 6 exactly |
| E1p, E1pp | 10 exactly | 10.603472233783… | 4 exactly | 6 exactly |

- One-sided derivatives at E1: band′(1⁻) = 4 and above′(1⁺) = −4.0666825978…. So near h = 1, the fault-line inequality holds only at h = 1.

**P3, Theorem B2 (exact).**
- Families: translation families C(τ) = BASE + τv, L(τ) = U − τ, with v ∈ K²¹ and no rotation.
- Certified on (0, τ0] for every τ:
  - (a) the seven squares are closed unit squares in [0, L(τ)]² with pairwise disjoint interiors;
  - (b) the vertical and horizontal capacities are ≥ 10;
  - (c) every level inequality holds at E1's unshifted fault positions.

| Family | Base | Level certified | τ0 | Max. centre displacement |
|---|---|---|---|---|
| A (m = 10) | E1, E1p | H1, plus all h ∈ [1, 1 + τ/4] | 2⁻¹⁰ | 10τ |
| ray H1 | E1 | H1 | 2⁻¹² | 7.874τ |
| ray H2 | E1 | H2 (frame) | 2⁻¹² | 3.235τ |
| ray H3 | E1 | H3 | 2⁻¹³ | 27.57τ |
| ray H4 | E1 | H4 (all ten tight capacities) | 2⁻¹³ | 36.55τ |

- Why the check covers the whole interval:
  - Under a translation family, every margin, breakpoint and end point is affine in τ.
  - The capacity is a sum of integers times affine lengths, so it is exactly affine while the structure is constant.
  - The `lin`-mode jets require the same sign and floor at 0⁺ and at τ0, otherwise they raise `StructureBreak`. An affine function with the same sign at both ends keeps it on the whole interval.
- Corollary: for k ≤ 4, TI or RTI inequalities of level Hk alone cannot exclude any neighbourhood of E1 below U. RTI's left sides are ≤ TI's because ℓ ≤ 1.
- Scope: relaxation witnesses only. The ten axis squares are not placed.
- Values along ray H4:
  - Tight capacities: band1 = 4 + 0τ, above1 = 6 + 2.2τ, R_L^v = 3, R_R^v = 1 + 2.2τ, R_T^v = 2, above(y15bot) = 4 + 35.5τ, above(L−1) = 3, x<1 band = 4, x>L−1 band = 3, R_L^h = 3 + 30.6τ.
  - Vertical and horizontal: 10.0376 + 1.2τ and 10.6348 − 17.8τ.
  - Failing cells: c14 = 1 − 2.2τ and c16 = 1 − 33.34τ.

### Evidence (not coverage)

- **Scan (`scan42.py`).**
  - Setup: 3 bases × 42 signed motions, with dL = −1 and h = 1 unshifted (R4).
  - Result: no single motion keeps every capacity and the cluster admissible.
- **(C), `fo_hier.py`.**
  - Setup: 22 parameters. The fault lines stay at their unshifted positions (y = 1, x = 1, y = L−1, x = L−1, y15bot).
  - Linearised contacts: 12 rows among the seven tilted squares (11 vertex-on-edge incidences plus the wall row of square 5).
  - The first-order models are validated on 102 (model, direction) pairs, not proved.

| Level | First-order result at E1 | Translation-only ray |
|---|---|---|
| H0, H1, H2 | exact descent ray | yes |
| H3, H4 | exact descent rays in both L_c branches | yes, in branch L_c ≥ 0 |
| H5 | exact descent rays in 3 branches; Farkas in branch (L_c−, T2−) | none (rays rotate the 50.195° family and square 7) |
| H6 (8 actual windows; comparison) | first-order rigid: exact Farkas certificate, min dL = 0 | — |

  - The H6 certificate has all 20 multipliers positive: 8 windows and 12 contact or wall rows.
- **Contact inventory (`contacts_inventory.py`, exact).** It uses three definitions:
  - ZM: the first separating edge line has a zero margin. This is kfield's count of 24.
  - ZA: some separating edge line has a zero margin. E1 has 30 such pairs.
  - CI: the closed squares share a point.
  - E1 has **22** CI pairs, listed in `RTI.tex` §2 and in `logs/contacts_inventory.log`. It has 29 wall zeros. E1p adds (9,13) and E1pp adds (4,13).
  - This is not asserted as E1's active set until `e1-contacts` reconciles it.

### Reproduction

Run from the repository root with Python 3.12 stdlib only, never with `-O`.

| Command | Last line | Time |
|---|---|---|
| `python teams/team-b/runs/20260923-01/rti/kfield.py` | max deviation 4.93e−60 | < 1 s |
| `python teams/team-b/runs/20260923-01/rti/rti_check.py` | `RTI CHECK: ALL PASS` | 91 s |
| `python teams/team-b/runs/20260923-01/rti/tight_e1.py` | `TIGHT E1: PASS` | 40 s |
| `python teams/team-b/runs/20260923-01/rti/contacts_inventory.py` | `CONTACT INVENTORY: DONE` | 3 s |
| `python teams/team-b/runs/20260923-01/rti/scan42.py E1p` (also `E1`, `E1pp`), then `scan_summary.py` | — | — |
| `python teams/team-b/runs/20260923-01/rti/fo_hier.py` | `FO HIERARCHY: DONE` (writes `logs/fo_rays.json`) | 1353 s |
| `python teams/team-b/runs/20260923-01/rti/b2_family.py` | `B2 CERTIFICATE: PASS` (reads `logs/fo_rays.json`) | 259 s |

- `rti_check.py` covers E1V, E1R, 44 random mixed packings, 1724 inequality instances, 5928 pointwise line tests, and 5 negative controls that all violate the inequality as they must.
- The ray data in `logs/fo_rays.json` are exact K elements. `b2_family.py` re-verifies them with its own kernel and does not use the first-order models.

### Adversarial checks and negative control

- P1 holds on E1V and E1R at V, and exactly on E1, E1p and E1pp at U.
- P3 and (C) exclude nothing. No statement excludes E1 or its copies at U or at V.
- Vulnerable steps:
  1. The chord claim in the frame for nearly common orientations.
  2. The cut hypothesis (C) for tilted F-squares.
  3. Whether the `lin`-mode kernel lets any comparison bypass the jets.
  4. Fault-height conventions: is the unshifted height the extreme admissible one?
  5. The `kfield` sign enclosures.

### Coverage gained and exact remaining gap

- **Gained:**
  - TI's exact-orientation hypothesis is removed.
  - R3 is settled exactly.
  - Exact obstruction: TI/RTI at levels H0–H4 cannot close E1's neighbourhood below U. The missing datum is the 2-D cell consistency of the axis family.
  - The 22-versus-24 contact discrepancy is explained.
- **Remaining gap:**
  - (a) The local question near E1 is open. H5 has no exact family; H6 is rigid only on its stratum.
  - (b) Reopening needs a new necessary constraint: an actual-position cell placement lemma for the axis squares (the 51-parameter problem). (B1) additionally needs nonlinear remainder control, including the flat directions (the 13/4 flex, the slack window B2) and the kinks.
  - (c) The no-fault-line case is open.
  - (d) There is no global bridge; G is unchanged.

Files are in `C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-01\rti\`:
- RTI.tex
- claim.json
- checkpoint.json
- contacts_inventory.py
- b2_family.py
- fo_hier.py
- rti_check.py
- tight_e1.py
- kfield.py
- cap_kernel.py
- e1_local.py
- logs/b2_family.log, logs/b2_family.json
- logs/fo_hier.log, logs/fo_hier.json, logs/fo_rays.json
- logs/contacts_inventory.log
- logs/b2_family_familyA_only_1948.log (earlier run with family A only)
