# CHECK — er6-plus-w-check (non-author diff check of the ER6PLUS W1-W4 wording repairs)

Provenance: transcribed by the Team B spawner from the final reply of `er6-plus-w-check` (wave-10 workflow `wf_eab9377a-ce9` (queue revisions 9-10, 2026-09-24)); report `.md` writes are blocked for subagents.

**Non-author diff check of the TEAM-B-R03-ER6PLUS W1–W4 wording repairs against `55fc512`: SOUND on all four items. No change to the mathematics. Three small citation nits, none blocking.**

To reproduce, run `python teams/team-b/runs/20260924-04/er6-plus-w-check/check_w.py` from the repo root. It uses only read-only `git ls-tree` and `git cat-file`, and writes `out_check.json` and `tex_diff.txt`, both LF.

**(1) ER6PLUS.tex — SOUND.**
- There are 7 changed blocks (old→new lines): 29–30→29–32, 310→312 and 313→315–318 (W3); 388–390→393–399 (W1); 428–429→437–440 (W2); 435→446 and 439–440→450–460 (W4). All seven are in the abstract, the Section 4 intro and title, or the remarks and controls lists.
- No block touches a definition, lemma, theorem, corollary, proof, equation, array or table. All 22 statement and proof bodies are byte-equal, and the labels and Table B are identical.
- The only math removed is `$14$` and `$\mathcal D_T(L)$` from the old W1 sentence. Everything added is prose-level math.
- I checked the new facts against the data:
  - The ρ grid in the tex equals the grid in the producer's `out_mutations.json`.
  - All 13 first-tested values match. In each case the bound is 10 at the previous grid value and above 10 at the listed one.
  - The adversary file (`adv_out_mutations.json` at `55fc512`) gives 10 at ρ = 1/124 in all 13 cases. The four named sets give 11 at 1/120 in both outputs.
  - Nested inner squares imply monotonicity in ρ: the kernel keeps the centre and frame fixed and uses side 1−8ρ.
  - {0,3,4} is the only three-element set that reaches 10. The 25 sets that reach 10 are exactly the up-closure of the six Theorem B sets. Supersets were already in Theorem B (line 324).
- The producer departed from the adversary's W1 text, and the change is correct. By Lemma sep, and because |T| ≥ 3, the near-axis count is between 11 and 17−|T| ≤ 14. The adversary's "11–17" would overstate it.
- The file compiles: exit 0, 8 pages, no overfull boxes, no undefined references.

**(2) Byte identity — SOUND.**
- Raw bytes equal the `55fc512` blobs for `erp_check.py`, `erp_kernel.py`, `REPORT.md` and all seven `out_*.json` files.
- `out_all_log.txt` and `out_explore_log.txt` are CRLF in the working copy but LF in git. After CRLF→LF they are identical. Their timestamps (05:04 and 05:14) are older than the commit (12:15), and `git status` shows them unchanged. So their committed bytes are identical, but the raw working-copy files are not.

**(3) claim.json — SOUND.** Every original key keeps its value and its order; the one raw change on line 36 is an added comma. The only new keys are `coverage_gain_as_repaired` and `remaining_gap_as_repaired`. The producer's hashes match mine.

**(4) LF — SOUND.** `ER6PLUS.tex`, `claim.json`, `checkpoint.json` and `WORDING_FIX_W.md` contain no CR characters.

**Nits (optional):**
- **N1:** W1 cites only Lemma sep(a). Counting the |T| squares as distinct also needs Lemma sep(b).
- **N2:** The tex cites `adv_out_mutations.json` without a commit. `claim.json` already pins it to `55fc512`.
- **N3:** The monotonicity-in-ρ sentence is a small new argument, though it sits outside every statement. I checked it and it is correct.

Files are in `C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-04\er6-plus-w-check\`:
- `check_w.py`
- `out_check.json`
- `tex_diff.txt`
- `checkpoint.json`
