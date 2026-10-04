# Root prototype gate (written before solver execution)

Purpose: test the proved one-body quartic construction as an exact finite solver,
including free translations, contacts and isolated irrational orientations.
This is a new mechanism, not a numerical retry of TLS or FD2. The analytic proof
at a0ae5580 is already assigned to independent B audit; no general solver has yet
been claimed implemented or audited.

Inputs: rational fixed squares, rational container, prescribed side, optionally
an additional rational closed axis box for the centre. The centre-box extension
is proved in CENTRE_BOX.md. All obstacles remain fixed. No global coverage claim.

Controls: legal missing-square extension at E1V; a rotated-only local placement;
an isolated quadratic-orientation example; a nonextendable square block; a
three-obstacle gap that admits an inscribed disk but no square in a specified
nonzero centre box. Rational/quartic root contacts and identically zero rows
must be retained. Exact decisions only; no floats for admission.

Limit: one process, at most 60 wall seconds per attempted control, and at most
one negative target beyond these named controls. A cap returns INCONCLUSIVE,
never infeasible. Do not increase obstacle count or budget after a cap. No full
16-body cover. Implementation failures may be repaired with targeted controls.

Success: complete exact positive/negative decisions on the stated controls and
an auditable event/branch count, or a concrete implementation/theorem defect.
A future research-scale consumer needs a separate relevance decision. This
prototype is author work and needs independent software audit before reuse.
