# REPORT — WP147 document v2: cosmetic fixes F1, F2, M1 (Team A check of 5849d32)

Provenance: transcribed by the Team B spawner from the final reply of worker `wpoint` (workflow run `wf_b1f97159-14f` (resumption after the third usage-limit stop, 2026-09-23)). Stored outside `20260922-01/wpoint/` so that the fix check (item 3i: every changed wpoint file is
listed in a manifest) stays green; `REPORT_WORDING_V2.md` is listed in `MANIFEST_WP147_v2.json` and stays byte-identical.

Spawner correction: the report says Team A's kernel audit is pending; it is COMPLETE and SOUND (Team A `931d296`, run 20260923-02). What remains for WP147 is master review.

Non-author check `../wp147-v2-fix-check/CHECK.md`: SOUND (exactly two hunks F1/F2; all 26 environments byte-identical; pinned manifest and all 17 pinned files byte-identical to 65d74da; v2 manifest recomputed; LF only).


- **Claim:** TEAM-B-R01-WP147 (s_17 ≥ 147/32). Unchanged; status candidate.
  - Team A's kernel audit and the master review are still pending.
  - 147/32 < U, so E1 is not excluded.
- **Input:** Team A commit 86881f7, `teams/team-a/runs/20260923-03/wp147-v2-check/` (`RESULT.md`, `REPORT.txt`), read with git show.
  - Document v2: REPAIRABLE, cosmetic only (F1, F2).
  - `wp_verify_v2_1.py`: SOUND.
  - Manifests: SOUND, with note M1.
- **Changes:**
  - **F1:** the title's status line is restored (v2 line 17).
  - **F2:** precision P2 now uses Team A's wording (v2 lines 431–433): traceback printed, log record left at RUNNING.
  - **M1:** `REPORT_WORDING_V2.md` is listed in `MANIFEST_WP147_v2.json`; the note is reworded; a revision record is added.
- **Unchanged:**
  - every theorem, lemma, proposition and proof environment;
  - the certificate `certs/WP_L1176_256.txt` (b91dc884…588f);
  - the pinned premise `wp_verify_v2.py` (67d20201…f068);
  - all 17 pinned files and `MANIFEST_WP147.json` (7c4269b4…4fe9);
  - `REPORT_WORDING_V2.md`.
- **New sha256:** listed in the final reply above.
- **Replay commands**, run from the repository root:
  - `python teams/team-b/runs/20260922-01/wpoint/make_manifest_wp147.py --check` prints MANIFEST OK.
  - `python teams/team-b/runs/20260922-01/wpoint/make_manifest_wp147_v2.py --check` prints MANIFEST V2 OK.
  - `python teams/team-b/runs/20260922-01/wpoint/wp147_v2_facts.py` prints WP147 v2 FACTS OK.
  - pdflatex, twice, in `%TEMP%`: 9 pages, no warnings.
- **Remaining gap:**
  - WP147 still needs Team A's kernel audit and the master review.
  - `wp_verify_v2_1.py` is still not pinned WP147 evidence.
  - G remains open.
- **What an adversary should check first:** that `git diff 5849d32 -- WP147_PROOF_v2.tex` contains only these two changes.
