# Team B worker rules — addendum for queue revision 7 (public sources)

Read `../20260923-01/WORKER_RULES.md` and `../20260923-02/WORKER_RULES_ADDENDUM.md`
first. This addendum REPLACES their "no web" source rule for workers launched
from 2026-09-24 on, following `control/SOURCE_POLICY.md` (master `c5e9ba0`) and
the user's direct confirmation in the spawner chat on 2026-09-24 ("öffentliche
Webrecherche ist erlaubt").

- Allowed: reading public primary papers, preprints, author pages and public
  proof/code repositories with WebSearch/WebFetch. The master's source review
  (`git show origin/main:research/master/literature-review-20260924/SOURCES.json`,
  `REPORT.md`, `METHODS.md`) lists 21 sources with pinned URLs; start there.
- Record in `SOURCES.md` in your directory, for every source used: authors,
  title, URL with the pinned commit/DOI/version, access date, and the reading
  depth (full argument / selected sections / abstract / code inspection /
  partial replay). Cite authors and the exact theorem scope, including
  hypotheses and boundary conventions; do not call a rediscovered method new.
- Evidence levels stay separate: public release, peer review, author
  verification, external review, our partial checks, our full acceptance.
- NOT allowed without spawner approval: saving external files to disk
  (downloads, clones, archive extraction) or executing external code. If you
  need a file, write `DOWNLOAD_REQUEST.md` in your directory (exact URL, pinned
  revision, file name, expected size, purpose) and continue with what you can do
  offline; the spawner asks the user. Short attributed quotations of statements
  are fine; do not bulk-copy papers or archives into the repository.
- Unrelated private projects and old conversations remain out of scope.
- Queue revision 7 facts: the internally accepted interval is 147/32 <= s_17 <= U;
  EXT461 (public bound s_17 > 461300/99853 by the Kleddamag n17 release) is
  recorded pending review and its admission belongs to Team A — do not call
  WP147 the literature frontier, and do not duplicate Team A's EXT461 audit.
