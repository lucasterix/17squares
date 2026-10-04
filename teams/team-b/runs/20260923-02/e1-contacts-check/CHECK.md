# CHECK — e1-contacts-check (non-author)

Provenance: transcribed by the Team B spawner from the final reply of `e1-contacts-check` (wave-5 workflow `wf_eb7965eb-8f4` (queue revision 4, 2026-09-23/24)); report `.md` writes are blocked for subagents.

## e1-contacts-check: verdict on TEAM-B-R02-E1CONTACTS

**Overall: SOUND-WITH-REPAIR.** I recomputed every mathematical claim myself and all of them hold. Two repairs are needed, both in wording, and one side remark is uncertified.

- **Contacts (C1–C4) and indexing:** SOUND. There are exactly 22 closed contacts and 29 (vertex, wall) incidences, with no near-contacts. The smallest gap is at (4,5), 0.0231613031297126823735. The (4,13) gap is exactly 3/125. Active faces and first-order options match the producer: 8192 raw selections and 512 distinct ones. The index map is the identity for the 60-digit data, cons-e1local, rti and the archive.
- **22 vs 24:** SOUND. The first-line zero-margin count (ZM) is 24, adding (1,9) and (12,14); for both, the gap is exactly L−2. The any-line count (ZA) is 30. My code rebuilds all 136 pair lines of the archive's `exact_certificate.txt` byte for byte.
- **Other versions:** SOUND. E1R, E1V, E1V-5, E1V-78, TI-S1/S2, E1p and E1pp all match, with slide ranges and flexes rebuilt from their stated definitions.
- **Stress claims:** SOUND in substance. I verified all 512 certificates with my own row gradients, my own exact null motions and my own interval solve. Ranks, dimensions, zero rows and the 5.157e-3 lower bound all agree. SOLUTION.tex's "dimension 12" is confirmed as 62 minus rank 50.
- **Repair 1:** "exact stress" should say "a stress whose existence is proved by interval enclosure (the multipliers are enclosed, not exact values in K)".
- **Repair 2:** "partly stressed when it uses y = 1" is wrong for F3(6), where all four rows (two (6,9) rows, two floor rows) are stressed. It holds only for F1(9).
- **Uncertified:** "SOLUTION.tex's 43 and cons-e1local's 42 are vertices" is INCOMPLETE. The 42-row support is linearly independent (proved by a nonsingular 42×42 minor), which is consistent with a vertex, but no exact stress is certified. There is no data in the repo for SOLUTION.tex's 43.

**Replay** (use `python -B` so no `__pycache__` is written):
- `chk_inventory.py` → `E1 INVENTORY CHECK: PASS`, about 2 s
- `chk_versions.py` → `VERSIONS CHECK: PASS`, about 4 s
- `chk_stress.py` → `STRESS CHECK: PASS (512 selections)`, about 5 s
- The producer's `e1_contacts_exact.py` also passes when rerun (15.8 s). I did not rerun its 16-minute `stress_all.py --verify`, because my own check covers the same 512 certificates.

**Attack first:**
1. My null-motion list per (6,9) option, in `chk_stress.py` (`base_null` / `extra_null`).
2. The row-sign convention (Σλ∇g = e_L with wall rows L − P).

**Gaps:**
- Second-order and local optimality remain open.
- rti's inputs are uncommitted, and so is the producer's directory. Their hashes are recorded in `checkpoint.json` and should be pinned at commit.

---

# CHECK — e1-contacts-check (non-author check of teams/team-b/runs/20260923-02/e1-contacts)

## Object, inputs and provenance
- **Object:** claim TEAM-B-R02-E1CONTACTS (status candidate). The producer directory was untracked at check time; sha256 prefixes: E1_CONTACTS.json 39637f7b9a57c82c, stress_all.jsonl ba0886be2c0b8951, STRESS_ALL_SUMMARY.json 979df979620deed5, claim.json 67f3bb22b601bd81, e1_contacts_exact.py 5d62d19f8f78ba1d. HEAD during the check was 445a0e0.
- **Archive inputs:** the working copies equal the c317736 bytes: root_exact2.py 46f7e8c6…, candidate_data.json 3928c7e5…, exact_certificate.txt f9944ade….
- **cons-e1local:** analysis/e1_contacts.json at bbbf6ce (0afaaf52…), plus e1_firstorder.json.
- **rti:** uncommitted; kfield.py 00b51ed9… and contacts_inventory.py 3c43cd0e… match the producer's quoted hashes. logs/contacts_inventory.log was read as data.
- **No imports:** none of the producer, rti or cons-e1local code was imported. Their output files were read as data only. `stress_all.jsonl` was used only as untrusted hints (basis, non-basic rationals, motion d), and each hint was re-verified.

## Method (independent of the producer's)
- **Building E1:** my own AST evaluator of the root_exact2.py formulas (no exec/eval).
- **Exact arithmetic:** my own K = Q[t]/(P_t) with integer numerators. P_t is monic with integer coefficients, so reduction stays in the integers. An element is zero only when its representative is zero, so irreducibility is not needed.
- **Root:** t0 is unique in [3/8, 1/2] by an exact Sturm sequence, a different proof from the producer's P_t' > 0. It is enclosed to 2^-1400 by exact integer bisection.
- **Signs and gaps:** 1400-bit fixed-point interval Horner with outward rounding. This differs from the producer's mean-value bound at 2^-400.
- **Cross-check:** a direct interval evaluation of the unreduced formulas agrees with the K representatives, with 0 mismatches.
- **Geometry and gradients:** my own derivation (`chk_geom.py`). The gap is γ = max over 8 faces of min over 4 vertices of n·(P−a)−1/2.

## Results and verdicts

1. **C1 — SOUND.** Exactly 22 pairs have γ = 0: (0,5) (0,8) (0,10) (0,14) (1,7) (2,6) (2,9) (3,6) (3,8) (3,13) (3,15) (4,8) (4,16) (5,16) (6,9) (7,8) (7,10) (7,15) (11,12) (11,16) (12,13) (12,16).
   - Closed intersections: 9 segments (the 5 tilted flush pairs and the 4 axis flush pairs), 2 points ((6,9), (12,16)), and 11 vertices strictly inside an edge.
   - E1 is admissible. c²+s² = 1 holds exactly, and 4.6755 < L < 4.6756.

2. **C2 — SOUND.** There are no pairs with 0 < γ < 1e-3. The smallest gaps are:
   - (4,5): 0.0231613031297126823735
   - (4,13): exactly 3/125, since the achieving margin minus 3/125 is the zero element
   - (9,13): 0.0240519264565029441231
   - (3,7): 0.0394691039278073135492
   - then (0,4) 0.08 and (8,13) 0.104

3. **C3 — SOUND.** Containment gives 243 strict and 29 zero wall margins. The 29-incidence list equals the producer's, cons-e1local's and rti's. The smallest nonzero wall margin is 0.5832845046836704, at square 0, v2, y = L.

4. **C4 — SOUND.** Active faces and tight vertices equal the producer's table and cons-e1local's.
   - Each flush pair lies on one line (same-line test done exactly); each corner pair spans two lines.
   - Option merging uses exact row equality: the 4 axis flush pairs have 1 option each, the 5 tilted pairs 2 each, the 2 corner pairs 4 each.
   - That gives 8192 raw selections and 512 first-order-distinct ones.

5. **Indexing — SOUND.**
   - The 60-digit data match E1 in K under the identity map to 4.935e-60, and |t0(data) − t0| ≤ 1.4e-61.
   - cons-e1local's tight pairs, faces, vertices and walls are equal under the identity map, and so is rti's E1 block (CI 22, ZM 24, ZA 30, walls 29).
   - Face order F0..F3 matches the archive's u+, v+, u−, v−. The archive's vertex order is my 2, 3, 0, 1.
   - E1R and E1V map to E1 by nearest centre as the identity (max distance 1.25e-4).

6. **22 vs 24 — SOUND.**
   - ZM (the first weakly separating face, owner i then j, has an exact zero) gives 24 = 22 + (1,9) + (12,14).
   - For (1,9) the first face is F0(sq1), the line x = 1, with sq9's v0 and v3 at zero margin. For (12,14) it is F0(sq12), the line x = L−1. Both gaps are exactly 2.6755300936045509… = L − 2.
   - ZA gives 30 = 22 + (1,9), (2,16), (5,6), (6,11), (6,12), (9,15), (9,16), (12,14), with gaps from 1.1135 to 2.6755.
   - All 136 pair lines of exact_certificate.txt, including the "24 with a contact" line and "243 strict, 29 exact zeros", are rebuilt byte for byte. The explanation is therefore exact.

7. **60-digit data — SOUND.** Exact Fraction gaps: max |γ| over the C1 pairs is 7.498e-60, min γ over the other 114 pairs is 0.0231613, and max |margin(data) − margin(E1)| ≤ 1.286e-59. The 1e-40 threshold is therefore safe.

8. **Other versions — SOUND.** All were rebuilt from their stated definitions: E1V-5 dx equals V − max x; E1V-78's displacement equals the best projection gap of (7,8); TI slide ranges were computed with my own exact interval-union method; σ equals exactly the margin of a vertex of square 9 on the −u face of square 13.

   | Version | Result |
   |---|---|
   | E1R | 0 contacts, 0 walls, min gap 1.49453e-5 at (3,13), wall min 7.48e-6; the 22 E1 pairs have gaps 1.49453e-5 to 1.80071e-5 |
   | E1V | 0 contacts, 0 walls, min gap 1.49515e-5 at (2,6), wall min 7.37577e-6; the 22 E1 pairs have gaps 1.49515e-5 to 1.80327e-5 |
   | E1V-5 | 1 wall contact (square 5) |
   | E1V-78 | contact (7,8) |
   | TI-S1 | contact (9,13); slide range of 13: [−0.024070278, 0.024015310] |
   | TI-S2 | contacts (4,13), (9,13); slide range of 4 after S1: [−0.048085588, 0.023176601] |
   | E1p | 23 contacts = 22 + (9,13); σ = 0.0240519264565029 |
   | E1pp | 24 contacts = 22 + (9,13) + (4,13); g4 = 0.0480519264565029 |

9. **C5 stress — SOUND in substance, SOUND-WITH-REPAIR in wording.** For each of the 512 selections:
   - **Z side:** the producer's motion d satisfies d_L = 0 exactly, and ∇g·d ≥ 0 on every row, > 0 exactly on Z and = 0 on P (all checked in K).
   - **Null motions:** my own exact vectors are x2, the u-slides of squares 4 and 13, and then, by (6,9) option: {x9, y9, θ9}, {x9}, or {x9, the pivot (y9, θ9) = (1/2, 1)}. Each has G_P·d = 0 exactly, and their restriction to the dropped columns is diagonal and nonsingular.
   - **P side:** with the producer's non-basic rationals fixed, my interval Gaussian elimination (2^-256, every pivot excluding 0) encloses the unique basic solution, which is positive. The dropped equations then hold by orthogonality to the null motions.
   - **Partition:** P and Z partition the rows.
   - **Results by (6,9) option:**

     | Option | \|P\| | rank G_P | Dimension of stress set |
     |---|---|---|---|
     | F0(6) | 54 | 46 | 8 |
     | F3(6) | 58 | 48 | 10 |
     | F1(9) | 56 | 47 | 9 |
     | F2(9) | 54 | 46 | 8 |

   - **Zero rows:** each Z set depends only on the (6,9) option and matches the producer's. The rows zero in every stress of every selection are the two (2,9) rows and square 2's two x = 0 walls. The smallest lower bound on a basic multiplier is 5.157e-3.
   - **σ0:** 54 rows stressed, 8 zero, dimension 8. The full G for σ0 has rank 50 (the u4 and u13 null motions plus an interval-nonsingular 50×50 minor), which confirms "dimension 12" as 62 − 50 for the equations alone.
   - **Negative controls:** 5 mutated certificates are all rejected.
   - **Repair 1:** "exact stress" means that existence is proved rigorously by interval enclosure; the multipliers are enclosed, not exact elements of K. The wording should say so.
   - **Repair 2:** the phrase "partly stressed when it uses y = 1" is wrong for F3(6), where the (6,9) rows and floor rows are all stressed. It is correct for F1(9), where floor v0 and F1(9)←6 v1 are stressed. claim.json states this correctly.
   - **First-order conclusion:** SOUND as a first-order statement. The directional derivative of the max–min gap puts every linearised feasible direction in the union of the selection cones, and a stress rules out d_L < 0 in each cone.

10. **"SOLUTION.tex's 43 and cons-e1local's 42 are vertices" — INCOMPLETE.** This claim is not load-bearing.
    - The 42-row support of cons-e1local's numerical stress is linearly independent (interval-nonsingular 42×42 minor). A stress on that support would therefore be a vertex, but no exact stress on it is certified.
    - SOLUTION.tex gives no multipliers in the repo. It says 43 in prop:stress and 44 in its errata section, while its reported sum (5.236365508) and minimum (0.004984478) equal cons-e1local's 42-support stress to 10 digits. The count is unresolved.

## Remaining gap
- First order only: nothing is said away from E1 or at second order (sliders 4 and 13, rattler 9).
- rti's files and the producer's directory must be committed before this check can cite immutable producer commits.

## Files
All in `teams/team-b/runs/20260923-02/e1-contacts-check/`:
- chk_kfield.py
- chk_geom.py
- chk_inventory.py
- chk_versions.py
- chk_stress.py
- inventory_check.json
- stress_check.json
- checkpoint.json
