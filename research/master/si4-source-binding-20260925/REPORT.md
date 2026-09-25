# RR-086 — SI4 released bytes and exact initial-domain contract reconciled

25 September 2026. Baseline main 0e57358a2f326db384122063f3ffe57dfc0255ef.
This is the next bounded master step on the already pending SI4 integration.
**Category: infrastructure / verification. No new theorem admission or coverage.**

## Fresh team delivery

Team A at 755aa48b02b6cfb9e2639240760c4fb63a157771 contains only the A35
receipt/plan. CORE-BUDGET-SCOPE admission is adopted; A-023/A-024 continue in
their original paths with no budget reset or new worker. No mathematical output
from the global-candidate audit is delivered at this pin. B's released branch
is unchanged at f90b7b1e6953bf10a6665c488ae0659407641ca0. Its -wip branch is
not a released result and was not inspected as proof evidence.

## What is newly verified

The previously pending record said that the full SI4 release digest and original
compressed tree bytes had not been checked. This specific gap is now closed.

- Downloaded release `team-a-c14r3-si4-20260925`, asset 586419847, through the
  repository's GitHub release interface. It is an uncompressed tar containing
  compressed certificate streams; total size **293509120 bytes**.
- Independently hashed the complete asset. SHA-256:
  `3597551435b1337eaf9ad9a4e8820097c56ef17a28379f748869ad41ed964920`.
- Required exactly the **51 expected regular file members**, no additional or
  duplicate paths, links or unsafe extraction paths. Every member digest matches
  RELEASE_TAR_MEMBERS.txt from the immutable prior delivery. The large bytes are
  retained only in the master's local `.git/master-cache/si4-20260925/` cache;
  no large archive or team checkout changes are committed.
- Read the released source, not mutable work4. Exactly **24** SI4 single jobs
  have certificate-root intervals plus labelled residual F intervals forming
  the full closed rational angle interval [1/128,20711/50000], with adjacent
  endpoints and no positive-length overlap or gap. **18** F-domains are nonempty.
  Two single certificate streams are empty; their residual intervals cover the
  whole single domain, so empty streams are not silently treated as exclusions.
- For each of the **ten** released new triple jobs, its initial boxes equal
  exactly the Cartesian product of its three signed single F-domains, without
  duplicate boxes. The triple summary reports no open boxes. Its first actual
  certificate-root box lies inside exactly one initial box. Only this first
  triple root was checked; this does **not** certify all root records or trees.

`ASSET_BINDING.json`, `CERTIFICATE_FIRST_RECORDS.json` and `DOMAIN_CHECKS.json`
separate these facts from geometry and whole-tree coverage. `check_domains.py`
is an independently written Fraction-only metadata/domain checker; it imports
neither tree kernel and executes no producer code. All used files are rebound
to their compressed release hashes before parsing. No accepted certificate's
geometric replay was repeated.

## Analytic interface read, not yet fully admitted

Read the old typed C14X definition and row-direction argument, the original
round-2 merge's proof steps 1--4, its slot-permutation argument, and the complete
SI4 non-author closure/tiling report. The older dependency audit is also pinned.
Its historical statements that C14 foundations were all unaccepted predate the
current **accepted C14-FOUND** registry entry and must not be reused as current
status. C14-FOUND covers the named token, fixed/slider and stated row facts;
it explicitly does not admit the program orbit list or merged tilings.

The remaining chain is concrete:

1. Reconcile the moving-pattern/typed-cell selection and the triple-slot row
   interface with the exact accepted C14-FOUND scope. All rows are per square,
   per pair, or relative to cores, which explains the intended permutation
   argument; the specific implementation correspondence still needs full review.
2. Inspect the pinned kernels and closure implementation. Use both exact input
   hashes and complete-coverage flags; kernel B's old verdict has no certificate
   hash and its old inode argument cannot establish present content binding.
3. Choose the load-bearing **chh_ppp** job for a bounded first content-bound
   geometric replay after that review. A positive selected replay is only that
   job's certificate fact, not admission of the ten-job package or C14 orbit.
4. For full SI4 admission, reconcile all required exact tree/domain evidence
   and its dependence on the still-pending round-2 certificate collection.
   Do not convert conditional moving counts 189/190 into accepted coverage.

The correct reported ten-job total remains 15,399,321 leaves. Those leaf
inequalities were **not** freshly re-evaluated in this checkpoint. No new
counterexample to a mathematical claim was found. The generic interval and
product reconciliation is an admission step, not a new exclusion theorem.

## Decision and relevance

A-007 remains closed; revision 16 is an intake/citation update recording the
newly bound release and the exact remaining master work. Do not restart SI4,
its auditors, C13 or an automatic wider-angle campaign. The master retains the
integration, and all other pending items are preserved. A-023/A-024 remain
unchanged and have priority for new mathematical findings; B29 is unchanged.

Bounds remain 461300/99853 < s17 <= U. The candidate 4.6198 is still awaiting
its separate full independent audit. This checkpoint reduces an old provenance
and domain-checking gap; it does not bring a new scalar bound or a global
optimality mechanism.
