# Brief — ext461-analytic (A-20260924-010: independent derivation of the proof chain)

Read `/private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/28ca2c11-db8f-41e0-b991-e817e3eb68f8/scratchpad/ext461/repo/PROOF.md`, README.md, VERIFICATION.md, ATTRIBUTION.md, the certificate
schema (`global-certificate.json`: read its structure, do not copy it into the
repo), and master's triage package (`git show ed0775d:research/master/literature-review-20260924/`:
REPORT.md, METHODS.md, EXTERNAL_TRIAGE.json, triage_external.py). You authored none of it.
Derive independently, with a verdict each (SOUND / REPAIRABLE with a
proved repair / FAILED with an exact counterexample):
1. strict core containment (the charge is counted on strict cores; is the
   boundary handled?);
2. disjointness including boundary points (closed squares, contact allowed);
3. threshold capacities (why the total weight within any legal core is at
   least the threshold; the budget and surplus arithmetic);
4. all angle symmetries, orientation wraparound, and interval endpoints;
5. legal centre domains: exactly which domain the sweep uses. A superset is
   safe but may weaken the bound; a subset misses legal parents;
6. closed event cells and all degeneracies;
7. rescaling and the strict optimum inequality (derived using attainment),
   giving s_17 > 461300/99853.
Cite the authors and the exact theorem scope. Record your reading depth.
Deliver a line-by-line dependency/objection ledger for the proof.
