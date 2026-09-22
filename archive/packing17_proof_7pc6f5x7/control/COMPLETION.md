# Acceptance gates for the entire problem

Every unchecked item is an outstanding obligation. Attach exact theorem,
certificate, audit, and build-log paths when marking an item complete.

## Exact value and construction

- [ ] L_* is explicit, not defined as the unknown optimum or by an unexecuted
  quantifier-elimination procedure. An algebraic definition includes a
  polynomial and rational isolating interval plus proof of uniqueness there.
- [ ] L_* > 0 is proved, and all 17 centers and orientations are specified
  exactly. An exact finite construction rule is acceptable if unambiguous.
- [ ] All squares are unit squares obtained by genuine planar rotations.
- [ ] All four vertices of every square are inside the container, and the
  passage from vertex containment to full containment is justified.
- [ ] All 136 pairs have disjoint interiors, with permitted contacts handled
  by weak separation inequalities. A compressed symmetry check proves the
  symmetry and covers every pair rather than assuming it.

## Universal lower bound

- [ ] The theorem quantifies over all real centers and angles for 17 squares
  in [0,L]^2, with L > 0.
- [ ] Every normalization or reduced parameter domain has a proved
  admissibility-preserving map and the needed direction of implication.
- [ ] No fixed contact graph, finite angle set, symmetry, rigidity, generic
  position, or finite search mesh is assumed without a proved sufficiency
  theorem that covers degeneracies.
- [ ] All structural lemmas are proved with their actual hypotheses.
- [ ] If cases or branch certificates are used, their union covers the entire
  original domain, and every branch conclusion has a checked justification.
- [ ] The argument proves L >= L_* for every admissible packing; it is not
  only a local optimum, an asymptotic estimate, or an algorithm description.
- [ ] The endpoint construction and monotonicity establish feasibility iff
  L >= L_* and the claimed equality with the defined infimum s_17.

## Candidate-specific question

- [ ] The exact quantity denoted L_B has a justified specification and
  realization. A similar decimal alone does not identify the construction.
- [ ] Equality or inequality between s_17 and L_B is proved exactly.
- [ ] If equality is false, an exact admissible witness with L < L_B is
  supplied in addition to determining the actual optimum.

## Independence and rigor

- [ ] An independent auditor checks the construction and exact arithmetic.
- [ ] A separate adversarial pass attacks the entire universal lower bound
  and proof dependency graph. All objections are resolved with evidence.
- [ ] No circularity, equivalent unproved missing lemma, numerical premise,
  or problem-specific axiom remains.
- [ ] No prohibited source was consulted. Every imported general result is
  stated with checked hypotheses and does not conceal the target theorem.

## Lean and manuscript

- [ ] Lean uses the original geometric admissibility definition, or a
  representation with proved equivalence to it in the project.
- [ ] The exact construction, universal lower bound, infimum equality, and
  threshold equivalence are formalized. Formalize the candidate comparison
  too once its exact specification is justified.
- [ ] No `sorry`, `admit`, `sorryAx`, unproved hypotheses standing in for the
  answer, problem-specific axioms, or unchecked external oracle is used.
- [ ] Actual Lean compilation succeeds. Axiom audits for the exported
  theorems are saved and contain only accepted foundational axioms.
- [ ] An independent statement audit verifies that the exported Lean
  theorems say what the original problem asks.
- [ ] `final/solution.tex` is a single compilable full-English LaTeX document
  containing a standalone proof. It relies on no omitted local lemma file,
  conversation context, conjecture, or uninspected certificate for its logic.
- [ ] The LaTeX build actually succeeds; the log is retained. Essential
  finite data or a rigorously proved certificate-checking argument is included
  in the manuscript rather than merely linked as unexplained output.
- [ ] `control/state.json` records completion only after all above obligations
  have evidence, and the final response links the real deliverables.
