# Brief — closure-writeup (standalone proof of the fifteen-core closure, for master review)

Three independent Team A routes (commit `c6f8e6f`) each claim: **no admissible
packing of 17 unit squares in [0,L]^2 with L <= V = 11689/2500 has fifteen
squares of unsigned tilt <= 1/64 rad**. With M1, every packing at L <= V has
at least three tilts > 1/64. Each route passed a non-author adversary:
- A-JX `joint-x-decide/` (`JX.md`, `jx_*.py`, certs) + `xaudit-joint-x-decide/`:
  TEAM-A-R02-JX (CONDITIONAL on TEAM-A-R01-STRUCT) and TEAM-A-R02-JX-R (without
  STRUCT; uses SC1 on 920 leaves).
- A-JOINT `joint-lp-decide/` (`JOINT_BUDGET.md`, `jlp.py`, `verify_certs.py`) +
  `xaudit-joint-lp-decide/`: Theorem J (R has no configuration with F <= D) + SC1.
- A-CORE `core-plus-x/` (`CORE_PLUS.md`, `cert2/`) + `xaudit-core-plus-x/`:
  Theorem A, Theorems B0/B1, Corollary B.
Chain audits: `chain-audit-tkpg-ta1/` (TKPG and TA1 SOUND), `sc1-audit/` (SC1 SOUND,
all 16,120 leaves), `adversary-struct/` + `resolve/adversary-struct-f0/` +
`verify-x5-repair/` (STRUCT SOUND after the X(5) repair).

Write `FIFTEEN_CORE_CLOSURE.tex`: a full-English standalone LaTeX document for
master, in the style of `research/master/*/` theorems. It must contain:
1. Precise statement: quantifiers, domain, boundary conventions (closed
   squares, disjoint interiors, open chords, generic phases).
2. The dependency chain written out: token structure (TKPG), TA1, SC1 where
   used, the derivation packing ⇒ R (family C, `archive/packing17_proof_7pc6f5x7/responses/r3_20260922/family-C/REPORT.md` §1,
   `archive/packing17_proof_7pc6f5x7/responses/r3_20260922/xaudit-family-C/REPORT.md` §1), STRUCT where used. Give each a
   statement, a proof or proof sketch with an exact citation, and its audit
   record (file and commit).
3. The three routes as three independent proofs of the main step. For each:
   the relaxation, the proof of direction, class coverage, the certificate
   structure (counts, verifier, replay command, and hashes of the certificate
   files, including those kept local in `LARGE_CERT_MANIFEST.json`), and the
   adversary verdict.
4. A table of dependencies per route: which of STRUCT, SC1, R and T1 each
   uses, showing that the conclusion survives the failure of any single
   non-shared dependency.
5. Scope and remaining gap: the coverage-map regime R-A disappears; R-B to
   R-E remain; E1 is outside; G is unresolved; the bound is 4.5625.
Also write `claim.json` (`TEAM-A-R02-FIFTEEN`, status `candidate`, with every
dependency and audit). No TeX engine is available: check the structure with a
script. Do not claim more than the routes prove. Cite exact files and
commits. Read the producers' reports, not only their summaries.
