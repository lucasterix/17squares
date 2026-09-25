# Reproduction and safe reuse

The new checks are exact and small. They do not replace the pending complete
7853-row independent sweep. Source paths and hashes are in INPUTS.json.

The four scripts listed in REPLAYS.json are unchanged independent code and write
beside themselves. Run in a scratch copy preserving this package's repository
relative depth and access to the pinned Git history, not over frozen outputs.
For audit46198/audit_checks.py pass inputs/EXT461_BASE.json as its sole argument.
Scope and resolver scripts read immutable Git blobs. No downloads or python -O.
Compare all resulting fields to EXPECTED_*.json; CPU seconds may differ.

The reusable scanner is scan_bounded_L_guarded.js, SHA-256
424e156b8f07b4ee17c908e98bb16020505056223592f4dc8e1e66a17d98aca2.
It reads A from the certificate; an explicit --A must agree. Geometry matches the
inherited audited body. Do not use the old unsafe default. The old fixed-instance
gate is supplemented by inputs/resolve/audit46198-item9/check_item9.py, which
checks parent_side against certificate A, recorded command flags and all rows.

IMPORTANT DATA ROLE: research/master/global-geometry-20260925/candidate_462_base.json
is SITE/TRIPLE/WEIGHT SOURCE ONLY. Its inherited entries/minimum_units/bound fields
are not certification. Its own row-zero core at the contained parent P has charge
396826169 < minimum_units 999907492. This refutes the uniform-minimum field, not
the mathematical inequality s17>231/50. That target remains uncertified here.
See SITE_SOURCE_ONLY.json. Never classify this source-only file as a passing bound.

The old certificate and all weighted sites/triples retain external provenance
from Kleddamag / Guzhou / Levy-Guzhou-Mira as documented in the original package.
LICENSE_EXTERNAL.txt accompanies the frozen data copies.
