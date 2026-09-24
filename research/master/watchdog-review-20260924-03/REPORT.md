# Third watchdog review: scope, a joint rank condition, and disciplined stopping

Date: 24 September 2026. Baseline main:
`ce215967f48a212451fcfcb65f35cf7a4f2506a5`.
Team A inspected through `2c1c0c40d5994aa6d24c6046af2f4d1d01c4aeec`;
Team B remains `2aa767005e6283eafeb351d6904dbf6f92c9ecb0`.
The preceding new substantive A commit is `d201f08a`; the later commit adds
queue-15 intake and a si4 verification launch. Mutable worker files and the
B WIP backup are not releases. All 27 source copies are pinned in PROVENANCE.json.

**Bounds remain 461300/99853 < s17 <= U. OPT and G are unresolved.**
There is no new scalar bound, better packing, complete C14 admission or si4
admission in this review. There are two precisely scoped analytic admissions.

## RR-20260924-012: global applicability map

Validity: master-checked scope reconciliation of the pinned snapshot, with
candidate layers still candidates. Category: **verification / Absicherung**,
supporting P0 and O2--O7. The map partitions by k, the number of unsigned tilts
above epsilon=1/64, distinguishes accepted and proposed exclusions, and places
E1 in k=7 outside the small-exceptional-count classes. This is useful evidence
organization, not a new geometric exclusion or a percentage of completion.

The delivered independent gm_check.py freshly passes 422 checks. The master
read GLOBAL_MAP.md, global_map.json, ERRATA.md and the non-author check. The
candidate RDZB generators, full round-2 counts and other unaccepted scopes do
not become accepted because their set relations were checked. In particular,
an uncovered angle profile is neither an actual packing nor a feasible model
of all the geometric constraints. Survival of the corner of a downward
orthant does not prove that all points of that orthant survive.

The first map uses the three separate rank thresholds. Its FC1 comparison is
correct for the weak uniform-angle corollary then registered as FC1, but the
full inherited five-chain argument has a stronger mixed-width consequence.
The next section makes that consequence explicit. The first map is a valid
coarse necessary-domain map; it is not declared a false partition. Its next
version should add the accepted joint condition below, without repeating its
enumeration or appointing a reporting worker.

E1 exists at U<V. Therefore a proposed blanket exclusion of the k=7 class at
L<=V would be false. The eventual relevant target is the k=7 complement below
U, with the other classes and boundary argument accounted for separately.

## RR-20260924-013: FC1-RANK

Validity: **master accepted**. Category: **proof ingredient / Fortschritt in
P0/P2**, relevant to O2--O7. This integrates an existing mechanism rather than
claiming its invention. The original Family-D chain theorem has a non-author
audit; Team A's separate area-scope auditor also derives the reciprocal-width
corollary FC1b. The master read those arguments, independently reconstructed
the corollary, and supplied a complete standalone proof in FC1_RANK.tex.

For N>=17 closed unit squares with pairwise disjoint interiors in [0,L]^2,
let w_(1)>=w_(2)>=w_(3) be the three largest coordinate widths. Then

    L >= 2 + 1/w_(1) + 1/w_(2) + 1/w_(3).

The proof uses inscribed axis squares of sides 1/w_i, an explicit interval
graph colouring argument giving a five-square horizontal or vertical chain,
and the actual original-square wall insets at its ends. Contact cases are
included. No numerical solver, finite sampling, small-k hypothesis or
unproved structural classification enters this theorem.

For L<=V this gives a cheap additional rejection test. An interval consumer
must sort certified width upper bounds for ALL squares; their three largest
values bound the corresponding true order statistics from above. If the sum
of the three reciprocal upper bounds plus two strictly exceeds V, the whole
domain is excluded. Equality does not reject. Three chosen exceptional labels
cannot replace the global order statistics without proving that replacement.

The exact control in check_rank.py uses half-angle parameters
7/80, 13/250 and 27/1000. Their widths are
7471/6449, 68831/62669 and 1053271/1000729. Each passes its corresponding
accepted separate threshold (CM9, H16-R3, H16W105), but the joint lower bound
is 2558551085245749/541630288317671 > V. Adding k-3 tilts with half-angle
1/100 and 17-k zero tilts gives such an obstructed angle profile for each
k=3,...,17. These are exact angle profiles, not putative packings. A pinned
E1-derived control at V passes the new necessary condition, as it must.

Relevance is limited but concrete: a proved joint constraint replaces three
independent scalar screens as the available cheap baseline. It adds excluded
profiles beyond those three screens. The displayed controls also lie inside
a proposed RDZB profile: no additional scope beyond the union of all pending
profile candidates is claimed. The named hard profiles U1, TP0 and TP1 in the
area audit remain outside this rejection test. No whole k class is closed.

Decision: integrate the condition into the existing P0 map and use it as a
precheck for existing P2 candidates. A bounded exact comparison on already
available surviving domains may show gain or subsumption; neither outcome
justifies a new large tiling campaign by itself. Preserve ongoing interaction,
C13 and si4 verification work.

## RR-20260924-014: area-scope and AREA-M1X-S

Validity: **master accepted for the plain fixed-period separable obstruction
stated in M1X_SCOPE.md**; other area-family claims retain their stated narrower
or candidate status. Category: **method obstruction / nachgewiesene Grenze
eines Ansatzes**, supporting the P5 stopping decision and O2/O6 research.

Let V=11689/2500, s=3937/4000 and x=2 atan(13/250). For every n=0,...,16 and
the angle profile (45 degrees; x repeated n times; zero repeated 16-n times),
no finite nonnegative common phase measure gives a contradiction by summing
the individual infimum lattice-count scores of the seventeen squares and
comparing that sum with the corresponding container score. The individual
infima allow overlapping placements; they are the precise separable model.

The earlier producer obstruction used sixteen axis squares, already outside
our accepted domain. The area auditor extended it to the x-tilted profiles.
The master independently derived the plain separable extension in M1X_SCOPE.md,
including arbitrary atomic phase measures, open-interior counting, uniform
placement distributions, boundary phases and the conditional averaging step.
check_area_bounds.py proves the needed rational inequalities and all seventeen
affine bounds exactly. The sum of expected counts is bounded pointwise by
container capacity; integration proves the result for every phase measure.
It is an analytic obstruction, not an inference from the auditor's sampled
line checks. The original xa_m1x.py also freshly passes its exact checks and
its separately labelled 1830 sampled sanity checks.

For n>=2 these profiles have k=n+1, and the independent audit checks survival
of its seven named tests. That makes the limitation relevant to the remaining
research, but proves neither actual packability nor universal survival of all
other exclusion tests. Fixed period and container are essential. No global
numerical ceiling, prohibition on all weight functions, or automatic extension
to every zone-refined/joint certificate is admitted. Different periods,
additional pointwise geometry and shared placements remain outside the claim.

Additional scoped findings reviewed:

- The UG four-corner lemma has a repaired admissible-period interval
  (max((L-r)/4,L/5), min(L/4,(L+r)/5,1)), r=1/sqrt(2), for 0<L<4+r.
  The master's fresh unmodified uf_check.py replay passes its exact endpoint
  inequalities and controls, including the sharp sixteen-axis-plus-diamond
  configuration. This verifies the F0 repair; it adds no useful exclusion at
  our V baseline and is not silently admitted as a broader theorem here.
- The asserted near-axis count ceiling in UG-LIMIT was checked at s'=0.993
  and finitely many named periods. This is not an all-period theorem. The
  independently proved two-count property of a 45-degree square is separate.
- Generic unit-period weight calculations are heuristic, not a family cap.
  The small margin and exact short-chord example in M3 defeat the stated
  unit-chord shortcut, not every possible line-coupling inequality.

Decision: close the delivered area-scope assignment; stop further tuning of
this fixed-period separable model on these witnesses. A new area assignment
needs a specified stronger mechanism and an uncovered target. Preserve RDZB
consolidation and its separate pending master admission. Do not close the
entire weighted-area or joint-geometry research family.

## Delivery state and bounded remaining work

A queue-15 receipt is confirmed at 2c1c0c40. The si4 producer reports all
residual jobs finished, including two symmetry-derived jobs, and has frozen
an eleven-file manifest. Its both-kernel verification and separate closure
audit are already launched. This is a candidate completion, not admission.
Await their immutable certificate bytes, executed kernels, symmetry justification
and exact domain reconciliation. Do not duplicate those workers or inspect
live work4 as a substitute for release. A queue 16 supplies the next-run
contract; B queue 14 remains unchanged and its receipt is still pending.

The CUT3/full-round-2 admission continuation remains explicitly pending at
its identified release locator. It is not marked completed or discarded
because today's new analytic deliveries took priority. GDEF addenda/FD2 await
the existing B delivery. SI20FD full-tree admission stays deferred for relevance;
the F1 repair/reject gate survives. No unchanged accepted full geometric
certificate has been rerun in this review.

Checks here: source pin/hash reconciliation, reading the specified proofs and
independent audits, five fresh scoped arithmetic/reconciliation scripts, and
the master's analytic derivations. Their text logs are included. The new
LaTeX proof is supplied as source; no TeX compilation is claimed. Repository
integration checks are recorded at publication separately from these frozen
mathematical evidence files.

German assessment: **Fortschritt in P0/P2** durch eine bewiesene gemeinsame
Winkelbedingung, **nachgewiesene Methodengrenze** mit engem Geltungsbereich,
und **Absicherung** der Fallkarte. Kein Durchbruch und keine bessere globale
Schranke. Die nächste Entscheidung betrifft den Zusatznutzen auf den konkret
verbliebenen Bereichen, nicht die Zahl neuer Rechnungen.
