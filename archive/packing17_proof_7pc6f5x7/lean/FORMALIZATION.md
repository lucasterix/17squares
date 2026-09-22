# Formalization interface and trust requirements

This file is a specification, not a Lean proof. No Lean compilation has been
performed by the planner, and no installed library has been inspected.

## Original geometric layer

Use the real plane with its usual topology, for example `EuclideanSpace ℝ
(Fin 2)` or `ℝ × ℝ` with its equivalent product topology. Define:

* `unitSquare`: both coordinates in the closed interval [-1/2,1/2].
* `rotation θ`: the linear map with matrix [[cos θ,-sin θ],[sin θ,cos θ]].
* `PackingData`: centers and real angles indexed by `Fin 17`.
* `placedSquare p i`: the image of `unitSquare` under translation by the
  ith center after rotation by the ith angle.
* `container L`: both coordinates in [0,L].
* `Admissible L p`: every placed square is contained in `container L`, and
  for distinct indices the topological interiors of the placed squares are
  disjoint. Keep the hypothesis `0 < L` explicit where needed.
* `s17`: the real infimum of `{L | 0 < L ∧ ∃ p, Admissible L p}`.

Do not define admissibility to mean that a chosen graph or list of separating
axes works and stop there. It must retain the original set/interior meaning.

## Permitted internal representations

Prove equivalence before substituting orientation pairs (c,s) satisfying
c^2+s^2=1, corner inequalities, pairwise separating axes, polynomial formulas,
or other encodings. In particular prove:

1. Every original configuration can be normalized without changing any
   square as a set or changing L.
2. Every normalized orientation pair has a real-angle realization.
3. Vertex containment is equivalent to set containment in this convex box.
4. The exact nonoverlap criterion is equivalent to disjoint topological
   interiors; equality is allowed for contacts.
5. Every further reduction used by the lower bound covers every admissible
   original configuration, including degenerate cases.

The seed arguments are starting material for these equivalences, not axioms.

## Required exported theorem statements

Use explicit definitions of LStar and the witness. The project must prove:

* `LStar_pos`: 0 < LStar.
* `optimalPacking_admissible`: Admissible LStar optimalPacking.
* `universal_lower_bound`: for every real L and PackingData p,
  0 < L -> Admissible L p -> LStar <= L.
* `feasible_iff`: for every real L with 0 < L,
  (∃ p, Admissible L p) ↔ LStar <= L.
* `s17_eq`: s17 = LStar, with nonemptiness and lower-boundedness obligations
  discharged rather than relying on a convention for an empty infimum.
* The exact candidate comparison, after L_B has a justified exact
  specification. If LStar differs from L_B, provide the requested exact
  strictly smaller witness as well as the optimum theorem.

These names are a suggested interface, not permission to assume the theorems.
An existence theorem for an unspecified LStar is insufficient.

## Algebraic arithmetic and computation

For an algebraic constant, prove its root equation and the uniqueness of the
root in its rational isolating interval. Every sign and order comparison
used in a construction needs a proved arithmetic justification. A numerical
approximation, native floating-point check, or guessed polynomial is not a
kernel certificate.

For branch or elimination certificates, implement a sound checker and prove
that acceptance entails the actual target assertion. Include exact data and
prove all coverage claims. Running an external program is not itself a proof
term. Do not replace the needed geometric theorem with an unproved assertion
that the external program is correct.

## Trust audit and actual build

No `sorry`, `admit`, `sorryAx`, problem-specific axiom, circular hypothesis,
or unchecked external oracle may appear in the theorem dependency chain.
Avoid proof shortcuts that add compiler-trust axioms; a kernel-checkable
certificate is the intended endpoint. Standard Lean foundational principles
such as choice, propositional extensionality, and quotient soundness must be
distinguished from added geometric assumptions.

Compile in the actual available Lean environment, without downloading or
searching prohibited sources. Save the tool versions, build command, exit
code, and `#print axioms` output for every exported theorem. Do not call a
project verified because its text contains no obvious placeholders.

An independent auditor must inspect both the definitions and the types of the
exported theorems. A proof of a restricted packing problem with a similar
name does not meet the formal verification objective.
