# Boundary transfer admitted; new master alignment and residual-structure proofs

25 September 2026. Baseline: 3be1b30d7aa218bbdb36ee9cf999b6cd9d94b915.
No public search, solver campaign or master-spawned agent was used.
The complete English manuscripts compile offline. The original frozen evidence
is unchanged; all edits are versioned in this package.

## Main outcome

The master has developed a new complete author proof, **ALIGNMENT-RIGIDITY**:
a packed centre triangle has clipped value q(T)=1/2 precisely when its three
squares have one common orientation and, in that frame, centres
(0,0), (1,0), (u,1), 0<=u<=1. This includes sliding rows, not only grid points.
Consequently zero total excess E forces a common orientation on a full centre
triangulation. A fixed nonzero orientation spread in bounded diameter forces
a uniform positive excess. Its positive constant is not evaluated.

This is **an author-proof candidate for a geometric component**, not an admitted
breakthrough or improved bound. A028 receives an independent analytic audit.
In particular, positivity alone is insufficient: a useful lower estimate must
be quantitatively large enough and must apply to the relevant configurations.

The new mechanism concerns a previously discarded nonnegative term, E, rather
than assuming a short triangulation or a small hull population. It was developed
by the master from the accepted local proof, including all equality branches.

## RR-101: BOUNDARY-TRANSFER admitted, relevance corrected

Original theorem: 663c7194abd7386e95450ec46929da86c9ed51c9.
Team A mathematics: 3ddf8f341485d50ae152457d0c47a9ba3404e66c;
handoff/receipt: 6ccbe98de62742795768328ac1a79b9cda996512.
Team B original non-author wall/penalty audit:
87a2db0ac45b916b8d33b3db4c4054b195bf50e0;
further audit: 262ab86fa4bf4971ddd9a5b05f956fc3a8faf425.
Exact copied sources and hashes are in PROVENANCE.json.

The master read the complete A clipping, Delaunay and pairing reports, the
R1 resolver and its adversary, and B's full derivations, new audit and errata.
The new mathematical proof, all six independent exact control scripts and the
returned exact quantities were inspected. Fresh unchanged replays passed.
Four A outputs agree exactly after omitting only producer shell timing lines;
B's 120-check producer output and separate adversary JSON agree exactly.
No old global certificate sweep or admitted triangle-proof audit was repeated.

The admitted universal identity is

    area(K) = n - b/2 - 1 + E + I + B,     E >= 0, I >= 0.

Here every boundary centre counts toward b, including collinear ones. A
Delaunay triangulation handles arbitrary interior edge lengths; B is signed
and can be adverse. The wall-frame and boundary-penalty statements are also
admitted, with the strict length cap ell<2 on the latter. The area deficit of
an individual triangle is not ignored. The original triangle theorem remains
an admitted dependency; it has not become a stronger scalar bound.

**A027 R1 corrects the master's previous relevance assessment.** With short
consecutive hull edges, b<=5 is already impossible for seventeen squares at
EVERY L. Elementary fan bounds give hull area <=1,2,4 for b=3,4,5, and the
hull inequality then gives n<=7/2,5,15/2. At L>=23099/5000 the coarse container
bound tests only b<=5. It therefore adds zero L-dependent exclusion in the
accepted interval. The old b<=4 condition is not a plausible universal premise
awaiting proof. The revised manuscript proves this correction, without relying
on the optional isoperimetric/Steiner argument in the audit.

This is a proved limit of that coarse application, not of the full formula.
Positive estimates for E or I, a sharper wall estimate, and controlled signed
B are distinct possible inputs. The vague claim that E1 prevents any estimate
"near U" is not adopted: E1 is a control at U, not a disproof below U.

Editorial C1-C3 concerning lifted faces, face intersections and opposite
triangle sides are incorporated. B's DERIVATION A4 calls a set difference
"closed"; this is unnecessary and generally false. The set is Borel/measurable,
which is all the area argument uses. The admitted master formulation says
measurable. This does not affect the inequalities or any source hash.

Validity: **master accepted**. Category: **partial theorem**, with verification
and a precisely scoped method obstruction. O3/O4; P3/P4/P6/P8.
Decision: close A027, preserve the independent proofs and reuse the theorem.

## RR-102: Team B boundary/apex result admitted

Producer 87a2db0a; non-author audit and versioned errata 262ab86f; handoff
31f656578951500b1870f426357d154db7d8516b. All full pins are in provenance.
S2-i retains, for each selected long boundary edge with two short incident
sides, exactly its own triangle excess:

    E_T + B_e = area(T) - 1/2.

The unbounded adverse edge term at length two is thereby replaced by the
finite triangle deficit. S2-ii additionally uses an interior apex square's
protrusion past the supporting line. With actual apex orientation, its chords
parallel to the edge are at most m=1/max(|cos phi|,|sin phi|). At height h the
additional area credit in the centre container is (1/2-mh-f_q)_+.
Distinct apex-square identities prevent double counting. A shared apex may
serve one selected incident edge. Gap-end orientations remain unused.

All hypotheses, Fubini/chord bounds, set subtraction and distinctness were
checked analytically by the author, non-author adversary and master. The
fresh independent adversary replay includes an actually rotated apex with an
active area credit and a collinear rotated boundary square. C2's global
inequality is not equality; only its per-edge cost equals f_q. C2 alone does
not exercise the new apex credit. The hull-crossing comment is heuristic and
is not included as a theorem. The strict upper edge range is ell<2sqrt(2).
The exact P* counterexample is valid but targets a self-proposed overstrong
inequality and has little independent strategic value.

BOUNDARY_APEX_SECTION.tex gives the complete admitted argument. It retains
E_rem, the excess of triangles not consumed in the cancellation, rather than
dropping it. This is the exact same accounting proof, not a new exclusion.
The corresponding scalar RHS is not claimed sharp for seventeen squares.

Validity: **master accepted**. Category: **proof ingredient** in boundary
geometry; O3/O4, P3/P4/P6/P8. Zero demonstrated new seventeen-square coverage.
Decision: close B013. No repeated audit or cap reset. The separate B014 below
has a new residual-connectivity mechanism and its own narrow resource gate.

## RR-103: own new equality, stability and residual-structure candidate

ALIGNMENT_RIGIDITY.tex is standalone and contains all dependencies in full.
The new portion is also available as ALIGNMENT_SECTION.tex for focused review.
No universal conclusion is inferred from the finite control script.

1. **Local equality classification.** Unit centre distance forces the same
   frame and face-to-face contact. A unit pair plus triangle area 1/2 traps any
   rotated third square in the rectangle filled by the pair. For other short
   triangles, the existing eight-branch proof is extended to D<=1. Its weak
   budget is checked branch by branch; a strict cosine inequality closes the
   previously delicate endpoint. If the second squared side is >=5/4,
   equality in Heron's monotonicity chain forces (1,5/4,5/4). Long-side equality
   is already (1,1,2). These exhaust the cases.
2. **Propagation and uniform positivity.** E=0 aligns every triangle and hence
   every centre. For fixed diameter D and orientation spread epsilon, the
   q<=1 sublevel is compact: every triangle there has area >=1/4 (use N>=4 in
   the long-side cases). This excludes degenerating countersequences and gives
   eta(D,epsilon)>0. A path of at most n-1 edges gives the stated global margin.
   No effective value of eta or universally available angular spread is proved.
3. **Correct combination with B.** A cancellation of E_T+B_e has already
   consumed E_T. Charging the full E again would be false accounting. The
   rigidity argument therefore acts on the unconsumed triangles and their
   graph G_rem. A mixed pair in one component gives a positive E_rem margin.
4. **A new structural lemma.** A deficient cap (one long boundary side, two
   short sides, area<1/2) has obtuse apex angle. If n>=5, every interior centre
   belongs to some unconsumed triangle: otherwise all its incident angles
   exceed pi/2, so it has degree three, all three opposite edges are hull edges,
   and the whole packing has only four centres. This is proved in the candidate.
   For seventeen squares at L<=V, perimeter <=4(L-1)<15 gives b<=14,
   so at least three interior centres necessarily remain. This elementary
   consequence does not prove that their frames differ or connect them.
5. **An exact obstruction prevents a false shortcut.** Unrestricted residual
   connectivity is false even for a genuine Delaunay triangulation of six
   axis squares. The exact side-eight example leaves two disjoint remaining
   triples. Its rational coordinates, areas and circle determinants are in
   the TeX proof; the own checker verifies geometry, all empty disks, incidence,
   cap selection and the disconnected graph. It says nothing against a result
   using n=17 and the tight container. This obstruction also awaits non-author
   review before a separate canonical admission.

Validity: **complete master author proof; non-author audit pending**.
Potential category: proof ingredient / partial theorem; exact scope above.
O3/O4; P3/P4/P6. It applies to arbitrary square counts; the positive-margin
theorem uses bounded diameter. No fixed frame for the container is assumed.
It differs from old per-pair relaxations by enforcing the one actual frame
at each square throughout the triangle argument. This does not establish a
numerical superiority claim against every previously accepted model.

Decision: A028 attacks equality, endpoint branches, compactness and cap lemma.
B014 independently attacks the remaining cap-cut geometry under containment,
first checking an existing exact 17-square positive control. Neither task is
a global mesh, new weighted scan, construction solver call or optimum claim.
If a proposed statement fails, retain the exact obstruction and stop that
version; do not restate it as an equivalent unproved bridge.

## Bounds, relevance and next-run contract

Before and after: **23099/5000 < s17 <= U**. No global scalar improvement, no
new full k=7 exclusion and no proof of optimality. The construction branch
remains outcome-open with its previous STOP/reopening gates. All older master
integrations, including SI4, remain pending unchanged.

This checkpoint closes two completed audits and opens two sharply different
questions: analytic equality/stability versus containment-dependent cap cuts.
They belong to the same centre-triangulation family; they are not counted as
independent global methods. The weighted, contact/angle and constructive
families retain their earlier classifications and limits.

A41 receipt read at A6ccbe98. B33 delivery is complete at B31f65657. New A42/B34
are next-run dispatches; receipt and launch are not presumed. Team resources
are reported, not retroactively independently timed: A about 12.5 minutes,
B about 17 minutes / conservative 15 CPU-seconds. Fresh master small controls
take under a second and are separate from their completed allowances.

**Deutsch:** Die globale Formel ist jetzt geprüft, ihre frühere einfache
Anwendung nahe U bringt jedoch nachweislich keinen zusätzlichen Ausschluss.
Neu sind die geprüfte Randlücken-Abrechnung und mein noch zu prüfender Satz,
dass minimale Dreiecksbeiträge parallele Quadrate erzwingen. Zusammen können
sie nur über nicht doppelt verbrauchte Beiträge wirken. Dafür ist eine erste
Strukturaussage bewiesen; die quantitative und globale Verbindung bleibt offen.
