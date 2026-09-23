# AUDIT: TEAM-B-R02-TRANSINT (transversal integrality, TI)

- Auditor: Team B internal adversary `void-couple-adv`, run 20260923-01. I did not author the claim.
- Object: producer commit `fdb7ade`, `teams/team-b/runs/20260923-01/void-couple/`
  (`TI.tex`, `REPORT.md`, `claim.json`, `check_ti.py`, `ti_kernel.py`).
- Inputs: the committed bytes of `teams/team-b/runs/20260922-01/struct-extremal/e1v_certificate.json`
  (sha256 `e6198777…`, the same at `8788a6b` and `HEAD`) and
  `teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json` (sha256 `80517f41…`). The checker
  asserts both hashes.
- Independence: I read `check_ti.py` and the header of `ti_kernel.py` only to learn which quantities are
  claimed. I did not import or copy the producer's code. `adv_kernel.py` is my own design. It uses
  pairwise crossings of every chord end-point function in each slab, midpoint structure, exact
  integer splitting, and it computes the actual uncovered length independently as
  |σ| − |σ ∩ ∪ F-chords|, without assuming Theorem 1.

## Replay (repository root, Python 3.12 stdlib, never `-O`)

| command | last line | time |
|---|---|---|
| `python teams/team-b/runs/20260923-01/void-couple-adv/adv_audit.py` | `ADV VERDICT: ALL CHECKS PASS` | ~4 s |
| `python teams/team-b/runs/20260923-01/void-couple-adv/adv_tests.py` | `ADV TESTS: ALL PASS` | ~50 s |
| `python teams/team-b/runs/20260923-01/void-couple-adv/disc_e1_at_U.py` | numerical discovery only, no verdict | ~10 s |

The logs are `adv_audit_run.log`, `adv_tests_run.log` and `disc_e1_at_U.log`.

## Verdicts

| # | item | verdict |
|---|---|---|
| 1 | Theorem 1(a),(b): flush/vertex-on-edge chords, walls, cut hypothesis, exceptional w, components | **SOUND** (one wording nit) |
| 2 | Fubini / capacity form / w-ranges / cuts; Prop. 6; Remark 3 | **SOUND-WITH-REPAIR** (wording only: Prop. 6, Remark 3 sign) |
| 3 | E1V/E1R numbers (Table 1, flex, fault line, slivers, per-piece, identity) | **SOUND** for every certified number. "Sharp on E1 itself" / "artifact of inflation" is **OVERSTATED as stated** but numerically supported (see 3e) |
| 4 | C6 probe | **SOUND-WITH-REPAIR**: numbers exact, nothing of positive measure claimed, but 2 of the 4 probes use a fault line below which no axis square fits |
| 5 | Scope/wording | "certified fraction is mis-specified": **SOUND** (observation). "Neighbourhood of E1 reduces to / is decided by a first-order question": **OVERSTATED** |

No exact counterexample to any mathematical statement of TI.tex was found. No FALSE verdict.

## 1. Theorem 1(a),(b): SOUND

I rechecked the proof line by line.

- Unit chords: for X = {m ≤ n·z ≤ m+1, m' ≤ d·z ≤ m'+1} and m < w < m+1, int X ∩ ℓ_w is the open
  segment (m', m'+1) in t. The exceptional set {m_X, m_X+1 : X ∈ F} is finite. At those levels the
  closed edge covers length 1 while n_F does not count it, which is why they must be excluded.
  Inequality (b) still holds there, but the uncovered-length identity does not.
- Chord ∩ O = ∅. First, int X ⊆ int[0,L]^2 = (0,L)^2. Second, if z ∈ int X ∩ Y then, because
  Y = cl(int Y), the open set int X meets int Y, which is a contradiction. This covers flush contacts,
  vertex-on-edge and edge-on-edge, and non-F squares of the same orientation collinear with F edges.
  Third, the cut line misses int X by hypothesis, so X lies in one closed side. A chord that ends exactly
  at an obstacle or a wall is harmless, because chords and components are both open.
- Components: ℓ_w ∩ (0,L)^2 is an open segment. Removing finitely many closed segments or points (the
  convex squares) and a closed ray (H) leaves finitely many open intervals. So the components are well
  defined with closed obstacles.
- (b): disjoint open unit segments in an open segment of length |σ| number at most |σ|, hence at most
  ⌊|σ|⌋. |σ| < ∞ because O ⊇ R^2 \ (0,L)^2.
- Nit: in (a), "or in H" should read "or in int H". The chord misses ∂H.

Attack by construction (adv_tests.py, exact; these are tests, not proofs):

- T1–T5 are hand-built configurations: a perfect 3×3 grid (all contacts flush, all squares on the
  walls); the grid with its centre square as a same-orientation obstacle, which gives components of
  length exactly 1 whose chord ends at obstacles at both ends; a (4/5,3/5) square whose vertex sits on
  an axis square's top edge; a tilted square with a vertex on the floor and a vertex on an axis square's
  edge; tilted squares flush edge-on-edge, with F = both squares or one of them.
- T6 is 40 contact-snapped random packings. Every square is slid to contact along −x, then −y, giving
  534 exact contacts. It uses random proper subfamilies F, all four signs of d, cuts along F-edge lines
  and through obstacle vertices, and random w-bands.
- Totals: 3,869 Theorem-1 runs, 113,188 pieces, 10,115 saturated family pieces and 1,098 family pieces
  of length exactly n_F, i.e. chords that exactly fill a component between two obstacles. 1,229 cut
  pairs, 352 three-band splits.
- Result: no chord crosses a component end, n_F ≤ ⌊|σ|⌋ everywhere, certified ≤ actual on every piece,
  capacity ≥ count, and every identity holds exactly (whole = L²−N; the two cut halves; the three
  w-bands).
- Negative controls are detected: a cut through an F interior (N1), an overlapping F pair (N2), and an
  obstacle overlapping an F square (N3).

## 2. Integration and capacity: SOUND-WITH-REPAIR (wording only)

- Fubini: (t,w) = (d·z, n·z) is a rotation when d is an exact unit vector. My kernel asserts
  d_x²+d_y² = 1 for every direction used. Each slice of (0,L)^2 \ H ∩ band has its uncovered points
  inside the components, because points of non-F squares are covered. So void = ∫Σ(|σ|−n_F) ≥ ∫Σ{|σ|},
  with equality iff every component is saturated a.e.
- Corollary 2: ∫Σ n_F dw = Σ_{X∈F, X⊄H} |(m_X, m_X+1)| = #{X ⊄ H}, because each F square has
  n-width exactly 1 and lies wholly on one side of the cut line. Then slack = cap − # = void − cert ≥ 0.
  The w-range version counts |(m_X,m_X+1) ∩ (w1,w2)|, which is correct. Only non-F squares can be
  partly inside H, and they are obstacles in any case.
- Fault-line combination (Remark 3, Prop. 9): the band below the line with lines ∥ d1 and the region
  above with lines ∥ d2, cut at h, partition the void exactly (checked). The counts are k below and
  10−k above for every k, so a capacity sum below 10 contradicts the hypothesis. Checked counts on
  E1V: 4 and 6.
- Repair R1 (Remark 3): with d' = n the w-coordinate is n'·z with n' = ±d. As written, {n'·z < h} gives
  the band only for n' = +d, so write {d·z < h}. The checker uses the correct side, which I verified:
  n(d1) = +d2, and the two regions partition V²−17 exactly.
- Repair R2 (Prop. 6, and claim.json "invariant under every admissible motion of F"): "keeps their
  common orientation" must mean "keeps each square's orientation fixed" (translations). A common rotation
  keeps a common orientation but changes d. Exact demonstration T7: L=2, F=P={X}. X axis-parallel with
  d=(1,0) gives certificate 0. X rotated to (4/5,3/5) about (1,1) with d=(4/5,3/5) gives certificate
  32/25. The proof, "components are determined by L, d, H and P∖F", is right for fixed d.

## 3. E1V/E1R numbers: SOUND (all certified numbers reproduced exactly)

The independent kernel reproduces everything below exactly.

**(a) Admissibility and classes.** Both files are exactly admissible at L=V. The three classes are
exactly common: {0,3,4,5,8,13}, the ten axis squares, and {7}.

**(b) Table 1.**

- Φ, lines ∥ u: 3.47510 (71.49%, slack 1.386134). Φ, lines ∥ u⊥: 3.85183 (79.24%, slack 1.009406).
- Axis family: horizontal 4.22604 (86.93%, slack 0.635191); vertical 4.82325 (99.22%, slack 0.037985).
- {7}: 4.16362 / 4.10156.
- E1R agrees to 10⁻⁵ (the axis vertical slack on E1R is 0.037986).
- For every class and direction: Σ actual = V²−17 exactly, ∫Σ|σ| = V² − #nonF exactly, certified ≤
  actual on every piece, and no chord or floor violation.
- The baseline is 4.82954 (99.35%), 4.82327, 4.19739 and 4.03207.
- My raw piece partition for the axis vertical case has 158 pieces, 31 of them unsaturated, the same
  counts as the producer.

**(c) Flex.**

- Square 13 moves along u in [−0.0240703, 0.0240153], blocked by 9 and by 4. Square 4 moves in
  [−0.0240153, 0.0231766], blocked by 13 and by 5.
- Every end point is admissible exactly and sharp: moving 10⁻¹² beyond it is inadmissible.
- Along u⊥ both squares are blocked within 1.8·10⁻⁵ (≤ 2·10⁻⁵, as claimed).
- E1V″ (4 slides by −0.0480856 to touch 13) is admissible.
- Axis vertical: 4.823250 → 4.860849 (99.9921%); slack 0.037985 → 0.000386, on both E1V′ and E1V″.
- The Φ certificates are exactly unchanged. Note: this check is automatic in any implementation, because
  the certificate never reads the positions of F. It is a consistency check, not evidence.

**(d) Descriptive claims.**

- The unflexed floor slot is the only raw piece with loss > 10⁻⁴: x ∈ (2.00002, 2.13004), floor to
  square 13, length 1 at x = 2.03763, loss 0.037609.
- After the flex all 31 raw unsaturated pieces meet the stated criterion: 22 have w-width ≤ 2·10⁻⁵, and
  9 have an end length within 5·10⁻⁵ of an integer. The maximum loss per piece is 4.0·10⁻⁵.
- The Sec. 2 breakdowns (2.8960/2.8164, 1.29844, 1.51101/0.72912, 0.28314/0.07507, 0.40019,
  0.12146/0.06027, 1.11116/0.44997, |σ| = 4.179) all reproduce. For 2.8164/1.29844, "saturated"
  means that the components holding the two chords are saturated, not the whole line. Suggest that
  wording.

**(e) Fault line and "inflation".**

- h = 1.000014484. It lies strictly between the bottom-row tops (1.000007376) and the next bottoms
  (1.000021592).
- Band 0.575534 (slack 0.000060) plus above 4.285369 (slack 0.000272) gives 4.860903 = 99.9932%,
  uncertified 0.000332. E1R gives the same values (its h is 1.000014955).
- Prop. 9's "all inflation slivers" was not checked by the producer's C4. I checked it: all 40
  unsaturated pieces meet the same criterion.
- The criterion itself is heuristic. What "E1 is TI-tight" and "sharp on E1 itself" (Sec. 3.2) really
  need is the slack at L=U, which TI.tex does not compute. My `disc_e1_at_U.py` computes it on the
  60-digit E1 data. This is numerical evidence only, since that rational configuration is within about
  10⁻⁵⁹ of E1 but not exactly admissible.
  - Fault-line capacity − 10: 7.7·10⁻⁶⁰.
  - Vertical-only capacity − 10: 0.03757 unflexed, about 8·10⁻⁶⁰ once 13 touches 9 (slide −0.0240519).
  - Contacts: 13:{3,12} and 4:{8,16}, as stated.
  - So the reading is well supported. **Repair R3:** in Sec. 3.2 and the Summary, label "sharp on E1
    itself" / "In E1 … slide ±0.024" as numerical (60-digit data) or E1V-exact, not as a proved fact
    about E1.

## 4. C6 probe: SOUND-WITH-REPAIR

- All four probes are feasible: the seven tilted squares are inside [0,V−ε]² and pairwise disjoint.
- Fault-line capacity − 10: −0.000368 and −0.000380 at ε = 10⁻⁴; −0.006668 and −0.006790 at ε = 10⁻³.
  Vertical-only capacity − 10 stays positive: 0.037058, 0.037173, 0.027968, 0.029863.
- The claimed exclusion is correct as stated. Its excluded set is small: the seven squares at exact
  positions and angles, L = V−ε, ten squares at exactly E1V's axis angle 2·arctan(10⁻⁷), and a fault
  line at one specific position. Nothing of positive measure is claimed, and nothing is.
- **Objection (concrete).** In the two (−ε,−ε) probes the fault line is moved to h−ε ≈ 0.99991 and
  0.99901. My checker shows that no axis-orientation square fits in [0,L]² below that line, because its
  d2-range [m, m+1] would need m < min over the container of d2·z.
  - So the hypothesis class forces all ten axis squares above the line and excludes the E1-like
    completion with the bottom row on the floor.
  - The exclusion is then trivially implied by the above-line capacity (≈ 6 < 10). The printed margins
    −0.000368 and −0.006668 are not the operative ones and do not illustrate the E1 mechanism.
- **Repair R4:** keep the line at the unshifted h in those two probes. The values are then −0.000376 and
  −0.007636, still negative, so the illustration survives. Alternatively, state the class explicitly.
- From E1 at U (numerical, line at y = 1), the same motion gives fault capacity − 10 ≈ −8.07·ε for
  ε = 10⁻⁶ … 10⁻⁴.

## 5. Scope and wording

**(a) "Certified fraction of E1V's void is mis-specified": SOUND as an observation.**

- The argument is elementary and correct. Every valid certificate is ≤ void = L²−17 on every admissible
  packing. Exclusion needs a bound computed on a domain that exceeds L²−17. The exact baseline (99.35%
  from a pure measurement) shows that the percentage carries no exclusion power.
- TI.tex presents it as an observation, not a theorem. Calling it an "obstruction" in the coverage row
  and claim.json is a label stretch; "methodological observation" is more accurate.
- Also add: for |F| ≥ 2, any domain excluded by Theorem 1 lies in the exact-common-orientation stratum.
  That stratum has measure zero in the full configuration space unless a reduction lemma is available.
  TI.tex's own gap (b) says this; Sec. 3.1's "a domain is excluded exactly when the slack is negative
  throughout it" should cross-reference it.

**(b) "Reduction of E1's neighbourhood to a first-order question": OVERSTATED.**

Where it is stated:

- TI.tex Sec. 3.4(a): "the answer is decided by first-order variations of the capacity, a finite linear
  problem at the contact structure".
- REPORT "How far" item 2: "excluding E1's neighbourhood below U reduces to a first-order question".
- claim.json remaining_gap: "so first-order capacity variation decides".

None of these is proved. Reasons:

1. Theorem 1 applies only on the stratum where the ten axis squares keep one exact common orientation,
   and the fault version also needs a straight fault line. Those are the producer's own gaps (b) and (d).
   Excluding a neighbourhood of E1 therefore does not reduce to question (a) alone.
2. Even on that stratum, the fault-line capacity is flat along the two-parameter flex of 13 and 4 at
   L=U. Numerically, capacity − 10 = 7.7·10⁻⁶⁰ at 13 moved by ±0.012 and by −0.024, and at 4 moved by
   −0.023 and +0.0115. So the first-order functional has a nontrivial kernel on admissible directions.
   For directions (flex, −δ) with δ → 0, the first-order term −δ·∂_L cap does not dominate the remainder
   uniformly. A neighbourhood statement needs a further argument, for example that the capacity is
   independent of the kernel directions near E1, or second-order control.
3. The rotations of the tilted squares enter nonlinearly. The capacity ∫Σ⌊|σ|⌋ is only piecewise smooth,
   and its first-order data sit at the integer crossings of component lengths, not at "the contact
   structure".

**Repair R5:** state it as "a natural next step (conjectural): first-order capacity variation on the
exact-axis stratum with a fault line; whether first-order information suffices is not established".

The remaining wording is appropriately hedged: "illustration, not coverage", "tests, not proofs", G
unchanged, no domain excluded.

## Negative control (WORKER_RULES 6)

- Slack ≥ 0 on E1V and E1R for every class, direction and fault-line split, so nothing about E1 is
  excluded. Theorem 1 is invariant under the symmetries of the square container.
- The C6 probes lie at L = V−ε < V and contain neither E1V nor E1 at U.
- No positive-measure exclusion is claimed.

## Not checked

- VOID2's 4.13208 and the count-level 2.78 (cited only).
- MINRED (c) and the inherited null-space dimension 8 (the archived file does record
  `null_space_dim: 8`).
- The producer's C5 random tests (replaced by my own T6).
- The Summary's remark about VOID2's single-contact lemma.
- Remark 5 (relation to DTL Fact 3 and the 1+√(19/2) no-go) matches the wording of the DTL audit files
  but was not re-derived.

## Remaining gap (unchanged)

TI proves no exclusion of positive measure. The local question near E1 is open. It needs a robust
near-common-orientation TI, a treatment of a missing or bent fault line, and control of the flat flex
directions. Obligation G is unchanged. Attack first, for whoever takes up the local question: the
flatness of the fault-line capacity along the 13/4 flex at L < U, and the robust TI for angles within δ
of common.
