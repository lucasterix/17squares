# OPEN_DECISIONS — preprint "Local optimality and isolation of Bidwell's packing of 17 unit squares"

Work package p2-s35-preprint, 26 September 2026. Nothing has been uploaded, submitted or sent anywhere.
Files: `preprint.tex` (single file, ASCII, 3189 lines), `preprint.bbl` (must be uploaded with the .tex), `preprint.bib`,
`preprint.pdf` (64 pages, compiled with tectonic), `CITATIONS_CHECK.md`.

Every decision below is yours; the draft contains placeholders in square brackets where a decision is needed
(search the .tex for `[AUTHOR`, `[AFFILIATION]`, `[DATA ARCHIVE`, `[TO BE INCLUDED`, `[ACKNOWLEDGEMENTS`, `[AUTHORS:`).

## 1. Authors and affiliations (required)
- The author block is `[AUTHOR NAMES]` / `[AFFILIATION]`. arXiv policy: AI tools cannot be authors; the human authors take
  full responsibility for the whole content, including AI-generated parts (Section 21 of the draft says so).
- Section 21 ("Use of AI tools") has two placeholders you must fill:
  - what the human authors did beyond setting goals and approving plans (for example, which proofs a human has checked);
  - the Claude model version(s) used. The draft does not name them, because the agents could not verify them.
- It also states that the inputs from the project repository (22–25 September 2026) should have their AI use described
  in the same way (`[AUTHORS: confirm]`).
- Decide whether earlier contributors to the project repository `lucasterix/17squares` are co-authors or are acknowledged.

## 2. Human review before posting (strongly recommended)
- No human expert has read the proofs; each proof was read by one adversarial AI reviewer (draft, Section 20.x "Caveats").
- The preprint as a whole was assembled by scripts and has not been reviewed end to end, by human or AI.
- Recommendation: at least one mathematician reads Part I (Sections 3–14) and Section 17 (pocket theorem) before posting.
  Then update the caveat `[AUTHORS: update after human review.]`.

## 3. arXiv category and endorsement (required)
- Suggested primary category: math.MG (Metric Geometry). Possible cross-lists: math.CO, cs.CG.
- arXiv requires an endorsement before a first submission, or a first submission to a new category
  (https://info.arxiv.org/help/endorsement.html, accessed 26 Sep 2026).
- Decide who asks whom. Natural candidates are established authors in packing problems; do not contact anyone without
  deciding first.
- Suggested MSC 2020 codes (not in the draft): 52C15 (packing and covering in 2 dimensions); 05B40; 90C57 (optional).

## 4. Licence (required, irrevocable on arXiv)
- arXiv options (https://info.arxiv.org/help/license/index.html): CC BY 4.0, CC BY-SA 4.0, CC BY-NC-SA 4.0,
  CC BY-NC-ND 4.0, arXiv perpetual non-exclusive licence 1.0, CC0.
- Suggestion: CC BY 4.0, which permits the widest reuse and is accepted by most journals. Choose the arXiv non-exclusive
  licence if you want to keep journal options maximally open.
- The data archive needs its own licence. Suggestion: CC BY 4.0 for data and text, MIT for code.
- The unmodified Kleddamag certificate copy must keep its MIT licence text (it is in `phase2/S8/s8-kleddamag/data/`).

## 5. Data archive and DOI (required before posting, or state "available on request")
- Placeholder `[DATA ARCHIVE; DOI TO BE ASSIGNED]` in Section 22. Candidates: Zenodo (free DOI, 50 GB limit), OSF,
  institutional repository.
- Size is about 0.86 GB (dated hash record `provenance/PROVENANCE_20260926T115006Z.tsv`, 1178 files, total SHA-256
  532877b8312bcac2e2315a6e6eb8e3fad111e2c711ab4b6081a234e7a702444c) plus later work packages.
- Decide what to include:
  - whether to strip absolute local paths (`/Users/...`) from logs and manifests (likely present in many files; not audited here; the paper
    itself uses only relative paths);
  - whether the session transcripts of the agents are published (Section 21 says they are "available");
  - whether the SLOT cell data (about 1 GB extracted) are shipped, or only their hashes plus the generator.
- The private repository `lucasterix/17squares` is cited as `ProjectRepo`, the only unverifiable bibliography entry.
  - Option (a): make the repository, or the relevant snapshot, public.
  - Option (b): put `SOLUTION_20260922_2045.tex` (SHA-256 abaf43c9...7916) into the archive and cite the archive instead.
  - The placeholder `[TO BE INCLUDED IN THE ARCHIVE]` in Section 22 depends on this choice.
- Do not put third-party PDFs into the archive. The publisher PDF of Gensane–Ryckelynck, fetched for citation checking,
  was deliberately not stored.

## 6. arXiv ancillary files (optional)
- Section 22 mentions that the small checkers could be attached as ancillary files (`anc/`). Examples are the Node.js
  checker of A3 and the pocket-tree checker v2.
- Decide yes or no. If yes, the text should list them.

## 7. What to cut (length: 64 pages)
The draft keeps essentially all mathematics of the four source manuscripts verbatim; cuts so far are only internal
references and status tags (see `build/math_preservation_report.md`, 8 deliberate cuts). Options:
- A. Keep it as one long paper (arXiv has no page limit), and shorten only for a journal.
- B. Split into two papers:
  - Paper 1: Part I, "Local optimality and isolation of E1" (Theorems A and B, pages 7-29 of the draft, about 23 pages);
  - Paper 2: Part II, chain lemma, pocket and Burns (Theorems C, D and E, pages 29-53, about 24 pages).
  - This fits the title better: the present title matches Part I, while Part II is about type-optimality.
- C. Move to appendices or the data archive:
  - the long certificate tables of Section 20 (about 8 pages);
  - the numerical sections of the chain lemma (`ch_numerics`);
  - the instances of the chain lemma for s5 and s10.
- D. Drop the Burns part (Section 18 and the Burns remark). It is a proof of someone else's statement. Keeping it is
  useful but optional.
- Recommendation: B or C. Whatever you choose, the math-preservation check (`tools/check_math_preserved.py`) will then
  list every removed formula, and the cuts table has to be updated.

## 8. Timing relative to ongoing work
- Wave 1 of phase 2 is running. A second independent checker for the Part I certificates is planned but not available
  (caveat "Independence" in Section 20). Decide whether to wait for it, which would remove the strongest caveat.
- Front: the lower bound moved twice in the last week (Kleddamag v1.0.0 on 21 Sep, v1.1.0 on 26 Sep; Guzhou R052 on 25 Sep).
  Re-check the introduction's lower-bound paragraph and `CITATIONS_CHECK.md` on the day of posting.

## 9. Courtesy and priority (recommendation, your call)
- The draft attributes the chain identity, Burns's inequality and the polynomials correctly (see `CITATIONS_CHECK.md`,
  section B). Consider informing people before posting:
  - Sam Burns: we prove his two-certificate bound;
  - jlevy / the Squares Project: our method follows their BC-240;
  - Kleddamag: we cite our independent replay of their v1.1.0 certificate.
- The draft notes a probable misprint in Gensane–Ryckelynck (2005): their printed s17 = 4.6755300960455 is U with one digit
  dropped. Keep this as a neutral remark, or delete it (it is not needed for any result).
- The draft quotes the Mira repository ("separate research has produced evidence and computer-assisted local results
  around Bidwell"). You may want to ask the Mira authors what they mean before posting.

## 10. Technical items still pending
- **arXiv compile test pending.** pdflatex is not installed on this machine. The source is written to be
  pdflatex-compatible:
  - ASCII only, standard packages, no fontspec or XeTeX-only packages;
  - `\pdfoutput=1` in line 2 (only when not under XeTeX);
  - the `.bbl` is included, so arXiv does not need `plainurl.bst`.
  - It has only been compiled with tectonic (XeTeX engine): 64 pages, 0 undefined references, one 3 pt overfull box
    inherited from a source table.
  - Before submission, compile once with pdflatex (TeX Live 2025 or later), or use arXiv's own preview step, and compare the
    page count.
- The date line reads "Draft, 26 September 2026 (not submitted)". Change it on submission.
- Göbel (1979): the book is verified, but the chapter title and pages 179–199 are verified only via Friedman's survey
  (`CITATIONS_CHECK.md` entry 5). Check this with a library copy if possible.
- Acknowledgements: `[ACKNOWLEDGEMENTS: to be written by the authors.]`
