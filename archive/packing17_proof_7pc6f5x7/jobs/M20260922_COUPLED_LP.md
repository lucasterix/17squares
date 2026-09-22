# Research attack: a coupled certificate beyond the cell-family cap

Write only to `responses/master22-coupled-lp/`. Read the original packing
predicate and Section B of `reviews/master_live_audit_20260920/MATHEMATICAL_STEERING.md`.
Do not use the existing angle-box certificates as evidence that this task is done:
those use a different, pairwise cell bound.

## Concrete first domain

Try the angle box, in degrees,

    theta1,theta2,theta3 in [6,7],
    theta4,...,theta17 in [-1/2,1/2].

Every vector has three tilts above delta*. The current min-pair rectangular-cell
family cannot exclude it; a proof of that limitation is available from the
master, but you need not use its preferred new geometric approach.
Centres remain completely arbitrary, with no guessed contacts or symmetry.
Aim to prove L>=4.6756 throughout this box, or supply an exact certificate
of the specific obstruction encountered by your proposed relaxation. If a
different explicit box with three tilts >delta* exposes a better mechanism,
justify the change and state its exact domain before claiming coverage.

## Certificate mechanism and required scope

For fixed angles and fixed separating branches the atoms are affine in centres
and L. Select rational nonnegative multipliers and retain their angle-dependent
translation residuals. In the notation of the master lemma,

    0 <= (b+R(theta)) L + c(theta)-H(theta),
    R=sum max(r_l,0), H=(1/2)sum |r_l|.

For b+R>0, a rational interval proof of

    c-H+4.6756(b+R) <= 0

over an angle cell excludes L<4.6756 in the represented branches. Sharpen
the centre half-widths if useful, but prove the altered inequality.

The pair constraint is OR over branches, AND over four vertices within a
branch. A certificate using a partial branch assignment is valid for every
completion only when its support uses common walls and already fixed branch
atoms. To exclude the whole angle cell, cover every discrete possibility.
Handle infeasible branch systems explicitly; never read their solver failure
as a zero objective. Use dual/Farkas data and exact replay, not sampled LP values.

Seek multi-square coupling, cycles in the translation equations, or reusable
partial-branch conflicts. Report which coupling distinguishes the result from
the capped min-pair cell method. A raw enumeration of 8^136 cases is not itself
a plan; derive and test a finite sharing or pruning mechanism on smaller cases.

Deliver either a whole nonzero-width angle box with exact branch coverage and
an independent checker, or a concrete lemma/counterexample identifying why the
current relaxation cannot deliver it. Do not return only the 52-to-17 variable
reduction, decidability, a numerical optimum, or a claim that the remaining
branch coverage is routine. After a blocked mechanism, propose a materially
different coupling before continuing work in the same family.
