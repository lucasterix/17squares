# Team B: independent search for better actual packings

The target is determine s_17, not confirm E1. Read PLAN.md and PROBLEM.tex.
Keep a construction-search family live alongside lower-bound work. Use the
existing two-team structure and do not fix agent counts by method.

At the next safe planning boundary:

1. Adopt relevant actual-packing work already running, but distinguish it from
   relaxation-only searches or local falsification inside fifteen-core classes.
   Those are not substitutes for unrestricted constructive search.
2. Launch a diverse original portfolio. At least one independent formulation
   starts without E1's geometry, fixed angle list, symmetry or contact graph.
   Use bounded batches, free angles/signs and mechanisms that change adjacency.
   Preserve methodological independence until concrete successes/gaps emerge.
3. Deliver an executable runner and completed campaign records, including
   actual square data, feasibility residuals and honest failed-search budgets.
   Run global actual-square validation on every retained feasible candidate.
4. Supply exact rational candidates in CANDIDATE_FORMAT.md where possible.
   Test the prototype first on control_packing_at_V.json: it must pass geometry
   and fail --require-improvement. Optimizers must not earn credit by shrinking
   squares, allowing overlap or reporting a core/line relaxation as a packing.
5. When a candidate seems to beat U, freeze it immediately and prioritize exact
   certification. Retain the floating original and the rational/algebraic
   reconstruction separately. Give A immutable inputs for independent audit.
6. In each handoff report what construction work actually ran and why the next
   batch changes the explored configurations. No result proves a lower bound.

Keep WP repair/audits running; do not use this new track as a reason to abandon
them. The 9-degree and other pending exclusions may be diagnostics, but cannot
be imposed globally as hard search restrictions until accepted. Any candidate
apparently contradicting a proved lemma gets exact checking on both sides.

Write only under your own team run. Use unique worker directories. Store
candidate and campaign records, immutable source commits, evidence and remaining
gaps; commit and push bounded checkpoints. No web/external mathematical sources.
