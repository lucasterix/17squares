# AUDIT — bit-audit-check: non-author check of the Team B bit-audit of BIT_COMPLEXITY.tex

- **Auditor.** Team B `bit-audit-check`, run 20260924-07 (wave 14), section `## bit-audit-check` of
  `prompts/adversaries.md`, task B-20260924-010 rev 5. I did not author BIT_COMPLEXITY.tex (master),
  ROTATION_ARCS.tex, the Q4 software, the partial read `ca2dd00` or the bit-audit.
- **Evidence level.** A Team B non-author check of a non-author audit. It is not master acceptance.
  The bit-audit's statements are treated as data.

## Inputs

| File | Identity (sha256 of LF bytes) |
|---|---|
| `teams/team-b/runs/20260924-07/bit-audit/AUDIT.md` (working copy, not yet committed) | `2561a04b399e64e8dedebbd7cba970dc73dfeeabea0bca0e154e35a1e15133d5` |
| same dir: `bitsize_symbolic.py` / `bitsize_empirical.py` / `counts_check.py` | `d12470a5…` / `e475509e…` / `bff183ed…` |
| same dir: `bitsize_symbolic_out.json` / `bitsize_empirical_out.json` / `checkpoint.json` | `14b2b906…` / `a149e4e1…` / `cd466c9e…` |
| `research/master/quartic-complexity-20260924/BIT_COMPLEXITY.tex` at `7779d0f` and at `origin/main` `712d8a27` | `493b301eb1f22cfe728c0d1f13f943a4842d45025f09814482ed092cae15c32e` (unchanged) |
| `research/master/spatial-structure-20260924/ROTATION_ARCS.tex` at `7779d0f` (Thm 8, lines 382–529) | `bcaef021…` |
| `research/master/free-square-q4-v2-20260924/solver.py`, `rational_poly.py` at `7779d0f` | `81d4ea3d…`, `67f6bb1e…` |
| `research/master/structural-admission-20260924/BIT_WORDING_REPAIR.md` (RR-044) at `7779d0f` | read in full |

## 1. Inventory of the bit-audit's findings

- **Verdicts.** Items 1–4 are all SOUND. There is **no FALSE, INCOMPLETE or SOUND-WITH-REPAIR verdict**.
  The bit-audit has no counterexample and proposes no repair of its own. I read all of AUDIT.md and
  checkpoint.json to establish this.
- **Other entries.**
  - O1 is an observation about the prototype.
  - E1 and E2 are optional editorial points.
  - The explicit separation constant C = 1625 is supplementary.
  - W1 and W2 are preserved from `ca2dd00` and RR-044. They are not new findings.

So the main instruction ("for every non-SOUND finding, check the counterexample, the missing step and
the repair") applies to nothing. I checked the supplementary entries and spot-checked item 1.

## 2. Verdicts

| Finding | Verdict | Basis |
|---|---|---|
| Non-SOUND findings | none exist | §1 |
| Spot-check of item 1 (reduction hypothesis, bit sizes), SOUND | **CONFIRMED** | own code, §3 |
| E2: the explicit bounds 16B+6 (P4), 4B+2 (det), 11B+5 (nx, ny) | **CONFIRMED** | §3, reproduced exactly per class |
| O1: the prototype's interval-Horner sign test needs O(B) refinements | **CONFIRMED** (correct; not load-bearing) | proof in §4 |
| Explicit C = 1625 (and the endpoint case) | **CONFIRMED** | derivation checked, and an exact integer check for B = 1..300 |
| W1/W2 preserved unchanged | **CONFIRMED** | W1 counterexample recomputed exactly; the RR-044 wording matches |
| E1: add references | **CONFIRMED** as an optional editorial point | not load-bearing. I did not re-verify the bibliographic details. The numbering the audit marks "from memory" must be checked before it goes into the note, as the audit itself says. |

I found no load-bearing objection.

## 3. Spot-check of item 1 — CONFIRMED

**Method.** I wrote `own_bitsize_check.py` myself. The rows come from the text of Thm 8, not from
the bit-audit scripts or solver.py.
- **Rows.**
  - Obstacle-owned: n·x ≤ n·b − k/2 − a(ε₁n·u + ε₂n·v)/2, with n ∈ {±(C,S), ±(−S,C)}.
  - Moving-owned: n(θ)·x ≤ n(θ)·b − a/2 − k(ε₁n·u_j + ε₂n·Ju_j)/2, with n(θ) ∈ {±u, ±v}.
  - Four walls with h = a(cos θ + sin θ)/2.
  - All sign patterns ε ∈ {±1}² are enumerated. Every row is multiplied by 2(1+q²).
- **Representation.** Exact integer polynomials in q and 17 symbols: A, L, and X, Y, K, C, S for
  three obstacle roles.
- **Integral form.** α = Σ_s (max exponent of s) and β = ⌈log₂ ℓ¹⌉, where ℓ¹ is the ℓ¹ norm of
  each q-coefficient of M·P after M clears the numeric denominators. Then every coefficient of
  M·∏d_s^{δ_s}·P is less than 2^{αB+β} whenever |n_s| ≤ 2^B−1 and 1 ≤ d_s ≤ 2^B−1.

**Results.** All exact; `own_bitsize_out.json`.

- **Case counts.**
  - 36 row kinds per role, including the walls.
  - 1,296 ordered pairs: 136 identically parallel and 1,160 nonparallel.
  - 41,760 triples.
  - Num = det·slack is divisible by 1+q² in every case, and the quotient P4 has q-degree ≤ 4.
  - 272 cases give P4 ≡ 0, where the test row coincides with a wall row of the pair. They are retained.
- **Per-class (α, β).** They coincide exactly with the bit-audit's `bitsize_symbolic_out.json`:
  - P4: (16, 6) for FF|F, FF|R, FR|F, FR|R, RF|F, RF|R and RR|F, and (11, 4) for RR|R;
  - det: FF (4, 2), FR and RF (2, 1), RR (0, 1);
  - nx, ny: (11, 5) in every class.
  - Hence the coefficient bounds are 16B+6, 4B+2 and 11B+5, for every B ≥ 1.
- **Coinciding obstacles, computed explicitly.** I did not rely on the merge argument. The
  identifications 2=1, 3=1, 3=2 and 2=3=1 were substituted and recomputed:
  - 27,648 + 32,768 + 32,768 + 24,576 merged triples were checked;
  - pairs that become parallel were discarded;
  - the merged maximum is α ≤ 13 and α+β ≤ 19;
  - the merged centre formulas stay within their bounds.
- **Analytic confirmation, and why the bound is independent of m.**
  - The Cramer numerator is the 3×3 determinant det[[N₁ₓ, N₁ᵧ, T₁], [N₂ₓ, N₂ᵧ, T₂], [N₃ₓ, N₃ᵧ, T₃]].
    Each of its terms takes exactly one entry from each row.
  - Each role symbol occurs in only one row. A and L occur only in the T-column. Each row entry has
    degree ≤ 1 in every symbol.
  - Hence P4 is multilinear in the 17 symbols for distinct roles. The code confirms that every
    symbol's maximum exponent is 1.
  - So α equals the number of symbols present, which is ≤ 16. L enters only through a wall, and a
    wall occupies a role slot.
  - The case list does not involve m. Any event polynomial involves at most three obstacles.
- **The paper's forms (3) and (4).** For mixed pairs, P4 equals +8W²·[(3), (4), or the affine
  comparison times D] exactly in (fixed, rotating) order, and −8W²·[…] in the reverse order.
  - Fixed tests: 6,336 + 6,336 cases (the 64 + 64 identically zero cases are excluded).
  - u-axis tests: 2,560 + 2,560.
  - v-axis tests: 2,560 + 2,560.
  - The bit-audit's 6,400 fixed-test cases include those 64 zeros, so the counts are consistent.
- **Numeric instances** (exact).
  - Setup: 185 randomly sampled triples, with random and extreme inputs (n = ±(2^B−1),
    d ∈ {1, 2^B−1}), for B ∈ {1, 3, 8, 32, 64}.
  - The integral form matches M·∏d^δ times the rational value.
  - Maximum bit lengths against the bound 16B+6:

    | B | max bits (integral form) | bound 16B+6 |
    |---|---|---|
    | 1 | 6 | 22 |
    | 3 | 44 | 54 |
    | 8 | 122 | 134 |
    | 32 | 506 | 518 |
    | 64 | 1017 | 1030 |

  - The bound is respected, and it is nearly attained at extreme inputs.
- **Sector claims of 1a.**
  - Tested on 404 exact rational unit frames: the 4 axis frames and 400 random Pythagorean frames.
  - Every mixed determinant det(n, W·u or W·v) and every support-sign quantity n·(W·u), n·(W·v)
    vanishes in (0,1) only at the split q\* = s_r/(1+c_r) of the quarter-turn-reduced frame.
  - Wall determinants never vanish in (0,1).
  - The check is not vacuous: for t = 1/3 the root is q\* = 1/3.
- **Sector endpoints.** For every B ≤ 128, the numerator of s/(1+c) is < 2^{2B} and its
  denominator is < 2^{2B+1}.

## 4. O1 — CONFIRMED (supplementary)

The prototype's `sign_at` refines α's isolating interval X = [lo, hi] ⊂ [0, 1] until an exact
rational interval-Horner enclosure of p excludes 0.

**Width lemma.**
- Let I_d = {p_d} and I_k = I_{k+1}·X + p_k.
- Since X ⊂ [0, 1] and every element of I_{k+1} has modulus ≤ m_{k+1} := Σ_{i>k}|p_i|, we get
  width(I_k) ≤ width(I_{k+1}) + m_{k+1}·w.
- Hence width(I_0) ≤ w·Σ_i i|p_i|, and I_0 contains p(α).

**Lower bound on |p(α)|.**
- The ratio |p(α)| / Σ i|p_i| does not change when p is rescaled, so take p primitive.
- If p(α) ≠ 0, then |p(α)| = |lc|·∏|α − β_i| ≥ 2^{−4CB}, by the note's Lemma. This applies because
  α is a root of an O(B)-bit polynomial of degree ≤ 4 from the same pair.

**Conclusion.** Each refinement halves w, so O(B) refinements suffice. This matches the bit-audit's
three-line argument, and it concerns the prototype only.

**C = 1625.**
- The squarefree part has d ≤ 8, the product height H < 5·2^{2h} and h = 16B+6.
- The discriminant argument gives |z_i − z_j| ≥ H^{−7}(2(1+H))^{−27}.
- For B = 1..300 I checked exactly that H^7(2(1+H))^{27} ≤ 2^{68h+129} ≤ 2^{1625B}.
- In the endpoint case, with the linear factor of 2B+1 bits, H^4(2(1+H))^9 ≤ 2^{1625B}.

**W1.** For r = (4q−1)(4q−3) and p = 4q−3, gcd(r, p) = 4q−3 is nonconstant, yet p(1/4) = −2.
Confirmed; this is the preserved `ca2dd00` counterexample, unchanged.

## 5. Replay of the bit-audit's scripts

- I ran copies of all three scripts in a scratch directory, not in `bit-audit/`, so its outputs
  were not overwritten. `GIT_DIR` pointed to this clone's `.git` for `git show 7779d0f:`.
- Results: `BITSIZE_SYMBOLIC PASS`, `BITSIZE_EMPIRICAL PASS` and `COUNTS_CHECK PASS`.
- Both JSON outputs are identical to the delivered files, except for the timing fields.

## 6. Remarks (not load-bearing)

- **Uncommitted files.** The bit-audit files were still uncommitted working copies (LF) when I
  checked them. The hashes above are of those bytes. After the spawner commits them, the hashes
  should be re-quoted from the committed blobs.
- **Downloaded PDF.** The bit-audit's process note about the auto-saved arXiv PDF is a matter for
  the spawner. I did not examine it.
- **My own process.** I ran one `git fetch -q origin`. It moved the remote-tracking ref `origin/main`
  from `f0b6c18a` to `712d8a27` and changed no branch, index or working-tree file. It is disclosed
  here because the rules allow only read-only git. The object is byte-identical at both commits.

## 7. Consequence

- **Classification.** Verification (Absicherung) of an audit. There is no new mathematics.
- **Bounds.** Unchanged: 461300/99853 < s₁₇ ≤ U. The k = 7 residual is not affected.
- **Decision.** Nothing blocks the bit-audit's proposal: admit BIT_COMPLEXITY.tex with W1/W2
  (RR-044), with E1/E2 optional; any E1 citation numbers are to be verified first. Stop; no
  follow-up task.

## Replay

From `teams/team-b/runs/20260924-07/bit-audit-check/`, never with -O:

- Run `python own_bitsize_check.py`. It takes about 20 s, and its last line is
  `OWN_BITSIZE_CHECK PASS`.
- It writes `own_bitsize_out.json`. The `seconds_*` fields vary, so the file hash varies with
  them.
- It uses stdlib only, exact integers and Fractions, and explicit raises (no assert).
