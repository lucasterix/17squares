# CHECK — wp147-v2-fix-check (non-author check of the WP147 v2 cosmetic fixes)

Provenance: transcribed by the Team B spawner from the checker's final reply (workflow run `wf_b1f97159-14f` (resumption after the third usage-limit stop, 2026-09-23)). Spawner replay: `python teams/team-b/runs/20260923-01/wp147-v2-fix-check/fix_check.py` -> FIX CHECK OK (working tree, before commit).

Overall verdict: **SOUND**. All four items pass on my own check. Checker: `C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-01\wp147-v2-fix-check\fix_check.py` (sha256 26943dc3…087a). Replay it from the repository root with `python teams/team-b/runs/20260923-01/wp147-v2-fix-check/fix_check.py`: it prints FIX CHECK OK and exits 0. The output is saved in `fix_check_output.txt` in the same directory.

**(1) Diff against the 5849d32 blob: SOUND.**
- There are exactly two hunks. Line 17 (F1) now reads `(status: \emph{candidate}, independent audits pending)\\`. Lines 431–434 became 431–435 (F2).
- The new P2 text contains Team A's wording word for word, with `\tv{}` added. Taking the replaced parenthesis out, the rest of the sentence is word-identical after rewrapping.
- All other lines are byte-identical.
- All 26 theorem, lemma, proposition, proof, remark and equation environments are byte-identical (26 in both versions). Both changed ranges are nested only inside `document`, not inside any other environment.

**(2) Pinned manifest: SOUND.**
- `make_manifest_wp147.py --check` prints MANIFEST OK.
- `MANIFEST_WP147.json` is byte-identical to its 65d74da blob (7c4269b4…4fe9).
- Each of the 17 pinned files matches its `git show 65d74da` blob byte for byte, and matches the manifest's sha256, size and LF-only flag.

**(3) v2 manifest: SOUND.**
- `make_manifest_wp147_v2.py --check` prints MANIFEST V2 OK.
- I recomputed sha256, size and the LF flag of all 10 entries from the file bytes; all match.
- `REPORT_WORDING_V2.md` is now listed (M1). It is unchanged from 5849d32 (ee9e7b49…cfeed).
- The producer's quoted values match: `WP147_PROOF_v2.tex` b3d25fbf…d524 (35506 bytes), `make_manifest_wp147_v2.py` d8ee11ea…cd4d (6370), `MANIFEST_WP147_v2.json` f0d6eafd…81bb7 (4757).
- The other listed files are byte-identical to 5849d32.
- Only 4 wpoint paths differ from 5849d32: the tex file, the generator, the v2 manifest and `checkpoint.json`. There are no untracked files. This agrees with the reworded note.

**(4) Line endings: SOUND.** The working-tree tex file has no `\r`, and neither does the v2 manifest.

**Side check.** `wp_verify_v2.py` lines 35–37 say the log is written with status RUNNING at the start and replaced atomically at the end, which agrees with the new F2 wording.

**Not checked:**
- I did not compile the LaTeX myself.
- The checks ran on the uncommitted working tree. Rerun `fix_check.py` after the spawner commits.

**Remaining gap.** WP147 is still a candidate: Team A's kernel audit and the master review are pending. 147/32 < U, so E1 is not excluded, and G stays open.
