# Four-line capacity projection: analytic admission only

- RR-20260927-134, 27 September 2026.
- Baseline 9a93daa842c362e6e7093e948491355db10aa7c2; no new Team A/B release.
- Producer and non-author delivery: bffeecc93db148d74bb5e5e5e8903d12869c69af,
  teams/team-b/runs/20260924-07/iface and iface-2b-check.
- Exact admitted statements: AVAILABILITY_v2 section7 propositions7.1/7.3,
  with example7.4(i) at its central phase and precise projection scope.
- Validity: master accepted analytic theorem and elementary examples.
- Contribution: proof ingredient / verification, with limited novelty.
  O6; P0/P2/P5/P8. No newly demonstrated residual-class or scalar-bound gain.

## Admitted statement and complete proof

FOUR_LINE_CAPACITY.tex is a self-contained English proof. For any number N
of unit squares at L<=V, designate A near-axis squares (tilt<=1/64) and let
X be the other squares, at arbitrary angles. For each phase a in(d,s),
s=3937/4000, d=V-4s, and each of the four lines a+ks, define

    E_k = sum over j in X of phi(x_j-a-ks),
    phi(t) = min(1,sqrt(2)-2|t|) for |t|<1/2, and0 otherwise,
    kappa_k = min(4, floor(L-E_k)).

Then all kappa_k>=0 and their sum is at least A. This holds at every phase,
including non-generic ones, in both directions separately; V may replace L,
and any subset of X may be retained. At A>=13 it implies the weaker
UNIT-CHORD-FENCE centre condition. An exact four-coordinate vector satisfies
that weaker condition at every phase but has capacity sum12<13 at a named
phase. At A=10 a seven-coordinate vector has sum9<10 and therefore cannot
occur as those seven centre coordinates in any packing of the stated class.
These examples are coordinate assignments, not legal packings.

The proof derives the chord formula, unit chord through each near-axis
core, interior chord disjointness and generic counting. Its endpoint step
is important: phi is lower semicontinuous, the integer capacities are upper
semicontinuous, and any violation has an open set of phases and therefore
a generic violating phase. Thus non-generic phases and boundary contact
are not omitted. No numerical sample or independently chosen per-phase
allocation supplies that universal statement.

## Checks, inheritance and unadmitted material

Read the full load-bearing chord/counting and section7 proofs, complete
non-author CHECK.md and D1/M2/M5 erratum. The independent review explicitly
rederived the semicontinuity argument. Master reconstructed the proof and
all exact constants, the necessity direction and the strictness examples.
Five original blobs are immutable and hash-bound. The small exact arithmetic
control checks the two examples and the rational core/fence comparisons;
it is not a packing search or a substitute for the proof.

The compiled English proof retains source attribution to the earlier project
chord/line-budget mechanism and to Team B's capacity projection. It makes
no priority claim from file timestamps. D1's source sample statement remains
corrected: reported minimum E1V slack1, with slack2 at nine column phases.
That numerical campaign and the corresponding controls were not rerun or
newly admitted here. The theorem has no dependence on those samples.

ISC is a separate local stress-certificate claim. Relevant source sections
were inspected to separate its scope, but its complete original instance,
helpers, numerical replays and all cross-model repairs are NOT admitted
by this analytic capacity integration. In particular an open centre
polyhedron at fixed rational frames is not an open pose neighbourhood or
the exact algebraic E1 slice. All of its current STOP gates remain.

## Relevance and decision

The capacity condition applies to the whole k=7 class by designating its
ten near-axis squares. This removes no theorem-strength availability gap:
it gives neither a forced fourth owner nor an exhaustive set of exceptional
centre domains on which the condition fails. Its strictness example compares
two projections only. The full line-budget model already implies both,
and novelty against the union of admitted exclusions remains unestablished.
No speed improvement is proved. Whole k7, full C14 and OPT remain open;
**23099/5000 < s17 <= U** remains unchanged.

Admit FOUR-LINE-CAPACITY as a reusable analytic ingredient. B011 remains
closed, revision9 / queue B41. No extra worker, repeated audit, fourth-owner
assertion, phase scan, old numerical campaign or local ISC expansion follows.
For an application require a named unresolved centre domain and a model
that does not already retain these line budgets, followed by a separate
bounded P8 decision. Remaining stage2b controls stay deferred for relevance;
full ISC integration is retained separately with immutable inputs.
A59, A007r25, A030/A031/B016, prior receipts A44/B35, construction STOP rules
and all unrelated pending/deferred items are unchanged.

## German assessment

**Beweisbaustein für B011, analytisch geprüft:** Ein Vierlinien-Kapazitätssatz
fasst notwendige Schnittlängenbedingungen zusammen und gilt auch für den
gesamten Fall mit sieben stärker gedrehten Quadraten. Die Nichtleerheit des
Restbereichs wird damit nicht entschieden: Es fehlt weiterhin eine globale
Einschränkung der Zentren auf Bereiche, die der Satz ausschließt. Gegenüber
dem vollständigen Linienbudget enthält er keine zusätzliche Information.
Keine neue globale Schranke und kein Durchbruch; die alte Rechenkampagne
wird dafür nicht wiederholt.
