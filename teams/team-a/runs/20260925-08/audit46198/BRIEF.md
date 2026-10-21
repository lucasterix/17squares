# Brief: audit46198 (queue A-20260925-023 revision 1: non-author ANALYTIC audit of the NEW 4.6198 global-bound candidate)

You are NOT an author. Object: `research/master/global-geometry-20260925/` at main a0672b0. Read these files via git
show: REPORT.md (RR-081), RESEARCH_THEOREMS.tex, candidate_46198.json (a local copy is at
`teams/team-a/runs/20260925-08/replay46198/inputs/`, with sha256 55bd4599...0056), GLOBAL_CANDIDATE_CHECKS.json,
PROVENANCE.json, REPLAY.md, scan_bounded_L.js, scan_general_L.js and check_global_candidate.py. Also read TEAM_A_NEXT.md
there, in particular the A-023 section. The earlier admitted EXT461 audit (runs/20260924-03, ext461-*) is background;
do not rerun it.

**CPU:** the spawner is running the full independent replay on 2 processes (`teams/team-a/runs/20260925-08/replay46198`).
Your own checks must stay SMALL: exact spot arithmetic, no sweeps, at most about 3 CPU minutes, one process.

Audit the actual implication for ALL poses. That is, the new container side is L' = A * 23099/5000 with
A = 99853/100000, so the physical side is 2306504447/500000000. Check each of the following:
1. Integer point translation. Multiply the coordinate denominator by 10 and add 4447 to each coordinate. Check that
   D4 index invariance and the triple indices are preserved exactly.
2. A and L scaling. Check the exact relation between physical side, parent side and the charge argument.
3. Closed orientation coverage: angle chaining over the whole orientation range, including the irrational diagonal
   end.
4. Strict core containment for every parent orientation. Check that the inner cores lie strictly inside the parents.
5. Legal-centre domain direction. The centre square half-width is L'/2 minus (A/2 times the minimum endpoint value
   of cos + sin). Check the safe direction, the endpoint minimum and the concavity argument.
6. Generic cell to closed domain. Check that the upper semicontinuity of the logical charge carries the bound from
   generic cells to event lines and to the domain boundary.
7. The nonnegative two-of-three mass count: each site and each triple is charged at most once. Check the budget
   M = 16998427356 and the surplus 17*1000020517 - M = 1921433 > 0.
8. Endpoint exclusion and compactness, which together give the STRICT bound s_17 > 23099/5000.
9. The exact container-constant change in the scanner (scan_bounded_L.js versus the previously audited scanner).
   The hard-coded constant was replaced by exact rational parsing, and bounded-prefix reporting was added. Review
   this new interface line by line. Its unchanged geometric body was audited before, but that does not waive review
   of the new interface.
10. That indep_sweep.py's load_cert/check_row genuinely accept the new rational L and coordinate denominator, i.e.
    that the independent kernel really checks the NEW domain and not the old one. Read the code and cite the exact
    lines.

For each item give a verdict SOUND / REPAIRABLE / FAILED / UNVERIFIED, with its derivation. Give concrete defects.
Agreement of numeric outputs is NOT a proof audit.

Attribution: the weights and catalogue are external (Kleddamag / Guzhou / Levy-Guzhou-Mira lineage). The master's
contribution is the enlarged-domain certificate.

Accepted bound until master admission: 461300/99853 < s_17 <= U.
