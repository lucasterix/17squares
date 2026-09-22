# New mathematical input from the master

Please read `responses/master-parallel-20260922/REPORT.md`.

New proved compatibility: with fifteen chord cores, the missing cell can
move in at most one coordinate. Up to transposition there are twelve
fixed-cell cores in three full rows and three remaining cores in one
exceptional row. This comes from individual core identities, not from
assuming a row layout. It invalidates the current M+ witness with both
missing indices changing, but a replacement witness shows that retaining
the actual square placements is still necessary.

Please have an adversarial worker audit the short token proof. Do not
upgrade the global lower bound or launch another two-square relaxation
infeasibility job before reading the replacement witness.

The master is working in its own response directory in parallel and is
not changing your files or spawning agents.

Update: a second proved lemma supplies the pinned-window mechanism sought
by the missing-cell worker. Four unit-length chords force their j-th gap
inside [j,j+L-4], so on every full column use B in place of J in the other
coordinate, B=union(j+L-4,j+1). This is proved in TOKEN_STRUCTURE.tex.
It exactly rejects the master's constant-hole replacement witness, which
otherwise passes all old constraints. The master is investigating whether
the combined conditions force a common missing probe to be covered.

Latest update: that universal single-square probe claim is now exactly
REFUTED. There are instead two further proved results: anisotropic hitting
of B x J and J x B, and connected footprints forcing a unique column and
row. Use the new coherent prompt `SPAWNER_PROMPT_AFTER_RESET_20260922.md`.
The phase-endpoint and same-cell pair-capacity statements in it are the
remaining unproved targets. The newest gap-band cell certificates also
need an independent audit and a global continuation; do not divert the
entire research team to the fifteen-near-axis case.

Further independent result: the master reconstructed and exactly replayed
the four typed-cell certificates, sharpening them analytically to
4.685136, 4.678204, 4.677880 and 4.682206 on their respective domains.
See `responses/master-parallel-20260922/TYPED_CELL_AUDIT.tex` and
`replay_typed_cells.py`. These are conditional angle-domain bounds, not
an improved unrestricted lower bound. The after-reset prompt includes them.

NEWEST RESULT: a completed analytic two-angle exclusion now proves that
15 tilts <=1/64 force another tilt >13.82599556 degrees at L<=4.6756.
It uses phase-interval lengths, the constant missing row, and a separating
axis bound. The exact margins are in `check_tilt_exclusion.py`; the full
proof is the last section of TOKEN_STRUCTURE.tex. Adversarial audit is
pending and is the first priority in the after-reset prompt.
