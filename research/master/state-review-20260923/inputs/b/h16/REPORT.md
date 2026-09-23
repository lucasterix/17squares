# REPORT — h16: falsification-first attack on H16 (family B-CM9X)

Provenance: transcribed by the Team B spawner from the final reply of worker `h16` (workflow run `wf_b1f97159-14f` (resumption after the third usage-limit stop, 2026-09-23)); report `.md` writes are blocked for subagents.

Spawner replay (2026-09-23, Windows 11, Python 3.12.10; all PASS): `r3_certificate.py` (R3 CERTIFICATE PASS, <1 s), `controls/random_control.py` (RANDOM CONTROL PASS, 3 s), `r2_certificate.py` (R2 CERTIFICATE PASS), `h16_exact.py selftest` (H16 EXACT SELFTEST PASS), `h16_exact.py disk controls/exact_disk_cross_s11.json` (VALID 16+DISK CONFIGURATION (L > V)).

Internal non-author adversary `h16-adv` (`../h16-adv/AUDIT.md`): Theorem R3, Corollary M and Lemmas A-F SOUND; R3 independently re-certified with a different enclosure (Thales-circle arcs, `adv_r3_thales.py`); objections O1-O5 are wording/bookkeeping only (O1 lemma letters: use the PDF letters A-F everywhere — this report says "Lemmas B and C (grid covering)" where the PDF has B = interval hitting, C = grid covering, and claim.json says "Lemma S" for Lemma D; O2 "Lemma AX is the case w0 = 1" should read "the tilt-0 case of H16 (the H16 consequence of Lemma AX)"; O3 `random_control.py` takes ~3 s, not < 1 s; O4 "chord-threshold variants cannot reach W" is proved only for the one-parameter symmetric variant of section 7 of H16.tex ("no grid of this type"); O5 producer commit recorded by the spawner in claim.json). Master review pending.


- **Claim ID / approach family:** TEAM-B-R02-H16-R3 (Theorem R3 + Corollary M + structure Lemma D); family B-CM9X; queue task B-20260922-001 rev. 2, deliverable 3.
- **Producer and base commit:** Team B worker `h16`, run 20260923-01, branch `codex/team-b` (last commit seen 0a3db92). No git mutations; the spawner commits.
- **Status:** candidate. Exact-replayed by its producer; independent audit pending. The float campaigns are discovery only.
- **Domain:**
  - Sixteen closed unit squares, pairwise disjoint interiors (contact allowed), inside the closed container [0,L]², L ≤ V = 11689/2500.
  - Every square has width |cos t| + |sin t| ≤ w0 = 5479/5000 (tilt ≤ 5.7912°). Positions and tilts are otherwise free.
  - The disk is open, radius 1/2, inside [0,L]².
- **Statements:**
  - **Theorem R3:** in this domain, no disk of radius 1/2 inside [0,L]² is disjoint from all the interiors.
  - **Corollary M:** every packing with L ≤ V has at least two squares of width > 5479/5000.
  - **Lemma D (structure):** take widths ≤ w0 and L < 2A+3ℓ, with A = w0 − (w0²−1)/2 and ℓ = 1 + w0 − w0². Then there are 16 distinct squares Q_kj with (T_k×A0_j) ∪ (A0_k×T_j) ⊆ int Q_kj, where T_k = (L−A−(4−k)ℓ, A+(k−1)ℓ) and A0_k = (L−5+k, k).
  - **Proposition R2 (weaker cross-check):** R3 with w0 = 1029/1000, by a corner-point argument.
- **Dependencies:** none. CM9, RP3 and RP4 are not used.

## Task 1: falsification searches (floats, discovery only)

**Runner and method.** `discovery/h16search.js` (Node) minimises L using:
- exact separating-axis penetration penalties for square pairs;
- exact square–point distance for the disk;
- exact containment.

It runs L-BFGS at fixed L, then continuation in L, then basin hopping with adjacency-changing moves.

**Modes.**
- `disk`: 16 squares with tilt ≤ t_W plus a free disk.
- `sq17`: 16 such squares plus an actual 17th square of width ≥ W (a real m = 1 packing search).

**Start families.** cross, tiltblocks, crosstilt, stagger, rows (4-4-4-4, 5-4-4-3 and similar, with the disk in a row gap), random, diskwall, diskcorner, e1derived.

**Budget.**
- 21 batches in total.
- Seeds 11/12/13 and 21/22/23 at 240 s per family.
- Seeds 41/42/43 at 400 s each for random, rows and tiltblocks.
- About 5,530 s wall overall.
- Records are in `campaign/*.json` and `campaign/*.log`. `campaign/CAMPAIGNS.json` summarises them in the master campaign schema: seeds, per-start best L, stop reasons, residual convention.

Best L per family (floats):

| Family | disk mode | sq17 mode |
|---|---|---|
| cross | 4.7071069 | 4.7071070 |
| crosstilt | 4.7071068 | 4.7071070 |
| tiltblocks | 4.7071068 | 4.7071072 |
| stagger | 4.7071069 | 4.7071069 |
| rows | 4.7071068 | 4.7071071 |
| random | 4.7071068 | 4.7071069 |
| diskwall | 4.7071068 | 4.7071068 |
| diskcorner | 4.7071069 | 4.7071070 |
| e1derived | 4.7071098 | 4.7071069 |

**Outcome.**
- Every optimum is a 4×4 grid with one column gap and one row gap of width about 1/√2, at L ≈ 4 + 1/√2. The cross is the case with both gaps central.
- The disk, or the 45° square in sq17 mode, sits where the two gaps cross.
- Squares away from the disk tilt up to 8.9° at no cost.
- No configuration reached L ≤ V, and no packing reached L < U. H16 is not refuted, and the FREEZE rule was not triggered.
- This has no lower-bound implication.
- Four optima were exported exactly (`controls/exact_disk_*.json`, via `export_exact.py`). `h16_exact.py` verifies them as valid 16+disk configurations at L ≈ 4.7071074 > V.

## Proof (H16.tex; lemma letters as in the compiled PDF)

- **Lemma A (chord).** A unit square of width w has open vertical chords of length ≥ 1 over a centred interval of abscissae of length ℓ(w) = 1 + w − w². This uses the chord formula (w/2 − |v|)/(sin t cos t) and 2 sin t cos t = w² − 1.
- **Lemmas B and C (grid covering).** Take a tight x-quadruple (x1 < A, x4 > L−A, gaps < ℓ) and a loose y-quadruple (y1 < 1, y4 > L−1, gaps < 1).
  - Every square contains one of the 16 grid points in its interior. Its good interval has length ℓ(w) ≥ ℓ, right end ≥ A(w) ≥ A and left end ≤ L−A, because w/2 ≤ c_x ≤ L−w/2; the chord there has length ≥ 1.
  - With 16 squares and 16 points, this forces a bijection. The same holds with x and y swapped.
  - T_k and A0_k are exactly the sets of k-th entries of tight and loose quadruples.
- **Lemma D (structure).** The open rectangles T_k×A0_j and A0_k×T_j are connected and covered by disjoint open interiors, so each lies in one interior. They meet in T_k×T_j, so a single square Q_kj contains the octagon O_kj. The 16 squares Q_kj are distinct.
- **Lemma E (combined point).** If P and P′ lie in a square with edge normals u, u′, then (P·u)u + (P′·u′)u′ also lies in it.
  - Applied to octagon vertices, this puts into Q_kj the corners of the octagon's tilted bounding box.
  - At tilt 0 these corners are the corners of A0_k×A0_j, and they move only O(|sin θ|) as the tilt changes.
  - This is the new mechanism. R2's corner points lose the full shrinkage of T_k against A0_k whatever the tilt.
- **Lemma F (junctions).** If all T-gaps are shorter than 1, the centre p of a free disk has p_x and p_y outside every A0_k; otherwise a vertical diameter would meet some A0_k×T_m. So p lies in a junction G_i×G_j.
- **Theorem R3.**
  - Reduce to L = V by inclusion.
  - At w0 = 5479/5000: 2A+3ℓ−V ≈ 2.89·10⁻⁴ > 0, and the T-gaps are 0.99512, 0.89473 (three times) and 0.99512, all < 1.
  - Tilt is parametrised by the half-angle tangent, |h| ≤ h0 = 8101/160159 (checked exactly: width(h0) ≥ w0), split into 32 subintervals. On each, s² and sc are enclosed by monotonicity.
  - q − Z = (a1 + (b1−a1)s² + (a2−b2)sc, b2 + (a2−b2)s² + (a1−b1)sc) is enclosed in rational boxes.
  - All 25 junctions are covered by 88 cells. For each cell there is a (k, j, corner) with max |cell point − box point|² < 1/4 on every tilt interval, checked exactly.
  - So the disk would contain a point of Q_kj, a contradiction.
- **Corollary M.** If 16 squares have width ≤ w0, the inscribed disk of the 17th square is a free disk, which R3 excludes.

## Reproduction

From the repository root. Python 3.12 standard library, exact Fractions, each run under 5 s.
- `python teams/team-b/runs/20260923-01/h16/r3_certificate.py` → `R3 CERTIFICATE PASS`
- `python teams/team-b/runs/20260923-01/h16/controls/random_control.py` → `RANDOM CONTROL PASS`
- `python teams/team-b/runs/20260923-01/h16/r2_certificate.py` → `R2 CERTIFICATE PASS`
- `python teams/team-b/runs/20260923-01/h16/h16_exact.py selftest` → `H16 EXACT SELFTEST PASS`
- `python teams/team-b/runs/20260923-01/h16/h16_exact.py disk teams/team-b/runs/20260923-01/h16/controls/exact_disk_cross_s11.json` → `VALID 16+DISK CONFIGURATION (L > V)`
- Discovery replay (floats, time-budgeted, not bit-reproducible): `cd teams/team-b/runs/20260923-01/h16/discovery && node h16search.js disk cross 11 100000 20 240 ../campaign/disk_cross_s11.json`

Every certificate decision is an exact rational inequality. Floats are used only to choose which vertices and candidates to try, and any choice is valid.

## Adversarial checks

- **Cross at L = 4 + 985/1393:**
  - It is an exact valid 16+disk configuration, and every necessary condition holds.
  - The certificate correctly fails there at w0 = 1.
  - It passes at L = 4.707, 4.706 and 4.70 with w0 = 1, which recovers Lemma AX.
- **Four exact tilted 16+disk configurations** at L ≈ 4.7071074, with maximal widths 1.02907, 1.03115, 1.07968 and 1.00022: every necessary condition holds.
- **40 seeded random exact configurations** at L = V (rows or columns with independent offsets, rational tilts ≤ t0): Lemmas C, D and E hold. A mutation test (loose sets enlarged by 0.03) is detected.
- **E1V** (exact, at L = V): 7 squares of width > W > w0, consistent with Corollary M. R3 applies to no 16 of its squares.
- **Withdrawn:** the earlier LOC claim (all junctions except the middle one excluded at w = 53/50). Its certificate fails at junction (1,2).
- **Steps to attack first:**
  1. Lemma C's endpoint claims.
  2. Lemma D's connectedness step.
  3. The enclosure of q − Z and the monotonicity of s² and sc.
  4. The h0 bound.
  5. The T-gap computation in Lemma F.

## Coverage gained and exact remaining gap

**Gained (unconditional):**
- H16 for tilts ≤ 5.79°, up from tilt 0 (Lemma AX).
- Every packing with L ≤ V has at least two squares of tilt > 5.79°.
- A reusable 4×4 labelling with plus-shaped octagons, together with the tilted-bounding-box mechanism (Lemma E).

**Remaining gap:**
- H16 when some square has tilt in (5.79°, 9.03°]. Equivalently, packings with L ≤ V that have at least two squares of width > 5479/5000 but at most one of width > W.
- The method's limit is where the sets T_k become empty, at w ≈ 1.095877 (tilt 5.796°). Chord-threshold variants cannot reach W.
- CM9X targets T1 and T2 were not addressed.
- Reopen only with a mechanism that works for squares tilted more than 5.8°, for example area or waste accounting for tilted squares.
