# CHECK — h16w-f1-check (non-author diff check of the H16W F1/N1/N2 wording repair)

Provenance: transcribed by the Team B spawner from the checker's final reply (wave-9 workflow `wf_0aae2e67-893`).

h16w-f1-check (non-author check of the F1/N1/N2 wording repair of TEAM-B-R02-H16W)

The object is the working copy of `teams/team-b/runs/20260923-01/h16w/`, compared with cfe8ee4 (HEAD ea2f6bec). On this retry I re-ran `f1_check.py`; its output matches the saved `f1_check.log`, and the last line is `F1 CHECK PASS`.

**Overall verdict: SOUND** on all four items. No mathematical change was found.

**Item 1: .tex diffs — SOUND.**
- Only the stated lines changed: results 93 and 104–107, limits 72–79, rules 114–119, cert 80–81. H16W.tex and H16W_lemmas.tex are unchanged, and each file has the same sequence of theorem-like environments.
- The only statement touched is Proposition RS⁺ (E), the N2 fix. I read it by hand:
  - The old "for every h_N ∈ [−h₁,h₁] … θ_N equal to the true orientation" was in effect already about the true θ_N. The new text says so directly, and |h_N| ≤ h₁ is exactly what Lemma EN gives.
  - The "In particular" sentence, which the certificate uses, and the proof are byte-unchanged.
- The results line 93 change (ii) now uses τ₂ > t(5479/5000), which matches the unchanged displayed definition of 𝒩.
- The limits covered/uncovered sets are exact, and E1V lies in the uncovered set. The exact rational checks show t(21/20) ∈ (2.94157°, 2.94158°), t(21/20) is below 2.9416° and above 2.9415° and 2.94°, and t(5479/5000) > 5.79°. The second route through 2 arctan((20−√359)/41) agrees.

**Item 2: no flat "τ₃ > 2.9416" — SOUND.** A whole-file scan of every .tex, with whitespace collapsed so wrapped lines are caught, finds three τ₃-decimal forms:
- τ₃ > 2.9415°, which is safe;
- the quoted counter-form "τ₃ > 2.9416° would overstate M3";
- "τ₃ > 5.79°" at limits:71, an unchanged line about the open w₁ = 5479/5000 target (hypothetical, and safe).

**Item 3: byte identity — SOUND.**
- 62 of the 68 files tracked at cfe8ee4 are identical, including `cert/cert_w1050.json.gz` (sha256 f8f5c465…a64df5), `h16w_certificate.py`, all other code and data, and REPORT.md.
- Six files differ:
  - the four .tex files and `checkpoint.json`, as the prompt allows;
  - `claim.json`, which equals its HEAD blob because spawner commits a8a2e15c and 165bda57 changed it, not the producer.
- Every producer sha256 matches. Only the allowed files and WORDING_FIX_F1.md have an mtime after ea2f6bec.

**Item 4: LF endings — SOUND.** The changed files, all .tex and the note file have no CR and end with a final newline. No tracked file other than the .gz contains a CR.

**Still open for the spawner:** REPORT.md line 11 has the flat "τ₃ > 2.9416°" (F1). REPORT.md line 111 and the `claim.json` `remaining_gap` field still have the N1 wording.

**Replay:** `python teams/team-b/runs/20260924-03/h16w-f1-check/f1_check.py` (expected last line: `F1 CHECK PASS`).

Files are in `C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-03\h16w-f1-check\`:
- f1_check.py
- f1_check.log
- checkpoint.json

Spawner replay note (2026-09-24): after the spawner committed a separate claim.json note (`remaining_gap_as_repaired`, commit fa952bce), a rerun of `f1_check.py` fails only its mtime-based item "only allowed files modified after task start", because of that spawner edit to claim.json; all other items pass. The producer changed only the four .tex files, checkpoint.json and WORDING_FIX_F1.md.

Spawner correction (2026-09-24, after Team A's bounded review 81c9d845): the spawner corrected the transcribed REPORT.md lines 11 and 111 (F1/N1). Consequently `f1_check.py` items that require REPORT.md to be byte-identical to cfe8ee4 now fail BY DESIGN; the producer's .tex repair and all certificate/code bytes are unaffected.
