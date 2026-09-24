# Master decision: H16-R3 and the next C14 step

Review concluded 24 September 2026. Source snapshots: A
`c38e2b8b7e2c759d9433b0379e2d8287c8c12162`, B
`106a8fadc0c95a17a17246b4b40c35a0c5fd706e`. See PROVENANCE.json for
source paths and byte hashes. No external mathematical sources were used.

## Decisions and scope

1. **H16-R3 accepted after full master proof/code review.** At
   `L <= V = 11689/2500`, at least two of the 17 widths exceed `5479/5000`;
   hence at least two unsigned tilts exceed **5.79 degrees**, rounded down.
2. **C14-FOUND accepted in its stated analytic scope.** The required token
   facts (a,b,c,d,e,g), the no-double-slider hand proof, fixed/moving core
   ranges, the chain classification, W14/X14 geometric necessity and the
   decoupled/coupled row implications are sound. The additional S1 and W+
   conditions are sound. This is not acceptance of every FOURTEEN statement,
   every implementation's enumeration, or the entire C14 exclusion.
3. **C14-O20-POINT accepted.** Twelve pinned point-tilt certificates replayed
   from scratch, 28050 exact leaves: eight use the single diagonal S1 pair
   `12:21`; four use full-chord W+ bounds. They exclude all centre positions
   at the listed tilt instances, not the entire angle domains. All eight old
   coupled witnesses satisfy the original relaxation and violate the
   strengthened one. Three destructive certificate mutations are rejected.
4. **New useful consequence:** every pair of the three exceptional C14
   squares has a width exceeding `5479/5000`. The exact low-low angle box
   in MASTER_LEMMAS.tex can be removed from pair jobs. The previously
   surviving cross-pair test point `m1=m2=1/64` is excluded this way.
   The high-angle diagonal witnesses need S1; the rank cut does not kill them.
5. **C14 certificate availability is resolved for the old merge:** the
   572089984-byte release archive and all 6814 extracted files match the
   pinned manifest. This is an integrity check, not a new full traversal of
   the roughly 50 million merged leaves. Round-2 certificates are not in
   that release and remain a distinct delivery obligation.

The unrestricted interval remains **147/32 <= s_17 <= U**. No better packing,
no matching lower bound and no complete C14 exclusion have been obtained.

## H16 analytic audit

The full article H16_v2.tex was checked, including open/closed boundaries.
A narrow square has a sufficiently long interval of vertical unit chords.
Every tight horizontal/loose vertical four-by-four grid meets each of the
sixteen square interiors; there are exactly sixteen grid points, so this
is a bijection. The admissible kth probe positions are exactly the open
intervals T_k (tight) and A_k (loose). Their connected product is covered
by disjoint square interiors, so one square identity serves the entire
product. The transposed product overlaps it. Taking closures and convex
hulls therefore puts each of sixteen octagons into its fixed square.
Labels are distinct, as is seen from any one admissible product grid.

A free open disk cannot have either centre coordinate in a loose interval:
its open diameter has length one and must meet a tight interval since all
complementary gaps have length less than one. This supplies a point in a
square interior inside the disk. Consequently only 25 closed junction
rectangles remain. Reduction from L<=V to L=V is by containment.

For any two points P,P' of one square with edge-normal frame u,u', the
point q=(P.u)u+(P'.u')u' belongs to the square: its two frame coordinates
belong to the two defining intervals. This is why angle choices for
other squares are irrelevant. The square label is fixed throughout each
covered centre cell; the point pair may change with that square's angle.
An open disk disjoint from a square interior is also disjoint from the
closed square, since the square is the closure of its interior.
Thus a strictly closer-than-1/2 q contradicts a free disk, including contacts.

The producer encloses q with rational intervals for sin² and sin*cos on
32 signed half-angle pieces. The independent A kernel instead proves
positivity of quartic distance polynomials using Bernstein coefficients,
then checks cell containment, disjoint interiors, exact area and contiguous
angle coverage. I checked the polynomial identity, coefficient conversion,
convexity in the centre point and all covering quantifiers. Floats choose
candidates only; acceptance uses rational inequalities.

Fresh results:
- producer v2: 25/25 junctions, 88 cells, PASS, including four frozen
  feasible 16-square-plus-disk controls (also under `python -O`);
- independent A: 88 cells, 88 angle pieces, 352 exact quartic checks, PASS;
- B non-author Thales-circle cover: 88 cells, 1760 exact pair tests, PASS;
- A controls: feasible cross configuration is not excluded; too-large width
  and too-small enclosing angle are rejected; selftests PASS.

The core certificate is independent of optional example files. The first
producer replay recorded their absence; a later replay with all four frozen
controls included passed. These are separate records, not silently edited logs.
The E1-at-V optional input was not copied into the producer's historical
relative path and was not rerun by that script. It is not a proof premise.

The exact constants include 2A+3ell-V=1809/6250000 and
width(2 atan(8101/160159))-5479/5000=61/64291328705000>0.
The angle enclosure used in the H16 proof is an **upper** enclosure. It
must not be used as the endpoint of an excluded low-angle box. Our new
pair cut is instead the lower enclosure `54310919/1073741824`, checked
exactly. Machin alternating bounds and elementary Taylor bounds verify
that the reported 5.79-degree lower threshold rounds in the safe direction.

No claim is made for arbitrary external malformed certificates. In particular
A's reconstructed cells have nonnegative labels and ordered angle intervals
by construction; a future generic certificate-file importer must enforce
these explicitly. B's v2 changes replace assertions with explicit failures;
the original arithmetic and quantifiers are unchanged.

## C14 analytic audit and the real remaining gap

FOURTEEN's token enumeration is unnecessary for (c). The non-author audit's
hand proof is valid: a doubly moving token forces the holes in a fixed row
to move left, increasing the sum of the other three token columns, whereas
each individual column index is nonincreasing. MASTER_LEMMAS.tex reproduces
this argument, its prerequisites, the slider-chain count, S1 and W+ in full.
Constant indices are exactly the pinned core ranges; constant missing
multisets force constant indices by the monotone-sum argument.

For X14, lines through guaranteed core intervals carry unit chords, so a
T-square's gamma-fat interval avoids the four-covered open set. The interval
is connected and lies in one closed complementary component. The strict
inequality min(f)>d removes isolated gap components. Sub-label inequalities
are necessary, not equivalences. At a strict poke, the depth is at most
gamma*sin(t)*cos(t), less than either incident edge's projection length.
Thus the two extreme-vertex edges give the actual chord at the boundary.
Taking a subsequence through one of five windows establishes the boundary
rows. The linked-core rows use the **same** window index: the four covering
chords are ordered by disjoint core boxes. Their lengths and core endpoints
bound that gap before taking the same limit. The frozen independent
DERIVATION.md correctly handles all four sides and signs.

I checked o20_verify.py's full relevant row construction and tree logic:
W14 boxes, optional W+ propagation, live components, weakest box directions,
poke normals, coupled TC, TT, conditional W2 chain rows, S1's eight options,
linked windows, allowed rows on the path, all branch children, all spatial
children, and exact centred Farkas inequalities. S2/ta and incomplete tile
coverage are not used for the accepted point result. Assertions must remain
enabled for this frozen kernel. replay_scoped.py refuses optimized Python
and validates the pinned instances before replay. It checks 12 files, not
an accidentally empty glob. The original controls' printed PASS alone is
not trusted: eight witnesses and three rejected mutations are counted.

The generic W14/X14 proofs also justify the moving-pattern relaxations once
an exhaustive pattern/tiling enumeration is supplied. We have not freshly
replayed or audited all merged enumeration and coverage code in this review.
The older 19/21 constant and 175/190 moving counts remain delivered exclusion
results with master integration pending; the analytic TOK prerequisite is
now discharged. This distinction replaces the earlier blanket wording
"conditional on unaccepted TOK". No new orbit is promoted by the point tests.
The residual si12, si20 and the moving cases require complete angle coverage
and multiset closure; inspect newer round-2 output before allocating work.

The original C14-FOOT demand proof, label witness and historical coverage
text have separate documented corrections. None is used in our accepted
foundation chain. L5 free-disk reports and point-scan/no-improvement evidence
are likewise not premises of these decisions.

## Concrete next mechanism

Use H16-R3's rank restriction to replace each C14 pair domain by a union
where at least one half-angle parameter is at least the certified lower
cut. This is an additional proved branch, not permission to drop unexplored
boxes. Certificate headers and closure must declare the new dependency.
Old complete pair certificates stay valid; old F-domains remain reusable.
Do not reject a low-low pair outside the exactly-three class.

For diagonal core cells with ordered opposite coordinates, S1's eight
alternatives reduce exactly to two positive alternatives. In particular
`12:21` has A=X21-X12>0, B=Y12-Y21>0 and requires
A+B/64>=1 or B+A/64>=1. This saves branching without strengthening the
relaxation. The remaining continuum around the high-angle witnesses must
still be covered. CM9 requires one of the three T widths >2289/2000;
it does not require this of an arbitrary pair. Keep C13 and unrestricted
construction routes alive alongside this finite C14 programme.

## PR and verification review

PR #1 and PR #2 are open drafts, at the source commits above. Both have two
successful exact-replay checks at the recorded snapshot. No blanket merge:
the PRs mix audited results, candidates, historical claims and active work.
Their titles/bodies still contain stale bounds and status descriptions;
each spawner should update its own review summary at its next checkpoint.
Green CI is arithmetic/integrity evidence, not a complete mathematical audit.

B's proposed shared edit P9 is correct: Windows Path ordering and backslashes
made the old 49-candidate wrapper nonportable. The new portable successor
sorts by relative POSIX strings and records those strings. The old frozen
wrapper and its manifest are preserved. The fast checks call the successor
and compare its complete output to the original accepted 49 records.
A PureWindowsPath/PurePosixPath mixed-case regression checks the exact defect;
this is not a claim to have executed on Windows hardware.

MASTER_LEMMAS.tex uses standard article/amsmath/amsthm packages. No TeX engine
was available in this environment, so no PDF compilation is claimed.
