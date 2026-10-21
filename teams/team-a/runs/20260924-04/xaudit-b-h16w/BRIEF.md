# Brief — xaudit-b-h16w (A-20260924-011: cross-audit of Team B H16W(21/20))

Object: the Team B immutable preview `b80738a23fd4fdd0af763ee730b789c2cbc9fa22` (a WIP
snapshot on `origin/codex/team-b-wip`, base `47b91f8`), directory
`teams/team-b/runs/20260923-01/h16w/`: H16W.tex, H16W_rules.tex, H16W_lemmas.tex,
H16W_cert.tex, H16W_results.tex, H16W_limits.tex, cert/ (the full 113,923-leaf
certificate: cert_w1050.json.gz and the others), campaign/, and the checkers. Read
with `git show b80738a:<path>`. Master's scoping: `git show 180c04d:research/master/update-review-20260924/`
(REPORT.md, TEAM_A_NEXT.md item 5). Accepted H16-R3 (width 5479/5000; our
cross-audit `teams/team-a/runs/20260923-03/xaudit-b-h16/`). You authored none of this.

Target theorem: H16W(21/20), NOT 5479/5000 (which was not reached): the
fifteen-narrow-plus-one-arbitrary-square (or disk) statement, and its corollary
from width to third tilt. Tasks, with a verdict each:
1. The exact quantified statement; the new rules (compare them with H16-R3's
   Lemmas A-F); the disk implication; every boundary case (contact, walls,
   width exactly 21/20, the arbitrary square's orientation).
2. The whole-domain certificate assembly ("grafted"): coverage of the full
   parameter domain, how the pieces are grafted, and no gaps at the seams.
   Replay the complete certificate with YOUR OWN exact checker (do not
   import theirs; read it only for the format). The 113,923 leaves at 2
   processes are fine.
3. The corollary: width > 21/20 for the right number of squares implies a
   third-largest-tilt bound. Derive the exact angle and its safe rounding.
4. Controls: E1, Team B's E1 at V, FCUB, and the nine exact 16-square
   packings verified by master (`git show 180c04d:research/master/update-review-20260924/inputs/pack16/`).
   None may contradict the theorem.
5. The final release bytes: check whether B has pushed a formal release
   commit on `origin/codex/team-b` (`git log origin/codex/team-b -- teams/team-b/runs/20260923-01/h16w/`).
   If it has, diff it against b80738a and state which bytes you audited.
Verdicts: SOUND / GAP (exact repair) / REFUTED (exact counterexample) / UNVERIFIED.
