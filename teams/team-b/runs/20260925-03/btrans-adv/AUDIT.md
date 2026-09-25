# btrans-adv AUDIT: B-20260925-013 rev 1 (queue rev 33)

**Scope.**
- Object: `87a2db0a:.../btrans/`. Frozen input: `663c7194`, tex lines 479–719.
- I authored neither. I did not read `btrans_controls.py`.
- My own script `adv_btrans.py` (exact Fractions) checks, for every control:
  - squares are interior-disjoint (zero-area intersection) and inside the container;
  - the triangulation tiles K, has the Euler count and satisfies the Delaunay angle condition;
  - q(T) ≥ 1/2 and the transfer identity hold;
  - all clipped areas are computed exactly.
- All checks pass.

## Step 1
btrans reported no non-SOUND finding.
- **(a) SOUND. My spot-check: subtraction direction with collinear boundary centres. CONFIRMED.**
  - Own derivation: point reflection bisects Q_p, and (Q_p∖K)∩F = Q_p∩F.
  - Control R1: a rotated (4/5, 3/5) collinear boundary centre, with B = 1/6.
  - Its clipped half-square is 11/24 = 1/2 − f.
  - |C∖K| = 37/4 ≥ 59/24.
- **Cap c < 4 necessary (C4). CONFIRMED.**
  - The example is legal: the squares touch, and L = 3 + d.
  - B = (d²−1)/(4d) holds exactly.
  - It extends to c > 4.
- **Derivatives, path, cot step, nondegeneracy. CONFIRMED.** Penalty inequality exact on my controls.
- **(1,1,c) not realizable. CONFIRMED.** A separating axis gives c ∈ {2, 4}.

## Step 2
- **S2-i. CONFIRMED.** It is a regrouping that keeps E_{T_e}. The exact bound is ℓ_e < 2√2, not ≤.
- **S2-ii. CONFIRMED.** I re-derived the chord bound m_e, the Fubini step, disjointness and net_e. Exact controls:
  - C3;
  - R2: rotated apex, m = 5/4, ℓ = 2m;
  - R3: R2 off the wall. The apex term 3/16 is active: RHS 2489/180 → 9821/720.
  - Fubini is lossy when the apex square is rotated: strip 37/128 < mh = 40/128.
- **Domain and assumptions. CONFIRMED.** Quantifiers and domain are stated. No E1 exclusion, no b ≤ 4 assumption, no uniform boundary sum.
- **C2. Legal and Delaunay. Values match exactly.**
  - NEEDS-REPAIR (wording). "S2-ii holds with equality" is true only per edge: net_e = f_q.
  - The apex term is 0 in C2, so S2-ii equals S2-i there. C2 does not exercise the new term.
- **C3 / P\*. CONFIRMED.** 1/4 > 0 = f_q. But P\* was self-proposed and fails for any apex square away from the wall, so this obstruction carries little information.
- **"New information". Partly CONFIRMED.**
  - Real: the apex protrusion into C∖K.
  - Only the apex orientation enters. The two gap-end orientations are unused.
  - "Absorbed exactly" holds only as the limit h → 0 at fixed triangulation. NEEDS-REPAIR: label it heuristic.
- **Remaining gap 2.** A shared apex can still serve one of its S-edges.

## Overclaim
- None found: no scalar bound, no k = 7 claim, no n = 17 exclusion.
- 23099/5000 matches local `origin/main`.

## Verdict
- **Step 1: SOUND, confirmed.**
- **Step 2: valid, with 2 wording repairs.** Candidate pending master review.

## Resources
- CPU: 0.047 + 0.047 s for the script; under 1 s in total.
- 1 process.
- Elapsed 04:20:04Z–04:27Z.
- PENDING: none.
