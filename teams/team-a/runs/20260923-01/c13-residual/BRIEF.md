# Brief — c13-residual (family A-13: the remaining part of R-C)

`thirteen-core` (at `7bac6d4`, all ten statements adversary-SOUND) leaves: R-C
profiles with t1 > 11.18 deg that obey both certified area budgets, FC1
(b1+b2+b3 <= V-2) and t2 > 1.28, and lie outside the T16, T15NU and NUFF1
orthants (and, conditionally, NURP). For example, four tilts of 12 deg.
`c14-hole-placement` (BGA, HOME-LINE lemmas, TIP-45, LP line packing) gives
tools built for C14.
1. Structural route: combine C13-TOK (three holes; at most one both-mover) with
   the BGA per-box area bound (HOME-LINE: a square whose band boxes lie in one
   box or a diagonal pair covers >= 603/10000 of some box). Four tilted
   squares must fit into the band area of three holes: sum area(T_i ∩ G) <=
   3h^2. Derive exclusions by hole pattern, with exact proofs and
   certificates.
2. Line packing (LP, PROVED): on every open band line with n cores, n disjoint
   unit segments fit in [0,V] minus the open T chords. Use it on three-hole
   patterns.
3. For each surviving pattern, give an exact witness at the level of the
   proved necessary conditions, and name the lost information.
Deliverables: `C13_RESIDUAL.md` (or `.txt`), checkers, and `claim.json` per
candidate (`TEAM-A-R03-C13R-...`).
