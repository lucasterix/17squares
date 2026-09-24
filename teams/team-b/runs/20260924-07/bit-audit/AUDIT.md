# AUDIT — BIT_COMPLEXITY.tex (bit-time supplement to FREE-SQUARE-Q4), complete non-author audit

- **Auditor.** Team B `bit-audit`, task B-20260924-010 revision 5, queue revision 22 (`7779d0f`),
  brief `research/master/watchdog-review-20260924-06/TEAM_B_NEXT.md`. I authored neither the object
  (master), ROTATION_ARCS.tex, the Q4 software, nor the earlier Team B partial read.
- **Object.** `research/master/quartic-complexity-20260924/BIT_COMPLEXITY.tex` at `origin/main`
  `7779d0f`, sha256 `493b301eb1f22cfe728c0d1f13f943a4842d45025f09814482ed092cae15c32e`. This is
  **unchanged** from the file of the earlier partial read (`493b301e…`), and it matches
  MANIFEST.json. Last change: `1a66aa9b`. No difference to name.
- **Relation to the partial read.** `teams/team-b/runs/20260924-06/rotarc-audit-check/ADDENDUM_ITEM7_v2.md`
  (`ca2dd00`, sha256 `69298b5e…`) stays a separate record. It checked steps S1–S11 of lines
  31–118. This audit adds the parts it did not check: the reduction hypothesis as geometry and
  arithmetic (item 1), and the cited standard facts (item 2). Items 3 and 4 complete the record.
  W1 and W2 are preserved as stated there and in the master's `BIT_WORDING_REPAIR.md` (RR-044).
  They are not re-derived or counted here.
- **Evidence level.** Team B non-author audit. This is not master acceptance. No git mutation.

## Inputs (read-only; committed bytes)

| File | Commit | sha256 |
|---|---|---|
| quartic-complexity-20260924/BIT_COMPLEXITY.tex | 7779d0f | 493b301eb1f22cfe728c0d1f13f943a4842d45025f09814482ed092cae15c32e |
| quartic-complexity-20260924/ERRATUM.md | 7779d0f | 86e7d45ce8b71ea9863ee40cdbe4c3ebce6162d487533ef88448a0298aaa9180 |
| quartic-complexity-20260924/REPORT.md | 7779d0f | 79a3b548b093b6188c66edc2240f4c06fc892a69c3b9af33e9211761272b8fc6 |
| structural-admission-20260924/BIT_WORDING_REPAIR.md | 7779d0f | 4eedb1dab0754b0b92aedbcc1c8c5167e2596b003fca4752e70204b7ba8bfe4d |
| spatial-structure-20260924/ROTATION_ARCS.tex (Thm 8 = `thm:quartic`, lines 382–529) | 7779d0f | bcaef0212d73345e0d97af418f2c5279f1defc2e967f4dd279f5f25b3db4428f |
| free-square-q4-v2-20260924/solver.py (admitted, RR-046) | 7779d0f | 81d4ea3dca14aa62e2f37e825b20674caf8014648b042bfc1bf1f0db52139590 |
| free-square-q4-v2-20260924/rational_poly.py (admitted) | 7779d0f | 67f6bb1ec3272a313e47a956fcab59b7ab73ba4a7c8a89e6b85299cec1f2c3c2 |

All paths are under `research/master/`.

## Performed checks

- **Analytic reading.** I read all of BIT_COMPLEXITY.tex (lines 1–119), ROTATION_ARCS.tex lines
  32–51, 124–193 and 382–529, and the whole of solver.py and rational_poly.py.
- **`bitsize_symbolic.py`** (own code: stdlib, Fractions, explicit raises; about 60 s). It is a
  symbolic certificate over every row kind and every sector sign pattern (item 1b). The last
  line is `BITSIZE_SYMBOLIC PASS`, and the output is `bitsize_symbolic_out.json`.
- **`bitsize_empirical.py`** (about 65 s). An exact measurement on the admitted implementation.
  The code is loaded by `git show 7779d0f:…` and its sha256 is verified. Seed 20260925,
  B ∈ {8, 16, 32, 64}, m ∈ {1, 2, 4, 8}, 24 sampled line pairs per sector with all rows, and
  3 isolated pairs per sector. The last line is `BITSIZE_EMPIRICAL PASS`. This is supplementary
  evidence, not a worst case.
- **`counts_check.py`** (under 1 s). An exact integer consistency check of the counts for
  m = 0..200. The last line is `COUNTS_CHECK PASS`.
- **TeX.** BIT_COMPLEXITY.tex compiles with MiKTeX in the scratchpad: 2 pages, and no warnings on
  the second pass. I did not compare the committed PDF with the TeX.
- **Sources.** See item 2. Reading depth is stated there for each source.

## Verdicts

| Item | Verdict |
|---|---|
| 1. Reduction hypothesis: geometry and O(B) coefficients | **SOUND**. Explicit bound 16B+6, independent of m. |
| 2. Cited standard facts and their hypotheses | **SOUND**. The note gives no citations; editorial E1 adds them. |
| 3. Counts O((m+1)^5) queries, O((m+1)^4 log(m+2)) comparisons | **SOUND**, consistent with the ERRATUM and ca2dd00. |
| 4. Final polynomial bit-time statement | **SOUND** as stated, a conditional theoretical bound. Its exact scope is below. |

I found no FALSE or INCOMPLETE item and no load-bearing objection. The only repairs remain W1 and
W2, which are already versioned in RR-044.

## Item 1 — reduction hypothesis — SOUND

### 1a. The hypothesis (lines 17–29) against the frozen construction (Thm 8)

| Hypothesis clause | Frozen source | Check |
|---|---|---|
| O(m+1) rational sectors | lines 405–409 | At most one interior split per obstacle, q = s/(1+c) after quarter-turn reduction to c, s ≥ 0, so 1+c ≥ 1. There are at most m+1 open sectors. |
| O((m+1)^2) line pairs per sector | line 435 | At most 8m+4 lines, so C(8m+4, 2) pairs. |
| O(m+1) comparison polynomials per pair | lines 447–449, 504 | One per row, 8m+4 rows. |
| Degree ≤ 4 | lines 457–499 | Confirmed symbolically for all 41,760 triples (1b). |
| Bounded rational/polynomial operations from boundedly many inputs | (2)–(4) and Cramer | Each event polynomial depends on at most the three obstacles owning line 1, line 2 and the tested row, plus L and a. See 1b. |
| Identically zero comparisons retained | lines 500–501 | Yes. |
| Nonzero determinants have no zeros inside sectors | lines 452–459 | FF: the constant Δ = det(n₁, n₂). RR: ±1. Mixed: D = n·v(θ) vanishes only if u(θ) ∥ n, i.e. θ ≡ obstacle angle (mod π/2), which is a split point, or θ ∈ {0, π/2} for a wall normal, which is a chart endpoint. So D ≠ 0 on the open sector. |
| Sector endpoints handled by fixed-angle intersections | lines 507–510 | At the endpoint every support-sign quantity that changes sign is 0, so both adjacent sign choices give the same row. The endpoint rows have rational coefficients. |
| Decision = all roots + one rational sample per open cell | lines 503–507 | Yes. Signs are constant on open cells, and roots and contacts are retained. |

### 1b. Coefficient bit sizes — explicit, uniform in m

**Statement (audit, exact certificate `bitsize_symbolic.py`).**
- **Hypothesis.** Every input rational (L, a, and x_j, y_j, k_j, c_j, s_j) is n/d with
  |n| ≤ 2^B − 1 and 1 ≤ d ≤ 2^B − 1.
- **Rows.** For every sector, every line pair with det ≢ 0 and every tested row, write the rows
  exactly as solver.py does: in q = tan(θ/2), multiplied by D_q = 1+q².
- **Event polynomial.** The Cramer numerator num = t₂·det − t₀·nx − t₁·ny equals det·slack. It
  is divisible by 1+q². The quotient P4 has degree ≤ 4 in q.
- **Integral form.** Multiply P4 by M·∏_s d_s^{δ_s}. The resulting integer polynomial has all
  coefficients of bit length ≤ **16B + 6**.
- **Centre formulas.**
  - det, which carries Δ, respectively (1+q²)·D in the mixed case, has bit length ≤ **4B + 2**.
  - nx and ny have bit length ≤ **11B + 5**.
- **Sector endpoints.** s/(1+c) has numerator < 2^{2B} and denominator < 2^{2B+1}.
- **Per class** (walls count as F):
  - P4 has α = 16 for FF|F, FF|R, FR|F, FR|R, RF|F, RF|R and RR|F, and α = 11 for RR|R;
  - det has α = 4, 2 and 0 for FF, FR and RR;
  - nx and ny have α = 11 in every class.

**Proof.**
- **Symbols.** The coefficients of P4 are polynomials with rational coefficients in at most 17
  symbols: A, L, and (X, Y, K, C, S) for roles 1, 2 and 3. The script enumerates:
  - all 36 row kinds: 4 walls, 16 obstacle-owned kinds (2 axes × 2 signs × 4 sector sign
    patterns) and 16 moving-owned kinds (4 normals × 4 sector sign patterns);
  - all 1,296 ordered pairs, of which 136 are identically parallel and discarded;
  - all 41,760 triples.
- **Size bound.** For each q-polynomial, let δ_s be the maximal exponent of symbol s, M the lcm
  of the rational coefficient denominators, and l1 the maximal ℓ¹ norm of M·(q-coefficient).
  Each integer coefficient of M·∏ d_s^{δ_s}·P4 is a sum of terms M·c·∏ n_s^{e_s} d_s^{δ_s−e_s}.
  Its absolute value is therefore < l1·2^{B·Σδ_s} ≤ 2^{αB+β}, with α = Σδ_s and
  β = ⌈log₂ l1⌉. The script finds α ≤ 16 and β ≤ 6.
- **Coinciding obstacles.** Two roles may be the same obstacle; that case arises by substituting
  equal symbols. Merged exponents satisfy max(e+e′) ≤ max e + max e′. Merged coefficients
  satisfy |c+c′| ≤ |c|+|c′|. So substitution does not increase the bound.
- **Frames.** The frame relation c² + s² = 1 is not used, so the bound holds for any values.
- **Uniformity in m.** The case list does not depend on m. Every sector sign pattern is
  included. Hence the bound holds for every m, every sector and every pair.

**Cross-check with the paper's own formulas.** For mixed (fixed, rotating) pairs the script
verifies that the frozen forms (3) and (4) are identical to P4, as polynomials in q and all
symbols. The rotating axis is renamed u, as in the paper.
- Form (3) is checked in 6,400 cases.
- The affine case of (4), num = det·(c − σg), is checked in 2,560 cases.
- The other-axis case of (4) is checked in 2,560 cases.
- The paper's sign convention is (3) = D·(h·x − c), i.e. the numerator of the violation. That
  is consistent with "the sign of D is retained".

**Answer to "is O(B) per coefficient independent of m?"** Yes. The bound is 16B+6 for every
event polynomial, uniformly in m. The reason is exactly the one the note gives (line 34): each
expression involves at most three obstacles plus L and a, never a product over the list. B is a
per-number bound. The total input length is Θ((m+1)B), and "polynomial in m+1 and B+1" is
equivalent to polynomial in the input length.

**Alternative proof (qualitative, as the note intends).** For rationals,
log₂ H(x∘y) ≤ log₂ H(x) + log₂ H(y) + 1 for ∘ ∈ {+, −, ×, ÷}, where H(n/d) = max(|n|, |d|).
So a straight-line program of fixed length k maps inputs of height < 2^B to outputs of height
< 2^{2^k(B+1)}. This is O(B) because k is fixed by the construction.

**Empirical agreement** (`bitsize_empirical.py`, supplementary).

| B | 16B+6 | max primitive P4 bits over m ∈ {1, 2, 4, 8} | det bits | nx, ny bits | open-cell sample bits |
|---|---|---|---|---|---|
| 8 | 134 | 31 / 44 / 57 / 76 | ≤ 7 | ≤ 57 | ≤ 27 |
| 16 | 262 | 84 / 127 / 176 / 166 | ≤ 16 | ≤ 127 | ≤ 29 |
| 32 | 518 | 183 / 277 / 358 / 381 | ≤ 32 | ≤ 263 | ≤ 80 |
| 64 | 1030 | 370 / 612 / 793 / 806 | ≤ 63 | ≤ 560 | ≤ 73 |

- **Growth from m = 1 to m = 3.** At m = 1 all three roles are one obstacle, and at m = 2 at most
  two are distinct. From m = 3 on, only the maximum over more samples changes. All values
  respect the certificate.
- **Isolation.** The maximal isolation depth was 52 bisection levels, at B = 32 and m = 8.

### 1c. The admitted implementation reduces to the same polynomial queries

- **Rows.** Every solver.py row is (1+q²) times the paper row:
  - for fixed normals, the normal is (1+q²)n and the right-hand side is (1+q²)c(θ);
  - for rotating normals, U = (1−q², 2q) = (1+q²)u(θ).
  The symbolic script builds the rows exactly this way.
- **The raw numerator.** Consequently num_raw = (1+q²)·P4.
- **The determinant.** (1+q²) divides det_impl in all three classes:
  - FF: (1+q²)²Δ;
  - mixed: (1+q²)·det(n, U);
  - RR: ±(1+q²)².
- **Hence the reduced polynomial divides P4.** The solver's reduced event polynomial
  num/gcd(num, det) divides P4. The removed factor divides det/(1+q²), which has no root in the
  open sector (the solver asserts this). So the implementation's open-sector event roots are
  exactly the roots of P4 there.
  - This explains why its assertion "Quartic degree claim failed" cannot fire.
  - Check E3 confirmed divisibility for every one of 68,242 sampled polynomials. The same run
    isolated 405 distinct event roots over 188 pairs.
- **Bit length of the reduced polynomial.** Its primitive bit length is O(B), by the factor
  argument of the note's own Lemma proof (Gauss plus Cauchy).
- **Queries.** The implementation uses the note's query types:
  - Sturm-bisection isolation (`roots`);
  - equality by gcd plus a Sturm count on the overlap of isolating intervals (`cmp`);
  - zero test by gcd plus a Sturm count on the isolating interval (`sign_at`). This is exactly
    the W1-repaired rule.
  - sampling between refined intervals (`between`).

**Observation O1** (supplementary; not an objection to the note).
- **The difference.** In the nonzero case, `sign_at` refines α's interval until an
  interval-Horner enclosure of p excludes 0. It does not "isolate away from the roots of p and
  evaluate at a rational point" (note, lines 92–94).
- **Why the bound still holds.** The same O(B) bound applies:
  - If p(α) ≠ 0, write M·p for the cleared integer polynomial, with lc(M·p) = ℓ. Then
    |M·p(α)| = |ℓ|·∏|α − β_i| ≥ ∏ 2^{−CB} by the Lemma, so |p(α)| ≥ 2^{−O(B)}.
  - The enclosure width is at most w·Σ k|p_k| ≤ w·2^{O(B)} for an interval in [0, 1].
  - Hence O(B) refinements suffice.
- **Scope.** The note makes no claim about the software. If its bit bound is ever quoted for
  the prototype, this three-line argument should be added.

**Verdict item 1: SOUND.**

## Item 2 — cited standard facts — SOUND

The note cites no references; it says "elementary" or "standard". The table lists every fact it
uses, where it is used, the exact statement, a primary reference, and whether the hypotheses hold
at the point of use.

| # | Fact and exact statement | Where used | Hypotheses at use | Reference (reading depth) |
|---|---|---|---|---|
| F1 | **Cauchy bound.** If P = Σ_{i≤d} a_i X^i ∈ ℂ[X], a_d ≠ 0, then every root satisfies \|z\| < 1 + max_{i<d}\|a_i\|/\|a_d\|. **Proof.** For \|z\| > 1, \|a_d\|\|z\|^d ≤ H(\|z\|^d − 1)/(\|z\| − 1). | Lemma proof, lines 48–49 | P is an integer polynomial, so \|a_d\| ≥ 1 and \|z\| ≤ 1+H. **Met.** | A.-L. Cauchy, *Exercices de mathématiques* (1829). Attribution not re-read; the proof is supplied here. |
| F2 | **Gauss's lemma.** cont(fg) = cont(f)·cont(g) in ℤ[X]. Hence a primitive Q that divides P in ℚ[X] divides P in ℤ[X], so lc(Q) \| lc(P). | Lemma proof, line 50 | The squarefree part is made primitive (line 47). **Met.** | C. F. Gauss, *Disquisitiones Arithmeticae* (1801), art. 42; S. Lang, *Algebra*, rev. 3rd ed., GTM 211, Ch. IV §2, Thm 2.1. Numbering from memory, not re-read. |
| F3 | **Vieta.** Q = a∏(X − z_i) has coefficients ±a·e_k(z). So \|coefficient\| ≤ \|a\|·C(d,k)(1+H)^k. | Lemma proof, lines 51–52 | The note omits the factor a, which is harmless because \|a\| ≤ H. This is already implicit in partial-read step S2 and is not a new finding. **Met.** | Elementary. |
| F4 | **Discriminant.** For Q ∈ ℤ[X] of degree d ≥ 2 with leading coefficient a, a^{2d−2}∏_{i<j}(z_i − z_j)² = ± Res(Q, Q′)/a ∈ ℤ, and it is nonzero iff the roots are distinct. Integrality: the first column of the Sylvester matrix of (Q, Q′) is (a, 0, …, 0, d·a, 0, …)ᵀ, so a divides the determinant. Poisson: Res(Q, Q′) = a^{d−1}∏Q′(z_i). | Lemma proof, lines 54–61 | Q is squarefree and integral. d is bounded (≤ 8 for two quartics, ≤ 5 with a linear endpoint polynomial). **Met.** | J. J. Sylvester, *Phil. Mag.* 16 (1840) 132–135; Lang, *Algebra* Ch. IV §8. Section-level citation; the proof is supplied here. |
| F5 | **Squarefree part.** In characteristic 0, P/gcd(P, P′) has the same complex roots as P, all simple. | Lemma line 46; theorem line 77 | Rational coefficients. **Met.** | Standard (Lang, Ch. IV). |
| F6 | **Sturm's theorem.** Let P ∈ ℝ[X] be nonzero, with Sturm sequence the signed remainders of (P, P′), and let a < b be real numbers that are not roots of P. Then Var(a) − Var(b) is the number of **distinct** real roots of P in (a, b). This holds even if P is not squarefree. | Theorem proof, lines 81–85 | Rational endpoints that are roots are detected separately (line 82). The implementation asserts P(lo)·P(hi) ≠ 0 in `count`. **Met.** | J. C. F. Sturm, "Mémoire sur la résolution des équations numériques", *Bull. Sci. Férussac* 11 (1829) 419–425. Modern: Basu–Pollack–Roy, *Algorithms in Real Algebraic Geometry*, 2nd ed., Springer 2006, §2.2.2, pp. 52–57. Bibliographic data via Wikipedia's citation; the BPR theorem number was not verified. |
| F7 | **Rational straight-line size.** log₂ H(x∘y) ≤ log₂ H(x) + log₂ H(y) + 1, so a fixed-length program keeps O(B). | Lines 33–35 and 76–78 | The degree bound fixes the lengths of Euclid, squarefree reduction and Sturm sequences (≤ 8 divisions). **Met.** | Elementary (1b). |
| F8 | **Integer arithmetic.** n-bit +, − cost O(n); ×, ÷ with remainder cost O(n²) (schoolbook); Euclid takes ≤ 2n+2 division steps, because r_{i+2} < r_i/2; so gcd costs O(n³). | Line 79 | **Met.** | D. E. Knuth, *TAOCP* Vol. 2, 3rd ed. (1997): §4.3.1 (Algorithms A, S, M, D) and §4.5.3 (Lamé bound, "Corollary L"). Numbering from memory; the elementary bounds are given here. |
| F9 | **Sturm-bisection isolation with exact integer arithmetic runs in polynomial time.** | Lines 81–86 | Bounded degree. The depth is O(B) by the Lemma. **Met.** | L. E. Heindel, *J. ACM* 18 (1971) 533–548. Bibliographic data confirmed; not re-read. |
| F10 | **Equality and order of real algebraic numbers** by gcd plus isolating intervals, else by refining until the intervals are disjoint. | Lines 62–63, 86–88; W1 | This is the W1-repaired rule; the endpoints of the isolating intervals are not roots. **Met.** | R. Loos, "Computing in algebraic extensions", in Buchberger–Collins–Loos (eds.), *Computer Algebra*, Springer 1982, 173–187; G. E. Collins, R. Loos, "Real zeros of polynomials", ibid., 83–94. Not re-read. |
| F11 | **Continuity / intermediate value theorem.** A polynomial with no zero on an interval I has constant sign on I. | Lines 93–95 | Real interval. **Met.** | Elementary. |
| F12 | **Merge sort** uses ≤ n⌈log₂ n⌉ comparisons. | Line 100 | Every comparison is exact (F10). **Met.** | Knuth, *TAOCP* Vol. 3, §5.2.4. |

**Not used.**
- Subresultants and Sturm–Habicht sequences (Habicht 1948; Collins, *J. ACM* 14 (1967) 128–142).
  Their coefficient-growth bounds are unnecessary in fixed degree, where F7 suffices.
- Mahler's bound. For separable f ∈ ℂ[x] of degree n ≥ 2,
  sep(f) > √(3|D(f)|)·n^{−(n+2)/2}·M(f)^{−(n−1)}. Source: K. Mahler, *Michigan Math. J.* 11 (1964)
  257–262, as restated in Thm 1.1 of arXiv:2410.01126, whose HTML I read. This is a stronger
  alternative to the note's own discriminant argument, which is correct and self-contained.

**Explicit Lemma constant** (supplementary to W2, which is not re-derived).
- For two event polynomials of one pair, the heights satisfy H_i < 2^h with h = 16B+6.
- The product then has height H < 5·2^{2h}, and its squarefree part has degree d ≤ 8.
- This gives |z_i − z_j| ≥ H^{−7}(2(1+H))^{−27}, i.e. log₂(1/sep) ≤ 68h + 129 = 1088B + 537.
- So C = 1625 works for B ≥ 1. The sector-endpoint case (d ≤ 5) is smaller.
- The algorithm never uses C.

**Verdict item 2: SOUND.** Every fact is a correct classical result, and its hypotheses (degree,
squarefreeness, integrality after clearing denominators, non-root endpoints) hold where it is
used. Editorial E1: add the references above. Not load-bearing.

## Item 3 — counts — SOUND (consistency check only)

- **Procedure as written.** Per sector and pair:
  - there are ≤ 8m+4 rows and R ≤ 4(8m+4) roots;
  - there are ≤ 2R+1 candidates, each tested against 8m+4 rows;
  - there are ≤ m+1 sectors and C(8m+4, 2) pairs.
- **Constants** (`counts_check.py`, m = 0..200, exact). The checked ceilings are those of
  ca2dd00 Q1: 16640, 7168 and 256. The largest observed ratios are 16212.7 (sign queries per
  (m+1)^5), 2144.3 (merge comparisons per (m+1)^4⌈log₂(m+2)⌉) and 253.9 (event polynomials per
  (m+1)^4).
- **Fixed-angle endpoint work.** ≤ 512(m+1)^4 rational pair-row tests.
- **Consistency.** This agrees with the ERRATUM (O((m+1)^4) counts event polynomials only),
  lines 69–71 and 98–104, and the partial read's (b).
- **Not claimed by the note.** The partial read's incremental sweep, O((m+1)^4 log(m+2)) total,
  is a different procedure. The note does not claim it (RR-044 says the same).

## Item 4 — the final statement — SOUND

**What lines 66–74 claim, with quantifiers.**

The theorem is conditional on the reduction hypothesis. That hypothesis is the admitted
FREE-SQUARE-Q4 construction, which item 1 verifies.

There are absolute constants c, k such that the following holds for all integers m ≥ 0 and
B ≥ 1, and for all inputs meeting these conditions:
- **Inputs.** Rationals L, a > 0 and obstacles (b_j, k_j, u_j), j = 1..m, with k_j > 0 and u_j
  an exact rational unit vector. All numerators and denominators have bit length ≤ B.
- **Procedure.** The support-sector procedure, with Sturm-bisection isolation, gcd plus
  isolating-interval equality, root-free-interval sign evaluation and comparison sorting.
- **Running time.** It halts within c·((m+1)(B+1))^k bit operations.
- **Negative output.** It outputs "infeasible" exactly when no closed square of side a in
  [0, L]² has interior disjoint from every B_j. Contacts are allowed.
- **Positive output.** Otherwise it outputs an exact placement: q is rational, or q is given by
  an integer polynomial of degree ≤ 4 with O(B)-bit coefficients plus a rational isolating
  interval. The centre is given by rational functions of q with O(B)-bit coefficients and a
  nonzero denominator. The resulting field ℚ(q) is real of degree ≤ 4.
- **Operation counts.** The procedure generates O((m+1)^4) event polynomials, makes O((m+1)^5)
  sign queries and O((m+1)^4 log(m+2)) root-order comparisons, and does O((m+1)^4) rational
  fixed-angle tests. Each has polynomial bit cost.

**What it does not claim** (lines 11–15, 114–118; REPORT; ERRATUM):
- an exponent k, or any practical runtime;
- any bound for the Python prototype (see O1);
- a quartic bound on all arithmetic operations;
- anything about moving or continuously varying obstacle poses, or obstacle-family covers;
- any global 17-square certificate;
- novelty.

The per-query cost is polynomial because of O(B) bisection levels over O(B)-bit rationals (item 1,
F7–F9). The total is the product of polynomially many queries and their polynomial cost. The
input length is Θ((m+1)B), so the bound is polynomial in the input length.

**Verdict item 4: SOUND.**

## Preserved wording repairs (from ca2dd00; versioned by the master in RR-044)

W1 (line 91: gcd alone does not decide zero) and W2 (C also depends on the O(B) constant) stand
unchanged. No further repair is needed.

## Editorial (non-load-bearing, optional)

- **E1.** Add the references of item 2.
- **E2.** Optionally, state the explicit uniform coefficient bound (16B+6, per 1b), so that
  "O(B), independent of m" carries a checkable constant.
- **O1.** If the bit bound is ever cited for the prototype, add the interval-Horner argument
  of 1c.

## Negative control and exclusions

This audit states no packing exclusion, so the E1/V control is not applicable. The empirical
instances are random, not packings; they test only arithmetic sizes.

## Result review (control/RESULT_REVIEW.md)

- **Validity stage.** With this audit, BIT_COMPLEXITY.tex becomes an **independently audited
  candidate**: a complete Team B non-author audit plus the earlier partial read. Master
  admission is pending. RR-044 already versions W1 and W2.
- **Contribution.**
  - The supplement itself is a proof_ingredient (Fortschritt in Aufgabe FREE-SQUARE-Q4): a
    scoped algorithmic complexity statement for one free square among fixed rational obstacles.
  - This audit is verification (Absicherung).
  - Neither changes OPT.
- **Exact new information from this audit.**
  - The reduction hypothesis matches Thm 8 clause by clause.
  - The explicit uniform bound 16B+6 on event-polynomial coefficients (4B+2 and 11B+5 for the
    centre formulas) holds for every sector and every m.
  - The paper's forms (3) and (4) are identical to the Cramer numerators.
  - The implementation's event polynomials divide the paper's quartics.
  - The standard facts are checked, with references.
- **Bounds and domains.** Unchanged: 461300/99853 < s₁₇ ≤ U. The k = 7 residual is not affected.
- **Remaining gap.** None for this note within its scope. The global gaps of FREE-SQUARE-Q4 are
  unchanged: per-consumer obstacle domains, and no global cover.
- **Decision (proposal).** Admit BIT_COMPLEXITY.tex with W1 and W2 (RR-044), plus optional E1
  and E2. No compute. Stop; there is no follow-up task.

## Replay

From `teams/team-b/runs/20260924-07/bit-audit/`. Never run with -O.

- `python bitsize_symbolic.py` takes about 60 s. It ends with `BITSIZE_SYMBOLIC PASS`: worst P4
  (α, β) = (16, 6), det (4, 2), nx/ny (11, 5), max q-degree 4, 41,760 triples, identity checks
  6400/2560/2560, C = 1625.
- `python bitsize_empirical.py` takes about 65 s. It needs `git` and commit `7779d0f` locally.
  It ends with `BITSIZE_EMPIRICAL PASS`.
- `python counts_check.py` ends with `COUNTS_CHECK PASS`.

The JSON outputs are written with LF line endings. The `seconds` fields vary between runs.

## Process note

- **Unrequested download.** One WebFetch of an arXiv PDF (cs/0512072, Emiris–Tsigaridas) was
  automatically saved by the harness to its session tool-results directory, outside the
  repository. I did not use, read or copy it. After that I used only HTML pages.
- **Time used.** Well under the limit: about 3.5 CPU-min of computation.
