# ADDENDUM v2 — item 7 compared with the master's versioned repair

- **Worker.** `rotarc-audit-check` (Team B), queue task B-20260924-010 revision 3, queue revision 19 (master `7acccd2e`).
- **Authorship.** I authored neither `ROTATION_ARCS.tex`, the erratum and supplement, nor the Team B audit.
- **Scope.** This compares Team B's item-7 finding with the master's repair. It does **not** restart the original audit. The existing CHECK.md, scripts and outputs (committed at `b4c1bb59`) are unchanged.
- **Evidence level.** Team B partial check. Not a master acceptance.

## Objects, pinned

| Object | Location | sha256 |
|---|---|---|
| Team B finding | `teams/team-b/runs/20260924-06/rotarc-audit/AUDIT.md`, section "Item 7" (`b4c1bb59`) | `cb3e5d9f9dfe82e880c0081be10cec968b0f41f5b924422add0aedf550a0b702` |
| Team B confirmation | `rotarc-audit-check/CHECK.md` (`b4c1bb59`) | `14b237ece573fc351de0d7fc23099259d08d2bb369887bbfd89effa62a3c79cd` |
| Master erratum | `research/master/quartic-complexity-20260924/ERRATUM.md` | `86e7d45ce8b71ea9863ee40cdbe4c3ebce6162d487533ef88448a0298aaa9180` |
| Master supplement | `.../BIT_COMPLEXITY.tex` | `493b301eb1f22cfe728c0d1f13f943a4842d45025f09814482ed092cae15c32e` |
| Master report | `.../REPORT.md` | `79a3b548b093b6188c66edc2240f4c06fc892a69c3b9af33e9211761272b8fc6` |
| Frozen original | `research/master/spatial-structure-20260924/ROTATION_ARCS.tex` at `a0ae5580` (identical on `origin/main`) | `bcaef0212d73345e0d97af418f2c5279f1defc2e967f4dd279f5f25b3db4428f` |

The three master files are byte-identical at the queue input commit `1a66aa9b` and at `origin/main` `7acccd2e`. They match MANIFEST.json.

**Computation.** `addendum_item7_v2.py` writes `addendum_item7_v2_out.json`. It uses stdlib only and exact Fractions, and its checks raise explicitly. Never run it with `-O`.
- Replay: `python addendum_item7_v2.py`. The last line must be `ADDENDUM_ITEM7_V2 PASS`. It takes about 5 s.

## Summary

| Point | Verdict |
|---|---|
| (a) Master's replacement phrase against Team B's objection | **RESOLVED** |
| (b) Counts | **SAME**. The two O((m+1)⁴ log(m+2)) figures measure different things; see (b). |
| (c) Different remaining issue in Team B's finding | **None DIFFERENT-UNRESOLVED.** c1, c2 and c3 are all RESOLVED or not applicable. Team B's own sweep claim is now written out and tested (see c2). |
| (d) BIT_COMPLEXITY.tex as it bears on item 7 | **No GAP found.** It does not retain the false assertion, and its counts agree with (b). There are two non-load-bearing wording points, W1 and W2, each with an explicit repair. This is a Team B partial read. |

## (a) The replacement phrase — RESOLVED

**Team B's objection** (AUDIT.md item 7). The O((m+1)⁴) count of event polynomials is correct. Calling it "an arithmetic-operation count" (TeX lines 400–402) is false for the procedure as written, for two reasons:
- lines 504–507 evaluate the complete predicate, with O(m) rows, at every root and at every cell sample;
- the cost of one exact comparison grows with the bit sizes.

**The master's diagnosis** (ERRATUM.md) is the same objection. The master replaces the phrase. The repaired sentence then reads:

> "There are O((m+1)^4) event polynomials of bounded degree in the construction below; this counts generated event polynomials only, not a bit-complexity or practical runtime bound."

**Why this resolves it.**
- The repaired sentence is true. Frozen lines 405–409, 435 and 513–514 give at most m+1 open sectors (at most one split per obstacle), C(8m+4, 2) ≤ 32(m+1)² line pairs, and 8m+4 ≤ 8(m+1) rows per pair. So there are at most 256(m+1)⁴ event polynomials (exact check in Q1, m = 0..200).
- The theorem no longer asserts any operation count, so no cost claim remains to be wrong.
- Team B's repair text was stronger: it added operation counts. The master's minimal repair is weaker, but it is sufficient for correctness.

**Nothing else carries the claim.**
- A scan of the frozen TeX for `O(`, `operation`, `complexity` and `count` finds no other operation-count claim.
  - Lines 179–184 contain an O(d) combinatorial endpoint count. It is explicitly "not a constant bit-complexity claim", and it belongs to a different theorem.
  - Line 514 says only "the stated polynomial count".
- The FREE-SQUARE-Q4 claim entry in `control/claims.json` cites the erratum and states the repaired scope.

**Non-load-bearing note.** The frozen TeX on `main` still contains the old phrase. This is correct evidence practice. Any future re-issue of the manuscript should apply the replacement.

## (b) Counts — SAME, with a warning against conflating the two log figures

| Quantity | Team B | Master (BIT_COMPLEXITY.tex, lines 69–71 and 98–102) |
|---|---|---|
| Sign evaluations or queries, procedure as written | O((m+1)⁵) | O((m+1)⁵) |
| Root comparisons, procedure as written | O((m+1)⁴ log m), in the objection bullet | O((m+1)⁴ log(m+2)) |
| Total work of an incremental sweep | O((m+1)⁴ log(m+2)) | not claimed |

**The as-written counts agree.** The master writes log(m+2), which is the correct normalisation: log m is 0 at m = 1 and undefined at m = 0. Team B's own repair text already writes log(m+2).

**Do not conflate the two O((m+1)⁴ log(m+2)) figures.**
- The master's figure counts only the **root-order comparisons** inside the procedure as written. The total work of that procedure is dominated by the O((m+1)⁵) sign queries.
- Team B's sweep figure is a **total** for a modified procedure.
- The master neither adopts nor contradicts the sweep. The master's repair does not need it, and no text cites it as a total for the procedure as written.

**Explicit constants** (exact, Q1, m = 0..200). For the procedure as written:
- sign queries ≤ 16640(m+1)⁵;
- merge-sort comparisons ≤ 7168(m+1)⁴⌈log₂(m+2)⌉.

For the sweep, total work ≤ 8448(m+1)⁴⌈log₂(m+2)⌉.

## (c) Different remaining issues — none unresolved

**c1. Team B's qualifier "unit exact real-algebraic operations, not rational-operation or bit-complexity bounds" — RESOLVED.**
- After the replacement, ROTATION_ARCS states no operation count, so the qualifier has nothing left to qualify there.
- In BIT_COMPLEXITY the qualifier's content is present:
  - every count is a count of queries or comparisons, "each with polynomial bit cost" (line 103);
  - lines 116–117 state that none of these counts "is a quartic bound on all arithmetic operations".
- The note does not claim O(1) rational operations per query. That is correct: one query needs O(B) bisection steps.

**c2. Double roots and sign parity — RESOLVED (not applicable to the master's text).**
- Parity arises only in Team B's sweep.
- The master's procedure evaluates every row at every distinct root and at a rational sample of every open cell. Zero at a root is detected by the gcd and isolating-interval test (see W1 below), so it infers no parity.

CHECK.md's sweep sentence was only a sketch. Because Team B's supplementary claim should carry a proof if it is ever cited, here is the argument written out. Fix a sector and a pair.
- **Events.** Let e₁ < … < e_r be the distinct roots of the nonzero rows in the open sector. Group equal roots by the three-way comparisons of the sort.
- **Cells.** Let I₀, …, I_r be the open cells between them.
- **Invariant.** Keep:
  - the sign of every row on the current cell;
  - for each obstacle j, the number cnt_j of its rows satisfied on that cell;
  - Z, the number of obstacles with cnt_j = 0;
  - W, the number of violated wall rows.

  An identically zero row counts as permanently satisfied. The predicate holds exactly when Z = W = 0.
- **Start.** Initialise with one sign query per row at the sample of I₀.
- **At an event e_t.** A row that does not vanish at e_t has no root in I_{t−1} ∪ {e_t} ∪ I_t. So by continuity its sign at e_t equals its sign on I_{t−1}. A row that vanishes at e_t is satisfied there, because the rows are closed half-planes. Therefore the predicate at e_t is obtained from the I_{t−1} counters by crediting each vanishing row that was unsatisfied on I_{t−1}. That is O(1) per incidence.
- **Next cell.** On I_t, a vanishing row keeps its sign if the multiplicity of e_t is even and flips it if the multiplicity is odd. The multiplicity is found either by bounded-degree division by (the minimal polynomial of) e_t, or by one sign query at the sample of I_t. Either costs O(1) per incidence. Update the counters.
- **Cost per pair.** Each nonzero row has at most 4 roots, so there are at most 4(8m+4) incidences. The total per pair is O(m+1) initial queries, plus O(m+1) incidences, plus O((m+1) log(m+2)) comparisons.
- **Total.** Multiplying by the O((m+1)³) sector/pair choices gives O((m+1)⁴ log(m+2)) unit exact real-algebraic operations.

**Exact differential test** (Q3; seed 20260924, 1502 instances, m ≤ 4). Setup:
- rows are rational-root polynomials of degree ≤ 4;
- instances include double, triple and quadruple roots, roots shared by several rows, identically zero rows, roots at the sector endpoints, and 2 crafted instances.

Results:
- the sweep agrees with the as-written evaluation at all **27,402** points, with 0 disagreements;
- this includes **373 isolated feasible events**;
- the per-instance bounds hold: at most 4N incidences, at most N initial queries, and at most R⌈log₂R⌉ comparisons.

Two negative controls:
- a sweep that always flips the sign at a root disagrees on 608 instances;
- a sweep that gives no credit to vanishing rows at the event disagrees on 538.

Limits of Q3: roots lie on an 11-point grid, so it tests the bookkeeping, not the asymptotics or the geometry.

**c3. Grouping rows that vanish at the same root — RESOLVED.**
- In the master's procedure, grouping amounts to deduplicating the root list. Equality of roots of different polynomials is decided by gcd and isolating intervals (lines 86–88, and the Lemma).
- Evaluating the predicate twice at an undetected duplicate root would be redundant, not wrong.
- In the sweep, grouping is the equality outcome of the sort's comparisons.

**Witness part of item 7 — SAME.** BIT_COMPLEXITY lines 106–111 match AUDIT.md: q is rational or a root of degree ≤ 4, and the centre and frame are rational functions of q with nonzero denominators.

## (d) BIT_COMPLEXITY.tex as it bears on item 7 — Team B partial read, no GAP

**Label.** This is a Team B **partial read, not an independent audit** of BIT_COMPLEXITY.tex. A single reader checked every written step of lines 31–118 (listed below). Not checked:
- the Reduction hypothesis (lines 17–29) as geometry. I compared only its counts and its O(B)-structure against frozen lines 405–513;
- the standard facts it uses, which I accepted as textbook results: Sturm's theorem, Gauss's lemma, the integrality of the discriminant, the Cauchy bound, and the polynomial bit cost of integer arithmetic;
- the PDF, which I did not compare with the TeX.

The author supplement therefore remains "independent audit pending", as the master's REPORT says.

**The false assertion is not retained.**
- Line 69 says "generates O((m+1)^4) comparison polynomials". Lines 70–71 give sign queries and root-order comparisons separately.
- Lines 116–117 disclaim any quartic bound on arithmetic operations.

**The counts are consistent with (b)** (step S9).

**Steps checked.**
- **S1** (lines 31–35). Each coefficient of the frozen (3) and (4), of the FF and RR forms, of the half-angle substitution and of the (1+q²)² clearing uses the data of at most three obstacles: the two lines of the pair and the tested row. It also uses a and L, through a bounded number of operations. So it has O(B) bits, independent of m. This is the key point for bit cost that does not grow with m.
- **S2** (lines 46–52).
  - By Gauss's lemma, the primitive squarefree part Q divides P in ℤ[X], so lc(Q) | lc(P).
  - The Cauchy bound gives |z| ≤ 1+H, because |lc(P)| ≥ 1.
  - The coefficients of Q are lc(Q)·e_k(roots), which is at most H·2^d(1+H)^d. That is O(B) bits.
- **S3** (lines 54–61). Disc(Q) = a^{2d−2}∏_{i<j}(z_i−z_j)² is a nonzero integer. Every other factor is 2^{O(B)}, and d is bounded, so |z_i−z_j| ≥ 2^{−O(B)}. ("Up to sign" is harmless.)
- **S4** (line 62). A rational endpoint enters the argument as the linear polynomial qX − p.
- **S5** (lines 76–79). Bounded-degree Euclid, squarefree reduction, gcd and Sturm use a bounded number of rational operations, so their outputs have O(B) bits.
- **S6** (lines 81–86). Sturm counts, with rational roots at bisection points detected exactly, need O(B) bisection levels. Termination is decided by the Sturm counts, so the algorithm never needs C explicitly.
- **S7** (lines 86–89). Equality is decided by gcd plus isolating intervals. Otherwise, refining to width below half the separation makes the intervals disjoint.
- **S8** (lines 91–96). Sign at an algebraic root. The rest is correct, but see W1.
- **S9** (lines 98–104). The counts are O((m+1)³) choices × O((m+1) log(m+2)) comparisons, and × O((m+1)²) queries.
- **S10** (lines 106–111). The witness lies in ℚ(q), of degree at most 4, with a polynomial-size description.
- **S11** (lines 114–118). The scope is fixed obstacles, with no global claim.

**W1** (line 91, wording, not load-bearing). The sentence "a gcd decides whether the value is zero" is insufficient if read literally.
- **Counterexample** (exact, Q2). Take r = (4q−1)(4q−3), α = 1/4 isolated in (0, 1/2), and p = 4q−3. Then gcd(p, r) = q − 3/4 is nontrivial, yet p(1/4) = −2 ≠ 0.
- **Irrational variant.** Take r = (9q²−2)(4q−1) and p = 9q²−2 at α = 1/4. The gcd is again nontrivial, and p(1/4) ≠ 0.
- **Repair.** "p(α) = 0 iff g = gcd(p, r) has a root in α's isolating interval for r (a Sturm count of g)".
  - This is exactly the mechanism already stated in the Lemma ("gcd and isolating intervals") and in lines 86–88. The proof therefore has no gap, only an abbreviated sentence.
  - Q2 confirms that the repaired rule is correct on all four cases, including α = √2/3.

**W2** (lines 40–41, wording, not load-bearing). The phrase "C depending only on the degree bound" should say "depending only on the degree bound and the constant implicit in O(B)". As S6 notes, the algorithm does not use C.

**Conclusion (d).** The polynomial bit cost per query, via fixed-degree root separation, has no gap visible on this reading.

## Verdicts

| | Verdict |
|---|---|
| (a) | RESOLVED |
| (b) | SAME. The two O((m+1)⁴ log(m+2)) figures differ in meaning: the master's counts root-order comparisons as written, Team B's is a sweep total. |
| (c) | c1 RESOLVED, c2 RESOLVED (not applicable; sweep proof written and tested), c3 RESOLVED. No DIFFERENT-UNRESOLVED item. |
| (d) | No GAP. W1 and W2 are wording points with explicit repairs. Team B partial read. |

**What is unchanged.**
- Finiteness, completeness and the degree-4 witness.
- The bounds 461300/99853 < s₁₇ ≤ U.
- No OPT relevance beyond infrastructure.
