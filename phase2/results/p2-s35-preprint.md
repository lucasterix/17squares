# Result: p2-s35-preprint

## label
p2-s35-preprint

## dir
/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s35-preprint

## gate_report
preprint: pages=64, pdf=yes (tectonic; pdflatex/arXiv compile test PENDING, pdflatex not installed), citations verified=25/27 fully (26/27 against primary or registration source; 1 partial: Goebel 1979 chapter title/pages via secondary sources; 1 no: private ProjectRepo placeholder), AI-disclosure section=yes (Sec. 21), open decisions=10 groups (authors/affiliations+model versions; human review; arXiv category+endorser; licence; data archive/DOI incl. ProjectRepo; ancillary files; cut/split at 64 pp; timing vs wave 1; courtesy/priority notes; technical: pdflatex test, date line, Goebel)

## milestones
- {"name": "Inputs read and SHA-pinned", "reached": true, "detail": "All four tex sources are copied into inputs/ with SHA256SUMS.txt (attempt 1). The provenance TSV total hash 532877b8...444c was re-checked."}
- {"name": "Preprint assembled", "reached": true, "detail": "preprint.tex is a single file, ASCII only, 3189 lines. It is built from src/ fragments by tools/extract_fragments.py, tools/stage2.py and tools/assemble.py. The assembler refuses to write the file if any status word, /Users/ path, non-ASCII character or placeholder token is left in it."}
- {"name": "Compiled with tectonic, .bbl included", "reached": true, "detail": "64 pages, 0 undefined references, one 3 pt overfull box inherited from a source table. preprint.bbl has 27 bibitems."}
- {"name": "Math preservation and number concordance checks", "reached": true, "detail": "check_math_preserved: 4192 segments, 8 deliberate cuts, 0 unexplained; exit 0, tampered copy exits 1. check_numbers: 753 tokens, all found in the corpus; exit 0, tampered copy exits 1."}
- {"name": "Hash table double-checked", "reached": true, "detail": "hash_table.py plus the Node verifier: 63 files, 56 of them in the dated record, 0 mismatches, exit 0; 2 negative controls detected."}
- {"name": "Kleddamag replay remark finalised", "reached": true, "detail": "Filled from the final S8 result: M=16978369232, Gamma=998727933, surplus 5629, 2048/2048 matched, 10 tampers rejected. The certificate hash 5f4f0988...8dda was re-hashed. The remark states that the bound is Kleddamag's result and that no result of the paper depends on it."}
- {"name": "CITATIONS_CHECK.md", "reached": true, "detail": "27 entries with URL, access date 26 Sep 2026 and a verdict. Gensane-Ryckelynck was upgraded to yes after the full text was read in attempt 2."}
- {"name": "OPEN_DECISIONS.md", "reached": true, "detail": "10 decision groups for the user."}
- {"name": "pdflatex/arXiv compile test", "reached": false, "detail": "pdflatex is not installed. The source is pdflatex-compatible by construction (standard packages, \\pdfoutput=1, no fontspec), but this is untested."}
- {"name": "Whole-document review", "reached": false, "detail": "The assembled text has not been reviewed end to end by a human or an AI reviewer; the Caveats section states this."}

## claims
- {"claim": "preprint.tex changes no mathematical content: every math segment of the four source manuscripts that was not deliberately cut appears unchanged.", "status": "VERIFIZIERT-EXAKT", "evidence": "tools/check_math_preserved.py covers 4192 segments with 8 deliberate cuts and 0 unexplained differences; exit 0. The tampered copy build/preprint_TAMPERED.tex gives exit 1. This is a textual check only; it does not check mathematical correctness.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s35-preprint/tools/check_math_preserved.py", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s35-preprint/build/math_preservation_report.md"]}
- {"claim": "Every numeric token in the preprint occurs in the source manuscripts or in the recorded web facts.", "status": "VERIFIZIERT-EXAKT", "evidence": "tools/check_numbers.py: 753 distinct tokens, 0 missing, exit 0. The tampered copy gives exit 1.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s35-preprint/tools/check_numbers.py"]}
- {"claim": "The SHA-256 table in Section 20 matches the files and the dated provenance record (total hash 532877b8...444c).", "status": "VERIFIZIERT-EXAKT", "evidence": "Two separate programs agree: hash_table.py (Python) and verify_hash_table.mjs (Node). 63 rows, 56 in the record, 0 mismatches, TSV hash OK, exit 0. Negative controls: a flipped hash and a missing file are both detected.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s35-preprint/tools/verify_hash_table.mjs", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s35-preprint/build/hash_table.json"]}
- {"claim": "Gensane-Ryckelynck (DCG 34 (2005) 97-109) print s17 = 4.6755300960455 for E1. This is U with the digit 3 in the ninth decimal place omitted, apparently a misprint; their Fig. 4 states s17 < 4.675531.", "status": "VERIFIZIERT-EXAKT", "evidence": "Read in the article PDF (Section 7, 'Case n = 17'). Exact string check: '4.675530093604550' with character 10 removed equals 4.67553009604550. The printed value minus U is 2.44e-9 (mpmath). This is a bibliographic fact, not a packing bound.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s35-preprint/web/verified_facts.md"]}
- {"claim": "Bibliography: 25 of 27 entries are fully verified against primary sources, including the facts attributed to them. Goebel 1979 is partial: the book is verified, the chapter title and pages only via secondary sources. ProjectRepo (private) is unverifiable.", "status": "VERIFIZIERT-EXAKT", "evidence": "CITATIONS_CHECK.md gives the URL, access date and notes per entry. This is a manual web check, not a computation; the label refers to a completed, recorded check.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s35-preprint/CITATIONS_CHECK.md"]}
- {"claim": "The preprint source compiles under pdflatex, as arXiv requires.", "status": "OFFEN", "evidence": "pdflatex is not installed. The source is ASCII with standard packages, \\pdfoutput=1 and the .bbl included, but it was compiled only with tectonic (XeTeX engine).", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s35-preprint/preprint.tex"]}

## open_issues
- The pdflatex/arXiv compile test is pending: pdflatex is not installed, and only tectonic was used.
- The author, affiliation, acknowledgements, data archive/DOI and model-version placeholders are unfilled and are the user's decision (OPEN_DECISIONS.md).
- No human has reviewed the proofs, and the assembled preprint has not been reviewed as a whole.
- The Goebel 1979 chapter title and pages 179-199 are verified only via Friedman's survey.
- ProjectRepo (private lucasterix/17squares) needs to be made public or replaced by an archive citation.
- Length is 64 pages. The user decides whether to split the paper (Part I / Part II) or move the certificate tables to an appendix or the archive.
- The Part I independent checker rests on one implementation (the Node checker of A3). A second checker is planned; this caveat is stated in the preprint.

## cpu_hours_used
```
0.02
```

## summary
This work package (S3.5) produced an arXiv-ready draft of 'Local optimality and isolation of Bidwell's packing of 17 unit squares' in /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s35-preprint. This was the restarted attempt. Attempt 1 (16:33-17:20) had already built the whole pipeline. It extracts fragments verbatim from the SHA-pinned sources (local_e1_v2, pocket_theorem_v2, chain_lemma_v2, forcing_v2), translates the status labels with asserted edits, and assembles an ASCII-only single-file preprint.tex. The labels are translated as follows: BEWIESEN becomes an untagged theorem; VERIFIZIERT-EXAKT becomes [computer-assisted], 41 uses, with certificates, checkers, exit codes and SHA-256 in Section 20; FLOAT becomes [numerical evidence], in remarks only; VERMUTUNG becomes a conjecture, 3 in total.

Attempt 2 finished the remaining items:
- It filled the Kleddamag scope placeholder from the final S8 result. The remark states that the bound 232001/50000 is Kleddamag's result, that our replay is an independent computer-assisted re-check of the certificate (hash re-verified), and that no result of the paper depends on it.
- It made the AI-use section precise about dates: the agents worked on 25-26 Sep; the E1 exact data come from the project repository, 22-25 Sep.
- It read the full text of Gensane-Ryckelynck. This upgraded that citation to fully verified. It also revealed a probable misprint: their printed s17 = 4.6755300960455 is U with one digit dropped, now noted neutrally in the introduction. The priority sentence now separates the high-precision value (Gensane-Ryckelynck) from the minimal polynomials (Ellsworth/Alexeev).
- It wrote OPEN_DECISIONS.md, RESULT.md and MANIFEST.json (98 files).

After the final edit:
- tectonic produces 64 pages with 0 undefined references.
- The math-preservation check passes: 4192 segments, 8 deliberate cuts, 0 unexplained, exit 0; the tamper control exits 1.
- The number-concordance check passes: 753 tokens, 0 missing; the tamper control exits 1.
- The Node hash verifier passes: 0 mismatches, 2 negative controls detected.

The preprint contains:
- an introduction with history and the current front: Goebel, Hamalainen, Bidwell via Friedman and Kingbird, Stromquist, Nagamochi, Green, Mira, Kleddamag v1.0/v1.1, Guzhou R052, Burns, Massaccesi, MacIver, and jlevy's BC-240;
- an honest priority paragraph;
- Theorems A-E, Parts I-II and a methods section;
- a certificates section with caveats;
- a 'Use of AI tools' section following arXiv policy: what the agents did, how results were checked, what was not independently checked, and no proof-assistant formalisation;
- data availability with the provenance TSV and its total hash, plus a DOI placeholder;
- an acknowledgements placeholder and a 27-entry BibTeX bibliography with the .bbl.

Citations: 25/27 are fully verified, 1 is partial (the Goebel chapter) and 1 is unverifiable (the private ProjectRepo).

Unfinished:
- the pdflatex/arXiv compile test (pdflatex is not installed);
- a whole-document review;
- all author, affiliation, archive and licence decisions, which are left to the user.

Nothing was uploaded, submitted or sent. CPU use was under 0.02 CPU-h.

## key_numbers
- pages=64
- bib entries=27 (25 yes, 1 partial, 1 no)
- math segments checked=4192, unexplained=0
- numeric tokens=753, missing=0
- hash rows=63, mismatches=0
- computer-assisted tags=41, conjectures=3
- MANIFEST files=98
- Gensane-Ryckelynck printed value - U = 2.44e-9 (misprint)

## corrections_to_prior_work
- CITATIONS_CHECK entry 4 (Gensane-Ryckelynck) changed from partial to yes after reading the full text. The intro and priority paragraph are now precise: GR give a high-precision value from an algebraic model, and their printed value contains a probable misprint. The minimal polynomials are due to Ellsworth/Alexeev, not jointly to GR.
- The AI-use section previously dated all agent work to 25-26 Sep. Inputs from the project repository date from 22-25 Sep; this is now stated, with an authors' confirmation placeholder.

## next_steps
- Run a pdflatex compile (TeX Live) or arXiv's preview and compare the page count.
- The user fills the placeholders and decides the items in OPEN_DECISIONS.md: authors, endorser, licence, archive/DOI, split or cut.
- Have a human expert review Part I and the pocket theorem, then update the caveat.
- Do a whole-document review pass of the assembled preprint.
- On the posting day, re-check the lower-bound paragraph against the live repositories.
