# STATE — p2-s35-preprint (S3.5 Preprint)

Start: 2026-09-26 16:33:08 CEST. Wall-clock budget 360 min -> hard end 22:33; 75% mark 21:03.
CPU cap: 1 CPU-h. CPU used so far: ~0.00 CPU-h (reading, web fetches, version print).

## Done
- 16:33 dir created; read PLAN v2.1, G1 report, HANDOFF, LOCAL_E1_ASSEMBLED, S7 RESULT+sources.json,
  S3.1/S3.2/S4.1 results, S8 STATE (S8 still running until ~18:40), all four tex inputs in full
  (local_e1_v2.tex, pocket_theorem_v2.tex, chain_lemma_v2.tex, forcing_v2.tex), S4 hmin_exact.py/log.
- Provenance TSV total hash re-checked: 532877b8...444c (matches PLAN §6).
- 16:36-16:43 web verification (read-only WebFetch/WebSearch, access date 2026-09-26) of:
  Kingbird squares_in_squares (n=17 Bidwell 1998 based on Hamalainen 1980; n=5 Goebel 1979; n=10 Stromquist 2003;
  n=11 Trump 1979), Kingbird square-17.svg (Gensane-Ryckelynck before 19 May 2004; Ellsworth 4 Jun 2023, Alexeev;
  P_L identical), Friedman DS7 (doi 10.37236/28, v. 14 Aug 2009; Bidwell 1998 priv. comm.; Green 2000 (40sqrt2+19)/17;
  Goebel ref MCT 106 pp.179-199; Stromquist, Nagamochi, Kearney-Shiu refs), Stromquist EJC 10 R8 (doi 10.37236/1701),
  Nagamochi EJC 12 R37 (doi 10.37236/1934), Gensane-Ryckelynck DCG 34(1) 97-109 (Crossref), arXiv AI policy (3 points),
  arXiv licences + endorsement, Kleddamag releases v1.0.0 (461300/99853, a499e2c, 21 Sep) and v1.1.0 (232001/50000,
  13821dd, 26 Sep; Codex statement; MIT), Guzhou commits 3bf1095 (4.62002) and 6f64e4b (4.62003), jlevy PR #235
  (R052 = 231001/50000, V4/C3, open), Mira README (46129999999859/9997499999900 = 4.6141535..., 87f09ef 20 Sep),
  jlevy README + BC-240 + RESULTS.md T-035/T-036, Burns posts (5 Aug near-record; 6 Aug LB 4.4811 proposal),
  Massaccesi blog (21 Aug, 4.5058?), MacIver audit report (2026-08-08, (40sqrt2+19)/17+1/200), software refs
  (Arb, HiGHS, NumPy, SymPy via Crossref; mpmath site/PyPI; python-flint GitHub), Claude product page.
  NOT verified: MacIver's H(delta) attribution (S7 claim) -> not used in preprint; Goebel chapter text (only book record).

## Next
- build preprint.tex via tools/make_preprint.py (asserted extraction/replacements from the 4 tex sources + new sections)
- compile with tectonic (keep .bbl), checks (numbers concordance, hashes table), CITATIONS_CHECK.md, OPEN_DECISIONS.md

## Progress 17:20
- Built pipeline: tools/extract_fragments.py (stage 1, verbatim pieces, SHA-pinned inputs, label prefixes le:/pk:/ch:/fo:),
  tools/stage2.py (asserted status translation / cuts / refs), new text in src/0*.tex, tools/assemble.py -> preprint.tex
  (ASCII-only, no status words), tectonic compile OK (64 pages, 0 undefined refs, one 3pt overfull box from source).
- Checks: tools/check_math_preserved.py (4192 math segments, 8 missing = deliberate cuts/layout, 0 unexplained; tamper
  control exit 1), tools/check_numbers.py (753 numeric tokens all in corpus; tamper control exit 1),
  tools/hash_table.py (63 key files, 56 in dated record, 0 mismatch) + tools/verify_hash_table.mjs (Node, exit 0, 2 neg controls).
- CPU so far: negligible (< 0.01 CPU-h).
- Pending: S8 final result (Kleddamag scope sentence, placeholder in src/06c), CITATIONS_CHECK.md, OPEN_DECISIONS.md,
  MANIFEST.json, RESULT.md, PDF review of Part II and back matter.

## LEAD NOTE 2026-09-26 17:58 CEST (restart after interruption)
Written by the lead because task prompts stay unchanged for restarts.
- Your first attempt (16:33 to about 17:20) was killed by the account's usage limit, not by your work. You are the RESTARTED attempt (rule 4): continue from this file, do not redo finished work.
- Wall clock: about 47 min used. Remaining wall-clock budget = 313 min from your new start (run date); stop launching new computations when 75 % of the TOTAL budget is used. CPU caps are cumulative.
- TOKEN ECONOMY (new, important): the usage window was exhausted twice today. Keep tool outputs short (tail/grep/head, summaries, no full-file dumps), do not re-read large files, batch small steps into one command, avoid long polling loops that print much.
- No background process of yours is running. S8 is finished (/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S8/s8-kleddamag/RESULT.md): Kleddamag v1.1.0 is independently replayed by us (VERIFIZIERT-EXAKT: M, Gamma = 998727933, surplus 5629, 2048/2048 intervals matched, two own code paths, 10/10 tampers rejected); cite it that way.

## RESTART 2 at 17:55 (attempt 2 start)

- 18:00: filled Kleddamag scope (S8 final), AI-date sentence refined, Gensane-Ryckelynck full text read (entry 4 -> yes; misprint note in intro; priority sentence precise), rebuilt: 64 pp, 0 undefined, math check exit 0 (tamper 1), numbers exit 0 (tamper 1), node hash verifier exit 0.
- 18:02: OPEN_DECISIONS.md, RESULT.md written; MANIFEST.json regenerated. CPU total < 0.02 CPU-h. DONE (attempt 2).
