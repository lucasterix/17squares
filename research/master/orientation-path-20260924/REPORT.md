# RR-20260924-035: centre-to-orientation propagation candidate

ORIENTATION_PATH.tex is a standalone analytic proof, compiled successfully.
For any pair of admissible unit squares, relative orientation delta and centre
distance r obey r >= (1+cos(delta)+sin(delta))/2. Wall distances bound absolute
tilts. These are distances on the orientation circle modulo pi/2, so their
upper bounds propagate by shortest paths from the wall-orientation vertex.
No near-axis assumption, fixed obstacle frame or exceptional-count hypothesis.

The resulting width upper bounds feed the globally sorted mixed rank theorem.
The note proves the chain argument for N>(k-1)^2, so k=5 applies to 17 squares
and k=4 to eleven. A separate two-anchor consequence gives an all-angle
forbidden centre lens for two fixed obstacles. This supplies an analytic
negative oracle for the new quartic prototype's orientation_lens control.

The exact rational control excludes a whole 34-dimensional centre box with
radius 1e-4, for ALL orientations, even though every radius-1/2 disk fits and
all disk pairs are strictly disjoint throughout the box. This is an analytic
continuum argument, not a position or angle grid. A conservative exact graph
implementation agrees and retains the legal E1V packing.

Validity: author proof, independent audit pending. Contribution: candidate
proof ingredient and cheap uniform pruning mechanism. It demonstrates extra
information beyond disks but does NOT yet demonstrate new coverage in the
teams' actual residual domains. It leaves E1 and many other centre arrangements
untouched. No scalar bound, global classification, finite centre cover or cost
estimate follows. Audit first; test a named centre-box consumer rather than
start a new large search. The point of the new formulation is to test shared
orientation constraints while all orientations remain variables.
