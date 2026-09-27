# A global bound admitted; a new geometric mechanism tested before scaling

25 September 2026. Baseline: a871e2a6922138ea8567e7d711dee859bd1977c0.
This checkpoint combines completed admission with original master mathematics.
There is no optimality breakthrough. No new full numerical search was run.

## RR-091: EXT46198 is now admitted

**Master accepted / global_bound (Schrankenfortschritt).** The accepted interval
changes from `461300/99853 < s17 <= U` to

**`23099/5000 = 4.6198 < s17 <= U = 4.67553009360455...`.**

The exact gain is `4447/499265000`, approximately 0.00000890709. This is an
unrestricted strict bound: no restriction on angles, contact graphs or centre
positions. It is a small quantitative improvement, not a matching lower bound
or a major resolution of the geometric complement near U.

The original complete master certificate is frozen at
2e21b78750e89364c4732a165f48946c8369411a. Its non-author analytic audit,
boundary arguments, data audit and interface repair were already integrated
at 388cef88fc7cdd96c1496387ec865be12fbce9d7 (RR-087).
The remaining obligation is supplied by Team A's complete new replay at
9a0428b0 and non-author reconciliation at e9bb30fe; full pins are in PROVENANCE.json.
The latest handoff read is 62fb43cbde9be5f081a77447dc9dd3432b8a6756.

Performed in this checkpoint:

- Read the complete reconciliation argument, code, records and invocation.
- Copied the immutable new replay outputs and unchanged independent kernel.
- Reviewed again the independent kernel's safe domain projection, slab events,
  positive union-of-pairs implementation and minimum direction. Argmin agreement
  alone is only an upper-bound witness; the admitted exact sweep is essential.
- Replayed the non-author reconciliation with only path/commit-spelling changes
  in a separate portable copy. Its entire JSON result equals the frozen original.
- All 7,853 distinct rows occur exactly once, all minima agree with the NEW
  primary outputs, all exceed the threshold, and all exact argmin checks pass.
- Both full hashes match the admitted inputs: certificate 55bd4599...0056 and
  independent kernel 46da3547...49df. The range splits differ, but both partition
  the complete row set. The independent run was fresh, not an old-data cache.
- Minimum 1,000,020,517; mass 16,998,427,356; exact surplus 1,921,433.
  Both processes exited zero; 2,224 seconds elapsed, approximately 73 CPU-minutes,
  below the original caps. No new full sweep was necessary or performed here.

The mathematical chain is now complete for this bound: exact core containment,
complete orientation cover, full generic-cell lower charge, closed-boundary
extension, disjoint site/triple counting, scaling, and compact attainment.
The inherited scanner's unsafe default was a real reuse defect, not cosmetic.
The frozen primary explicitly used the correct A; the repaired scanner and full
independent agreement resolve that objection for this result.

Both engines share the input weights and catalogue. Their agreement alone would
not audit that common interpretation. The separate exact data/D4, containment
and analytic checks are part of admission. Preserve this distinction and the
external Joshua Levy / Guzhou / Mira and Kleddamag source lineage. Our new work
is the enlarged-domain certificate and proof, not invention of the weights.

Decision: close A-023; no third full replay, automatic target ladder or duplicate
analytic audit. Historical EXT461 remains valid and attributed. OPT and G remain
unresolved. The k=3, larger-angle k=4 and k>=5 complements near U do not disappear.

## RR-092: WALL-SHADOW — new author theorem, with a decisive negative application

**Author proof / candidate proof ingredient and method obstruction.**
The full English, compilable argument is WALL_SHADOWS.tex. Independent audit
is requested before admission. It supplies two concrete new statements.

For any square of side A contained above a wall and any point of it at height
y <= h <= A/2, its chord at height h comes within

`[h/(A-h)] * (h-y)`

of that point horizontally. The inward loss at the wall is quadratic in h,
not the linear loss of a general 45-degree cone. Explicit edge formulas prove
this for all orientations, including horizontal edges, reflected frames and
vertices; the finite controls are not the continuum proof.

This permits a genuine outer augmentation of strict inner cores. Raise a site's
two test points to a common wall-parallel line, adding a positive horizontal
margin. If both lie in one core, every other wall-contained square covering
that site would overlap its parent. A unique-nearest-wall convention, omitting
all ties, also prevents two different wall shadows from double-counting a site.
The augmented sets are pairwise disjoint and D4-equivariant, so the admitted
site/two-of-three counting argument applies unchanged. This works for every n,
not only seventeen, and adds no small-angle or fixed-pattern assumption.

For rectangular cores, a site's capture region in centre space is a union of
at most two rectangles. Thus there is a finite exact sweep formulation. It has
NOT been implemented or run as a full new certificate.

The exact positive control has an augmented charge of one although every
parent-contained core has charge zero. The mechanism therefore escapes the
logical parent-contained restriction in EXT-462-FIXED-CHARGE-CEILING.

**Crucial relevance test:** it nevertheless fails on our actual frozen 4.62
witness. For that parent, every proposed shadow for EVERY admissible h, eta and
core lies in its extension to the bottom/right walls. The entire extension has
exactly the same 589,901,223 charge as the parent, far below M/17. This is an
analytic all-parameter containment argument plus exact membership enumeration,
not a finite failed parameter search. The earlier scope resolver independently
recorded this extended-rectangle charge; the new point is its uniform role as
an upper bound on the shadow construction.

Author checks: fresh direct enumeration of all 8,988 sites and 2,008 triples;
exact positive control; 630 rational chord controls from polygon intersections;
full TeX compilation. The new theorem, including its obstruction, remains pending
non-author review. No shadow sweep or 4.62 campaign is authorized. Reopening needs
changed weights/relative sites or genuinely additional collective geometry,
plus a concrete gain not already blocked by this witness. This is strategically
useful rejection of a plausible expensive extension, not a breakthrough.

## RR-093: Team B's SN-REDOCK pilot is delivered and stops

**Triaged non-author-checked report / no_demonstrated_gain.** Producer and pilot
adversary at 76525b12 are read; latest B handoff is
0e7193eff225f6abd2588b458d16dd5466ddddf5. Key reports and records are copied.
This master checkpoint reconciles summary counts; it does not independently
replay all 106 packing files or every operational check.

The pilot passed 11 controls. Mild starts succeeded 100/100, but led to one
packing, E1V, with zero discrete search steps. Scrambled starts succeeded 0/100.
The preregistered S2 stop therefore applies. The non-author checker re-admitted
all successful files exactly and reports no improvement over U and no evidence
of an implementation fault. This does not prove none exists.

Accept the stopping decision. No Stage W, increased limits, extra seeds, or
restart under another name. The outcome-open construction branch continues
through a distinct bounded one-square-extension repair diagnosis described in
TEAM_B_NEXT.md, with a geometry gate before any larger run. It is not a theorem
or a promise of a better packing.

## Reproduction and next work

From the repository root, without -O:

    python3 research/master/collective-charge-20260925/reconcile_portable.py
    python3 research/master/collective-charge-20260925/check_shadows.py
    tectonic --only-cached research/master/collective-charge-20260925/WALL_SHADOWS.tex

PROVENANCE.json binds copied inputs; MANIFEST.json binds this package. Frozen
prior packages remain unchanged. Queue A38 closes the completed global audit
and requests only the new bounded shadow audit. Queue B30 closes SN-REDOCK and
opens the bounded construction diagnosis. Existing pending master integrations,
including SI4 source-bound geometry, are retained.

The next substantial lower-bound advance needs genuinely new information beyond
the frozen weighting and its demonstrated obstructions. Neither the existence
of more agents nor a longer scan supplies that missing implication. The present
work establishes a real, small global bound and tests one new candidate mechanism
rigorously enough to stop its unproductive application before scaling it.
