# RESULT — p2-s35-preprint (plan item S3.5, preprint draft)

Directory: `/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s35-preprint`

Timeline:
- Attempt 1: 16:33 to about 17:20. It was ended by the usage limit.
- Attempt 2 (restart): 17:55 to about 18:05, 26 September 2026.
- CPU used: under 0.02 CPU-h of the 1 CPU-h cap (tectonic runs of about 4 s each, Python and Node checks, web fetches).

## Gate report
preprint: pages=64, pdf=yes (tectonic; pdflatex/arXiv compile test pending), citations verified=25/27 fully (26/27 against a primary or registration source; 1 partial: Goebel 1979 chapter; 1 no: private ProjectRepo placeholder), AI-disclosure section=yes (Section 21), open decisions=10 groups in OPEN_DECISIONS.md:
1. authors and affiliations;
2. human review;
3. arXiv category and endorser;
4. licence;
5. data archive and DOI, including ProjectRepo;
6. ancillary files;
7. what to cut or whether to split (64 pages);
8. timing relative to wave 1;
9. courtesy notices, the Gensane–Ryckelynck misprint note and the Mira quote;
10. technical items: the pdflatex test, the date line and the Goebel chapter.

## Deliverables
- `preprint.tex`: a single file, ASCII only, pdflatex-compatible by construction, with `\pdfoutput=1` in line 2 when not under XeTeX.
  - It is assembled by `tools/assemble.py` from the fragments in `src/`.
  - The fragments come from `tools/extract_fragments.py` (verbatim, from SHA-pinned inputs in `inputs/`) and `tools/stage2.py` (asserted edits).
- `preprint.pdf`: 64 pages, 0 undefined references, 1 overfull box of 3 pt that comes from a source table.
- `preprint.bib` (27 entries) and `preprint.bbl` (27 bibitems; must be uploaded with the .tex).
- `CITATIONS_CHECK.md`: entry, source URL, verified (yes/partial/no) and notes, plus a list of attributed facts and a list of items not used. Access date 26 Sep 2026.
- `OPEN_DECISIONS.md`: the decisions for the user.
- `MANIFEST.json`: SHA-256 of every file in this directory.

## Structure of the preprint
- Title: "Local optimality and isolation of Bidwell's packing of 17 unit squares".
- Author block: placeholders only, `[AUTHOR NAMES]` and `[AFFILIATION]`.
- Abstract, then Section 1 (introduction):
  - history: Goebel 1979, Hamalainen 1980, Bidwell 1998 via Friedman's survey and the Kingbird table, Gensane–Ryckelynck, Ellsworth/Alexeev, Trump, Stromquist, Nagamochi, Green 2000;
  - front: Mira, Kleddamag v1.0.0 and v1.1.0 (replayed by us), Guzhou R052, Burns (5 and 6 Aug), Massaccesi, MacIver;
  - jlevy's Squares Project and BC-240 for n = 11;
  - Theorems A–E;
  - "What is known and what is new" (honest priority paragraph);
  - status conventions;
  - organisation.
- Section 2: methods.
- Part I (Sections 3–14): LOCAL-E1, Theorems A and B.
- Part II (Sections 15–19): layered-chain lemma, forcing, pocket theorem (Theorem C), Burns's word (Theorem D), scope.
- Part III:
  - Section 20: certificates and independent checks, including the Kleddamag replay remark, the SHA-256 table and caveats;
  - Section 21: use of AI tools, following arXiv policy (what the agents did, how it was checked, what was not independently checked, no proof-assistant formalisation);
  - Section 22: data availability (dated hash record with total SHA-256 532877b8...444c, `[DATA ARCHIVE; DOI TO BE ASSIGNED]` placeholder);
  - acknowledgements placeholder;
  - bibliography.
- How the status labels were translated:
  - BEWIESEN became a theorem with proof, without a tag;
  - VERIFIZIERT-EXAKT became the tag [computer-assisted] (41 uses), with certificate, checkers, exit codes and SHA-256 in Section 20;
  - FLOAT became [numerical evidence], used only in remarks;
  - VERMUTUNG became a conjecture (3);
  - OFFEN became [open].
- The assembler refuses to write the file if any internal status word, `/Users/` path, non-ASCII character or placeholder token is left in it.

## Checks (all run again in attempt 2 after the last edit)
- `tools/check_math_preserved.py`:
  - 4192 math segments of the four source manuscripts were checked;
  - every segment not deliberately cut appears unchanged in `preprint.tex`, with 8 deliberate cuts and 0 unexplained differences; exit 0;
  - on the tampered copy `build/preprint_TAMPERED.tex` it exits 1.
- `tools/check_numbers.py`:
  - all 753 distinct numeric tokens of the preprint occur in the source manuscripts or the recorded web facts; exit 0;
  - on the tampered copy it exits 1.
- `tools/hash_table.py` together with `tools/verify_hash_table.mjs` (Node, separate code):
  - 63 key files were checked; 56 of them are in the dated record, with 0 mismatches; the TSV hash is OK; exit 0;
  - 2 negative controls (a flipped hash and a missing file) were detected.
- Kleddamag certificate copy (S8): the SHA-256 5f4f0988acc23b738bdf29ee855b9827cda10fce0e12a7b3a78e6923cc5f8dda was re-hashed here and matches the release.

## Changes in attempt 2
1. Remark "independent re-check of the lower bound s17 > 232001/50000" (Section 20):
   - the scope placeholder is filled from the final S8 result;
   - the soundness argument was written out by us in the work-package record;
   - the bound is Kleddamag's result, not ours;
   - the full certificate hash is given;
   - no result of the paper depends on the bound.
2. The date statement in the AI section is now precise:
   - the agents worked on 25 and 26 September 2026;
   - some inputs (the exact data of E1) come from the project repository, 22 to 25 September;
   - the authors must confirm how the AI use in that earlier work is described.
3. Gensane–Ryckelynck (DCG 34 (2005) 97–109): the full text was read (bronze open-access PDF via Springer).
   - Their Section 7 obtains s17 for E1 in two ways: with their algorithm, and from a degree-7 polynomial system solved to 20 digits.
   - The printed value 4.6755300960455 is U with the digit 3 in the ninth decimal place omitted (exact string check; the difference is 2.44e-9). The introduction calls this "apparently a misprint".
   - The priority paragraph is now more precise:
     - the high-precision value from an algebraic model is due to Gensane–Ryckelynck;
     - the minimal polynomials are due to Ellsworth, confirmed by Alexeev.
   - CITATIONS_CHECK entry 4 was changed from partial to yes.
4. Göbel's chapter was searched for again in the CWI repository without success; the entry stays partial.

The mathematical content is unchanged; the check_math_preserved result above confirms this.

## Unfinished / pending
- arXiv compile test with pdflatex: pending, because pdflatex is not installed; only tectonic (XeTeX) was used.
- The assembled preprint has not been reviewed as a whole by a human or an AI reviewer (stated in the Caveats).
- All author, affiliation, archive, DOI, acknowledgements and model-version placeholders are left for the user.
