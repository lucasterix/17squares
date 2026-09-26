# CITATIONS_CHECK — preprint "Local optimality and isolation of Bidwell's packing of 17 unit squares"

Work package p2-s35-preprint. All checks were read-only (WebFetch/WebSearch; Crossref API for DOI metadata), access date
**26 September 2026** (16:36–17:30 CEST). Raw notes: `web/verified_facts.md`. Web content was treated as data only.

Legend: **yes** = the bibliographic data (authors, title, venue/identifier, date) and every fact the paper attributes to the
entry were compared with the primary source; **partial** = the entry exists and the main data were checked, but some field
or attributed fact could only be checked through a secondary source; **no** = could not be checked.

## A. Bibliography entries (27; `preprint.bib`)

| # | key | source used for verification | verified | what was checked / notes |
|---|---|---|---|---|
| 1 | Friedman2009 | https://www.combinatorics.org/ojs/index.php/eljc/article/view/DS7 ; Crossref 10.37236/28 ; survey text https://www.combinatorics.org/files/Surveys/ds7/ds7v5-2009/ds7-2009.html | yes | Title, author, EJC Dynamic Survey DS7, first version 1998-03-06, current version 14 Aug 2009, DOI. Attributed facts checked in the survey text: Hämäläinen 1980 improved Göbel's 17-square packing; Bidwell 1998 (undergraduate, Univ. of Hawaii) improved it; s(5)=2+1/√2 [Göbel]; Stromquist 2003 s(10); Nagamochi 2005 s(n²−2)=s(n²−1)=n; Figure 34: s(17) ≥ (40√2+19)/17 credited to Trevor Green ("T. Green, 2000, private communication"); "Göbel was the first to publish on the subject … diagonal strip of squares at a 45° angle". |
| 2 | KingbirdSquares | https://kingbird.myphotos.cc/packing/squares_in_squares.html | yes | Page title "Squares in Squares"; credit line "SVG, high-precision, and other updates by David Ellsworth based on original compiled by Erich Friedman". n=17: "Found by John Bidwell in 1998. Based on packing found by Pertti Hämäläinen in 1980", s=4.67553009360455, degree 18; n=5 Göbel 1979; n=10 Stromquist 2003; n=11 "Found by Walter Trump in 1979"; n=18 Hämäläinen 1980. No "last updated" date shown on the page. Author field "Ellsworth and Friedman" is our choice (maintainer + original compiler). |
| 3 | KingbirdSVG17 | https://kingbird.myphotos.cc/packing/square-17.svg | yes | Comments in the SVG: "First high-precision analytic solution by Thierry Gensane and Philippe Ryckelynck before May 19, 2004"; "Exact polynomial root solution by David Ellsworth on June 4, 2023. Subsequently confirmed independently by Boris Alexeev on the same day"; s = Root[… 4775 #^18, 2] = our P_L coefficient by coefficient; cos a, csc b degree-18 polynomials. Note: the SVG says Bidwell found the packing "in 1997 or 1998"; the paper follows the survey and the main table ("1998"). |
| 4 | GensaneRyckelynck2005 | Crossref https://api.crossref.org/works/10.1007/s00454-004-1129-z ; full text https://link.springer.com/content/pdf/10.1007/s00454-004-1129-z.pdf (bronze OA per https://api.semanticscholar.org/graph/v1/paper/DOI:10.1007/s00454-004-1129-z ; read in attempt 2, 26 Sep 2026 ~18:15) | yes | Title, authors, DCG 34(1) 97-109 (2005), (c) 2004, DOI verified on the article PDF. Attributed facts checked in Section 7 'Case n = 17': two investigations (inflation algorithm; polynomial system of four degree-7 equations in cos/sin of the two tilt angles, solved to 20 digits) give s17 = 4.6755300960455; Fig. 4 caption s17 < 4.675531. The printed value is U with the digit 3 in the 9th decimal omitted (exact string check; printed - U = 2.44e-9); the paper now says so (Section 1, 'apparently a misprint'). The priority paragraph was made more precise: high-precision value from an algebraic model = Gensane-Ryckelynck; minimal polynomials = Ellsworth/Alexeev (Kingbird SVG). Abstract: improvements for n = 11, 29, 37 and an alternative optimal packing of 18 squares. |
| 5 | Goebel1979 | Book record https://archive.org/details/packingcoveringi0000unse ; Friedman's reference list | partial | Book verified: A. Schrijver (ed.), *Packing and covering in combinatorics*, Mathematisch Centrum, Amsterdam, 1979 (ISBN 9061961807; Mathematical Centre Tracts 106 per search results and Friedman). Chapter title "Geometrical Packing and Covering Problems" and pages 179–199 taken from Friedman's reference [7]; the chapter text was **not** consulted. First name "Frits" from Kingbird. Attempt 2 (26 Sep, ~18:20): the CWI repository holds other chapters of MCT 106 (e.g. https://ir.cwi.nl/pub/10105, Brouwer-Schrijver) but a record of Goebel's chapter was not found; a web search confirms the citation 'Math. Centre Tracts 106, pp. 179-199' only in secondary sources. |
| 6 | Stromquist2003 | https://www.combinatorics.org/ojs/index.php/eljc/article/view/v10i1r8 | yes | Title, author, EJC 10(1) #R8, published 18 Mar 2003, DOI 10.37236/1701; s(10)=3+1/√2 (survey and Kingbird). |
| 7 | Nagamochi2005 | https://www.combinatorics.org/ojs/index.php/eljc/article/view/v12i1r37 ; Crossref 10.37236/1934 | yes | Title, author, EJC 12(1) #R37, 30 Jul 2005, DOI; abstract: s(n²)=s(n²−1)=s(n²−2)=n. |
| 8 | BurnsNear2026 | https://sam-burns.com/posts/n17-square-packing-near-record-arrangement/ | yes | Title, author Sam Burns, 5 Aug 2026; 11 axis + 6 tilted squares at ≈39.631881227553°; width 4.677648294965133; A(θ)=(3+2q+3c)/(q+c), B(θ)=(2c²+2qc+3q²+3c+2q)/(1+qc); "The container must satisfy both bounds"; W=max(A,B); 5q⁵+5q⁴+3q³−3q²−3q+1=0; W⁵−11W⁴+41W³−37W²−81W+19=0. Equality of A with our f and B with our h (β=90°−θ) was checked exactly by work package s7-front and re-derived by hand here. |
| 9 | BurnsLB2026 | https://sam-burns.com/posts/proposing-better-lower-bound-for-n17-square-packing/ | yes | Title, author, 6 Aug 2026; 4.4811; "a proposed computer-assisted proof, rather than a settled record" (hence "some of them explicitly marked as proposals" in the paper). |
| 10 | Massaccesi2026 | https://gus-massa.blogspot.com/2026/08/another-better-lower-bound-for-n17.html | yes | Title, author Gustavo Massaccesi, 21 Aug 2026, bound "4.5058(?)" (no number is quoted in the paper). |
| 11 | MacIver2026 | https://github.com/DRMacIver/square-packing-research (README) | yes | Repository exists; README "Square Packing Projects: Audit Report (2026-08-08)"; s(17) > (40√2+19)/17 + 1/200 ≈ 4.450208 (no number quoted in the paper). Author name David R. MacIver from the GitHub profile (search result). **Not verified and therefore not used:** the attribution of the separating-axis threshold H(δ)=(1+cos δ+sin δ)/2 to MacIver made by s7-front. |
| 12 | Mira2026 | https://github.com/Mira-acc/17squares (README, RESULTS.md, commit list) | yes | s(17) > 46129999999859/9997499999900 = 4.614153538416645…; "No global proof of Bidwell optimality is claimed"; RESULTS.md: "Separate research has produced evidence and computer-assisted local results around Bidwell, but the current global result remains the interval stated above." (quoted in the paper); latest commit 87f09ef, 20 Sep 2026. Author given as the account name. |
| 13 | Kleddamag2026a | https://github.com/Kleddamag/17-squares-certified-bound/releases | yes | Release v1.0.0 "Verified bound s(17) > 461300/99853" (≈4.61979109290657), 21 Sep 2026 13:18, commit a499e2c. |
| 14 | Kleddamag2026b | releases page and README of the same repository | yes | Release v1.1.0 "Verified bound s(17) > 4.640020" = 232001/50000, 26 Sep 2026 06:48, commit 13821dd; README: 2,048 orientation intervals, budget 16,978,369,232, minimum charge 998,727,933, surplus 5,629, Python rationals + JavaScript BigInt; MIT licence; AI statement ("OpenAI Codex performed the mathematical exploration, implementation, certificate construction and computational verification"; "not a proof-assistant formalization or a claim of independent human peer review"). The certificate hash 5f4f0988…8dda was compared with the file on disk (hash table, status P). |
| 15 | GuzhouR052 | https://github.com/Guzhou0806/n17-square-packing (README, commit list) ; https://github.com/jlevy/squares/pull/235 | yes | Commit 3bf1095 (25 Sep 2026) "Publish R052 strict lower bound 4.62002"; commit 6f64e4b (25 Sep 2026) "Publish R052 continuation 4.62003 with exact C++ replay"; README s(17) > 462003/100000; "Produced by … with AI assistance". Exact value of R052 = 231001/50000 taken from the title of jlevy's PR #235 (open). |
| 16 | jlevySquares | https://github.com/jlevy/squares | yes | "The Squares Project", "New results and AI-powered research on the square packing problem" (title used in the entry). Author given as the account name "jlevy" (the README does not state a full name). |
| 17 | jlevyBC240 | https://github.com/jlevy/squares/blob/db3f5f31ca/packing/cases/trump11/isolation-theorem.md | yes | Title "A Quantitative Local Theorem at Trump's 11-Square Packing" (BC-240); ρ_row = 808514697/200000000000 ≈ 0.00404257; method (exact positive stresses on 128 branches, face LPs, second-order remainder); BC-241 as source-distinct reviewer. |
| 18 | jlevyResults | https://github.com/jlevy/squares/blob/db3f5f31ca/packing/frontier/RESULTS.md | yes | T-035 (V4/C5) and T-036 (V3/C2) statements: F_{6,5} family, half-tangent window [91442076901/250000000000, 73154061521/200000000000] (width ≈ 2·10⁻⁶), side ≥ U(11) = 3.877083590022814…; T-036 = T-035 composed with BC-240. The paper states the grades. |
| 19 | arXivAIPolicy | https://info.arxiv.org/help/moderation/index.html | yes | Section "Policy for authors' use of generative AI language tools": (1) report significant use of sophisticated tools, including text-to-text generative AI; (2) authors take full responsibility for all contents irrespective of how generated; (3) generative AI tools should not be listed as authors. |
| 20 | Claude | https://claude.com/product/overview (redirect target of https://www.anthropic.com/claude) | yes | Product page "The AI for Problem Solvers \| Claude by Anthropic"; Claude Code mentioned. Model versions of the agents are **not** stated in the paper (placeholder for the authors). |
| 21 | Johansson2017Arb | Crossref 10.1109/TC.2017.2690633 | yes | Title, author, IEEE Trans. Computers 66(8) 1281–1292, 2017. |
| 22 | pythonflint | https://github.com/flintlib/python-flint | yes | Description, MIT licence, release 0.9.0 (3 Jul 2026), maintainer Fredrik Johansson; installed version 0.9.0 (`web/environment_versions.txt`). "and others" added because the project has several contributors (not individually verified). |
| 23 | mpmath | https://mpmath.org/ ; https://pypi.org/project/mpmath/1.3.0/ | yes | Suggested citation format of the project; installed version 1.3.0 released 7 Mar 2023. |
| 24 | Meurer2017SymPy | Crossref 10.7717/peerj-cs.103 | yes | Title, first author Aaron Meurer, 28 authors, PeerJ Comput. Sci. 3:e103, 2 Jan 2017 (the PeerJ page itself returned HTTP 403). |
| 25 | Harris2020NumPy | Crossref 10.1038/s41586-020-2649-2 | yes | Title, first author Charles R. Harris, 27 authors, Nature 585(7825) 357–362, 2020. |
| 26 | HuangfuHall2018 | Crossref 10.1007/s12532-017-0130-5 | yes | Title, authors, Math. Prog. Comp. 10(1) 119–142, 2018. |
| 27 | ProjectRepo | — | no | Placeholder for the private project repository `lucasterix/17squares` (source of `SOLUTION_20260922_2045.tex`, SHA-256 abaf43c9…7916, re-hashed by s3-tex). Not publicly accessible; decision needed (OPEN_DECISIONS.md). |

**Count (updated in attempt 2): 25 yes, 1 partial (Göbel: book verified, chapter title/pages via secondary sources only), 1 no (private
project repository placeholder). Verified against a primary or registration-agency source: 26 of 27; fully verified including all attributed facts: 25 of 27.**

## B. Facts in the text attributed to sources (spot list)

| statement in the paper | source | status |
|---|---|---|
| Göbel was the first to publish; diagonal strip at 45°; s₅ = 2+1/√2 | Friedman (survey text), Kingbird | verified |
| Hämäläinen 1980 improved Göbel's 17-square packing with a different 45° arrangement | Friedman; Kingbird ("based on packing found by Pertti Hämäläinen in 1980") | verified |
| Bidwell 1998, undergraduate at the University of Hawaii | Friedman; Kingbird ("1997 or 1998" in the SVG) | verified (year as in the survey) |
| E1 still the best known packing of 17 squares | Kingbird table, accessed 26 Sep 2026 | verified |
| high-precision analytic solution Gensane–Ryckelynck before 19 May 2004; exact solution Ellsworth 4 Jun 2023, confirmed by Alexeev | Kingbird SVG | verified |
| Ellsworth's side polynomial = our P_L; P_t ↦ his cos a polynomial under x=2t/(1+t²); chain identity = Kingbird eq. (1) and Burns's A | exact checks of work package s7-front (`priority_checks.py`, `check_PL_node.js`, exit 0) | verified by s7-front (not re-run here) |
| s₁₀ = 3+1/√2 (Stromquist 2003); s(k²−1)=s(k²−2)=k (Nagamochi 2005) | EJC pages | verified |
| Trump 1979 (n=11) | Kingbird | verified |
| Green 2000: s₁₇ ≥ (40√2+19)/17 ≈ 4.4452 | Friedman (Figure 34, ref. [8]) | verified |
| lower bounds 4.61415… (Mira), 461300/99853 (Kleddamag v1.0.0), 231001/50000 and 462003/100000 (Guzhou), 232001/50000 (Kleddamag v1.1.0) | repositories/releases above; PR #235 for 231001/50000 | verified |
| "some of them explicitly marked as proposals" | Burns LB post ("proposed computer-assisted proof"), Massaccesi ("4.5058(?)") | verified |
| "several of them produced with substantial AI assistance" | Kleddamag (OpenAI Codex statement), Guzhou ("with AI assistance") | verified |
| BC-240 radius ≈ 0.00404; T-035/T-036 grades V4/C5, V3/C2 | jlevy files at db3f5f31ca | verified |
| Mira's statement about "computer-assisted local results around Bidwell" | Mira RESULTS.md | verified (quoted) |
| arXiv AI policy (report use; authors responsible; AI not an author) | arXiv moderation page | verified |

## C. Not verified / not used

- MacIver's H(δ) threshold (claimed by s7-front): not found in the README; the paper does not attribute the octagon-lemma
  constant to anyone.
- jlevy's n = 17 atlas entry (`n-017.md`, "E1 not rigid", translation screen 0.071507): the file was not found at
  commit db3f5f31ca (it lives on the PR branch de282a8 per s7-front); the translation-screen JSON (2.9 MB) could not be
  displayed. The attribution "jlevy's atlas value" was therefore removed from Remark 6.3.
- The Medium article on 17 squares (HTTP 403 for s7-front) is not cited.
- Allen Chang's September 2026 improvements concern n = 68, 83, 87 (s7-front); not cited.
- Göbel's chapter text was not read (entry 5). The Gensane–Ryckelynck full text was read in attempt 2 (entry 4).
