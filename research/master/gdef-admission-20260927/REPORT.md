# RR-20260927-125: GRID-DEFICIT and its seven audited addenda admitted

27 September 2026. Master baseline 04d4731a13389a00c4d5b7281265f35af022d41d.
Released Team B input 702954e5526fbd0b1b160e347f847ad5b5910c0f; the
independent checker reads a6562315ede5cc21e7a5a4bc923272232bc45d1d.
No new team push. This resolves the retained GDEF-ADDENDA-INTEGRATION review.

**Decision: master accepts the original conditional grid/line statements and
S', BA, BJ, NE, LB, CAP and E_r in the precise corrected scopes below.**
Category: proof ingredient, with verification and exact method-limit controls.
P0/P2/P4; primarily O4. These are analytic theorems; the finite samples are
controls, not their proofs. No new packing class is excluded and no global
bound changes: 23099/5000 < s17 <= U. Full SI4/C14, k7 and OPT remain open.

## Domain and accepted base implications

V=11689/2500, w1=21/20, A=799/800, ell=379/400, delta=411/2500.
There are 16-r closed unit squares N_i in [0,V]^2, 0<=r<=15,
pairwise interior-disjoint, with coordinate projection width at most w1.
O is any open set disjoint from their interiors. O need not be connected;
for these lemmas it need not be a union of disjoint square or disk interiors.

A tight quadruple has first entry <A, last entry >V-A, and successive
gaps <ell. A loose one uses A=ell=1. A grid is their product, in one
specified orientation; the transpose is a separate family. The original
draft's exact open ranges and label conventions are retained.

Each narrow interior meets every such grid. Indeed, for w=cos(t)+sin(t),
the vertical chord has length at least one in the open horizontal window
of length ell(w)=1+w-w^2 about the centre. On 1<=w<=w1, ell(w) and
(w+ell(w))/2 are decreasing. Containment supplies the necessary endpoint
conditions, so a tight quadruple hits the window. A loose quadruple then
hits that open chord. This supplies 16-r distinct occupied grid points.

Compatibility is exactly the per-coordinate offset rule: equal indices
give equal offsets, and increasing distinct indices give strictly decreasing
offsets in the open offset range. Missing entries can be interpolated
strictly between neighbours. Since delta<ell and 5-V<1, the resulting
coordinates are increasing and satisfy the original quadruple definitions.

Consequently every grid contains at most r points of O. If a connected
target set can be completed with r distinct free points to such a grid,
with the target different from all those points, it lies in one narrow
interior. For every target the remaining 16-r grid points must exhaust
the chosen occupied points. The disjoint interiors give a disjoint
relatively open cover of the target set; connectedness forces a single
member. Closure is contained in the corresponding closed square.

Let n(x) count narrow *open windows* containing a vertical line. Then n<=4
because five disjoint open unit-length chords cannot fit in length V<5.
Every window meets a tight quadruple, so sum_k n(x_k)>=16-r. Thus
sum_k(4-n(x_k))<=r. Certified deficits on jointly compatible distinct
labelled lines add within this one quadruple. A sum >r is impossible;
a sum =r makes every further compatible unused line full. On a full line
the ith chord contains the open interval B_i=(V-5+i,i). A full interval
of lines therefore forces each connected rectangle I x B_i into one
narrow interior. Each rectangle has its own containing square.

## Seven addenda: proof checks and exact limits

1. **S', variable anchors.** The grid and its r free points may depend on
   the target. Even the grid family may depend on the target: only target
   membership in the union of the narrow interiors is transferred. The
   preceding counting/connectedness proof still applies verbatim.

2. **BA, boxes of possible anchors.** Closed offset boxes lie inside the
   open offset domain, their translated labelled images lie in O, labels
   are distinct, and their jointly compatible selection set C is nonempty.
   For an unused full label mu, all target points compatible with some
   selection form a convex set: they are the projection of an intersection
   of boxes, strict linear inequalities and equalities. S' therefore
   supplies single-square containment.

   The coordinates separate. After intersecting boxes at equal indices,
   write a group interval [p_g,q_g]. For target index k the possible offset
   interval is (max(a,p_g:g>k), min(b,q_g:g<k)); at a shared index also
   intersect with [p_k,q_k]. C nonempty is essential. To prove sufficiency,
   fix a feasible decreasing chain w and a target offset s in the stated
   interval. For g>k, ranked j from nearest to farthest, set
   w'_g=min(w_g,s-j epsilon). For g<k, ranked j in the opposite direction,
   set w'_g=max(w_g,s+j epsilon). Choose positive epsilon no larger than
   every (s-p_g)/j and (q_g-s)/j that applies. The values stay in their
   boxes and are strictly ordered, since min and max each preserve the
   strict order of these two chains. At a shared index set its value to s.
   This is the complete repaired proof, replacing the original insufficient
   smallness instruction. Shared-index target sets can be closed or
   degenerate in that coordinate; they are not necessarily open rectangles.

3. **BJ, bijection.** A grid saturated by r free points has exactly one
   remaining point in each narrow interior. A second point in one interior
   would also be the chosen point of another, contradicting disjointness.
   For a fixed feasible point- or box-anchor system, its different unused
   labels are contained in distinct squares. Choose one feasible anchor
   selection and complete one grid: its unused points belong to their
   respective convex/connected target sets and BJ assigns distinct squares.
   Therefore different labelled target sets from that one anchor system
   cannot provide an intersection chain inside a single square.

4. **NE, nonemptiness.** For fixed jointly compatible point anchors,
   unused coordinate indices have nonempty allowed intervals: every lower
   bound from a later index is strictly less than every upper bound from
   an earlier index, and all offsets lie inside the open range. This does
   not waive the feasibility check for variable boxes.

5. **LB, line bijection.** Equality in the total line deficit means that
   the sum of window/line incidences is exactly 16-r. Every narrow window
   has at least one incidence, so each has exactly one. This statement is
   for one tight quadruple in one orientation.

6. **CAP, capacity.** Put G_x=(0,V) minus the vertical slice of O. Each
   counted open unit-length chord lies in one connected component K of G_x;
   at most floor(length K) disjoint such chords fit there. Hence
   n(x)<=cap(x)=sum_K floor(length K)<=4. Only components of length at
   least one contribute, so the sum is finite even for an arbitrary O.
   Replacing O by a certified subset only enlarges G_x and cannot lower
   this capacity: old components inside a new component have total length
   at most its length, and the sum of their floors is at most its floor.
   A certified smaller free set therefore gives a sound upper bound for n.
   Chord lengths in these corollaries are clipped to (0,V).

7. **E_r, true-angle coordinate combination.** Suppose each set R_t has
   been proved to lie in one narrow interior, and each later set actually
   intersects some earlier set. Then all lie in the same interior. Their
   union's closure lies in its closed square N. For points P,P' of that
   closure and the true orthonormal normals u,u' of N,
   q=(P dot u)u+(P' dot u')u' lies in N. If a complete angle cover supplies
   points whose q is in O for every angle in each covering interval, the
   true angle gives a contradiction, since open O is disjoint even from N.
   The latter follows from N=closure(int N). All statements must hold
   uniformly over every parameter in a claimed parameter cell.

   Genuine set intersection is sufficient; openness of the R_t is not
   necessary. Contact of closures is insufficient. The exact unsigned
   angle bound is t1=arcsin(w1/sqrt(2))-pi/4. The rational half-angle
   bound h1=25677/10^6 is a **conservative cover**, not an equivalence:
   w(h1)>w1 and h1<sqrt(2)-1 imply abs(tan(theta_N/2))<=h1.
   Using that larger closed interval is safe if it is completely covered.

## Corrections, counterexamples and scope protection

GDEF-ENDPOINT-01 is resolved by the delivered versioned correction. For
nonzero unsigned tilt <=pi/4 the open chord has length >=1 also at
abs(v)=ell(w)/2, where its length is exactly one. At zero tilt the
window endpoints give empty interior chords. The original draft uses
only the valid sufficient implication for the open window; no theorem
depended on the false strict reverse implication. The n(x) convention
continues to count open windows, not all chords of length at least one.

The independent exact controls confirm the named traps P1/P2 (missing
joint selection), PB (pooling orientation/family budgets), DC/DC' (double
counting or forcing targets on charged lines), WA (using an untrue angle)
and TC (chaining through touching closures). These refute those precise
shortcuts; they do not rule out every possible stronger mixed rule or
angle-coupled argument. BA's min/max repair and E_r's genuine-intersection
condition are load-bearing. No dependent statement may use the superseded
sketch or closure contact.

The corollary with fourteen narrow squares, two other squares and a disk
additionally requires the latter open sets to avoid the narrow interiors.
No lemma supplies the required free points, lines or intersection chains
uniformly throughout that configuration space. The known r=2 disk controls
also prevent dropping either relevant square body. The old failed FD2
calibration stays stopped; this admission is not permission to restart it.

## Evidence and reproduction

The master read the original draft, full original audit, versioned
correction, full independent addenda proof and complete independent checker.
Five immutable sources and all seven checker-read input digests are pinned
in PROVENANCE.json. Historical bound/status remarks inside the snapshots
are archival; the current bound is the one at the start of this report.

One fresh unchanged independent control execution completed in 24.86 elapsed
seconds and 24.60 CPU seconds, below the predeclared 60/45-second caps.
The wrapper changes only ROOT/HERE for relocation. Exact constants,
endpoint instances, named geometric traps and pinned witness geometry pass.
The 33,768 BA target cases, 40,968 BJ label pairs and E1V grids are finite
sanity checks. They do not prove the quantified theorems or a continuum
exclusion; those follow from the analytic arguments reviewed above.
No original accepted H16W replay, FD2 search, solver, mesh or worker was run.

## Decision for subsequent runs

Close the GDEF integration backlog and B-20260924-008 after this admission.
Reuse the corrected lemmas and controls without repeated audits. Reopen an
application only for a named new uniform-anchor/line/intersection mechanism
with explicit applicability and a bounded relevance test. Existence of
those witnesses for every r=2 configuration remains a theorem-strength gap,
not a routine implementation step. A030, A031 and B016 remain unchanged.

**Einordnung:** Ein offener Audit ist abgeschlossen; die bedingten
Gitterdefizit-Saetze und ihre Ergaenzungen sind jetzt zugelassene
Beweisbausteine. Das ist Absicherung und Fortschritt in dieser Aufgabe,
kein globaler Durchbruch. Die fehlenden geometrischen Voraussetzungen
fuer einen neuen Packungsausschluss sind weiterhin offen.
