# Result: p2-s3-tex (plan item S3.1, LOCAL-E1 manuscript)

## label
p2-s3-tex

## dir
/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s3-tex

## gate_report
manuscript: pages=40, pdf=yes (tectonic exit 0; build/local_e1_v2.pdf, copy local_e1_v2.pdf), constants checked=486 hand-written numeric tokens + 10/10 verbatim generated blocks (incl. 85 E1 pose values) (mismatches=0 manuscript-vs-source; 9 source-vs-source disagreements D1-D9 reported, 1 of them a wrong number in a2_radius_Bp.tex), open doc issues=7 (O1-O7); hash check 187 cited files, 185 match MANIFEST/reported hashes, 0 mismatches, 0 missing, 2 recorded in no MANIFEST.

## milestones
- **Manuscript written (reached).** /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s3-tex/local_e1_v2.tex, English, one self-contained file (all generated tables inlined), title "Local optimality and isolation of Bidwell's packing of 17 unit squares". Contents: status labels and status overview; introduction with Theorems A (fixed side, rho=1/100) and B (growth 0.006741 delta up to 1/125, 0.006 delta up to 1/100); conventions, SAT (vertex and support form), pose-box enclosures; exact E1 data (K, P_t, W, L/c/s, coordinates, x7, y7, P_L copied verbatim from SOLUTION_20260922_2045.tex; isolating intervals of t0 and U with denominators 2^139/2^140/2^138; e1_exact.json SHA-256 c83fd451...; pose table; TikZ figure copied verbatim; contact inventory); chart distance, D4 tables and the repaired labelling lemma (rho <= 1/30, not used); equality family (a)-(c) proved, (d) FLOAT; chart B' (35 common rows and 6 multi-line pairs as tables generated from CHART_Bprime.md, 47 rows, 128/32/128 branches, validity table); STRUT, SHELF (midpoint), vertex-shelf refutation; SAT-branch validity r=17/1000; SLOT theorem (a4b, three checkers, enclosure and count tables, negative controls); Stiemke lemma, zero cones (exact stresses in K^47), moduli kappa, c, necessity; Hessian bounds, remainder, face LP, one- and two-sided bootstrap theorems and the 10 certificates (near-critical rows 1 (10%), 5, 6 (0.3%) and robust rows 7, 8 (x1.01) named); assembled proof (Prop. 13.1 reduction, Theorems A and B, robust variants); independence and caveats; Appendix A data availability; Appendix B repairs, concordance, source discrepancies, open points.
- **PDF (reached).** tectonic exit 0, 40 pages, no undefined or multiply defined labels; one 3 pt overfull box in the verbatim coordinate display.
- **Constant cross-check (reached).** CONSTANTS_CHECK.md: 486 tokens, all matched (425 automatic first hit, 34 with the source line chosen manually because the first hit had another meaning, 11 derived/prefix/rounding/spelling annotated, 16 theorem reference numbers); search negative controls (tampered constants not found, true ones found) all as expected; 10 generated blocks byte-identical after regeneration; E1 pose table vs source table 85 values, max diff 3.8e-7 (rounding).
- **Hash check (reached).** tools/hashcheck.py re-hashed 187 cited files (414 MB, including all bootstrap and SLOT certificates): 185 match, 0 mismatch, 0 missing, 2 not in any MANIFEST (LOCAL_E1_ASSEMBLED.md 2bf438c7..., a4-lemmas/MANIFEST.json a22e1429...), tampered-copy control rejected, exit 0. No replay re-run (1 GB SLOT extraction not regenerated).
- **Data-availability appendix (reached).** Result -> certificate files -> checkers -> exit codes table, plus a generated table of all 187 files with MANIFEST SHA-256 and re-hash status.

## claims
- [BEWIESEN, modulo VERIFIZIERT-EXAKT computations] Theorem A (LOCAL-E1, fixed side): a packing of 17 unit squares in [0,U]^2 with delta(P) <= 1/100 has, for a minimising (g,pi), gP in the E1 family (core exactly E1); no packing in [0,L]^2 with L<U has delta <= 1/100 (both conventions of the D4 action). Evidence: assembled proof Sec. 13 of local_e1_v2.tex (Prop. 13.1 + Thm 12.8 row 1), identical in content to LOCAL_E1_ASSEMBLED.md steps 1-7; inputs Lemma 9.1, Thm 10.1, Thm 11.2, Thm 12.8 are VERIFIZIERT-EXAKT (a1b/a2/a4/a4b + A3), human lemmas read by A5.
- [BEWIESEN, modulo VERIFIZIERT-EXAKT computations] Theorem B: L-U > 0.006741 delta for 0<delta<=1/125 and L-U > 0.006 delta for 0<delta<=1/100 (two-sided certificates rows 9, 10; trivial for L > U+1e-4). Robust variants 0.0055 (1/125) and 0.003 (1/100) with Hessian bounds x1.01.
- [VERMUTUNG] L-U >= (c/2) delta literally (c/2 = 0.0067410172609...; certified constant 0.006741 is 1.726e-8 below); also the chart-level c/2 up to 1/100 (A3, single code, near-critical).
- [VERIFIZIERT-EXAKT] All 187 phase-1 files cited in the manuscript have on disk the SHA-256 recorded in the phase-1 MANIFESTs / result files (185) or are recorded now (2); 0 mismatches; tamper control rejected (hashcheck.json, exit 0).
- [VERIFIZIERT-EXAKT] Every hand-written numeric constant of the manuscript (486 tokens) occurs in the phase-1 sources or is derived there by exact arithmetic (2^139, 2^140, 2^138 denominators; c/2-0.006741 = 1.726e-8); the 10 generated blocks are byte-identical to what the generator produces from the sources (constants_auto.json, CONSTANTS_CHECK.md; negative controls pass).
- [WIDERLEGT] a2_radius_Bp.tex:444 "0.006741 = c/2 - 2.6e-9": the difference is 1.726e-8 (c/2 = 0.0067410172609 from the LP value 0.0134820345218190; 1.72605e-8 with the certified lower bound 0.013482034521). No mathematical consequence.
- [BEWIESEN] a4b's repaired labelling bound written "N(h, 3rho+1e-4)" with the table at radius 1/10 is literally 0.1001 > 1/10 at rho = 1/30; the precise bound 2rho+max(rho,1e-4) <= 1/10 for rho <= 1/30 (Lemma 4.3 of the manuscript) closes it; nothing downstream uses the lemma.
- [FLOAT] The source formulas copied verbatim into Sec. 3 evaluate at t0 (50 digits) to the floats of e1_exact.json (difference 0 at double precision; chain identity residual 1e-50).

## open_issues
- O1: exact identities u4=-2/25, u13=-13/125 and family constants u4+, gamma_{9,13} only 80-digit (FLOAT); rattler pocket only float ranges (not used).
- O2: no second cross-agent checker (other than A3) for the bootstrap certificates (plan S3.3); human lemmas have one second reader (A5).
- O3: full a2 pipeline and SLOT replays not re-run end to end after the last changes (only hashes re-checked, here and by A5).
- O4: E1 not re-derived from the source tex by A3/A5 (a1b checker recomputed the squares; my FLOAT formula check agrees).
- O5: certs_Bprime.json member rows for pair (11,16) option 1 not position-aligned (format caveat).
- O6: priority statement ("first rigorous local optimality and isolation theorem for n=17") unchecked (S7).
- O7: the manuscript itself has not been reviewed (S3.4).
- Minor layout: one 3 pt overfull box in the verbatim coordinate display.

## cpu_hours_used
about 0.03 CPU-h (15 pipeline runs of about 6.5 s CPU each, hashing 414 MB in about 0.4 s, reading).

## key_numbers
- manuscript: 40 pages; local_e1_v2.tex sha256 recorded in MANIFEST.json
- Theorem A radius 1/100; Theorem B constants 0.006741 (<=1/125), 0.006 (<=1/100); robust 0.0055, 0.003 (x1.01)
- kappa >= 0.002767491, c >= 0.013482034521 (LP 0.0134820345218190), c/2 - 0.006741 = 1.726e-8
- constants: 486/486 matched; generated blocks 10/10 identical; 85 pose values max diff 3.8e-7
- hashes: 187 cited, 185 match, 0 mismatch, 2 not in MANIFEST
- source disagreements D1-D9; open doc issues O1-O7

## next_steps
- S3.4: adversarial review of local_e1_v2.tex (preferably another model), checking the proofs of Sec. 2, 4, 5, 7, 8, 12, 13 against the sources.
- S3.3: second foreign checker for the bootstrap certificates (rows 1, 9, 10 and robust 7, 8).
- S3.2 (phase-2 copies): fix the a2 tex typo D1 and the "last two rows" wording D6; re-export certs_Bprime.json with aligned member rows (O5).
- Optional: new fixed-side multipliers at 1/100 with > 20% Hessian slack; exact identities of the family constants in K.
- Before publication: S7 priority check; decide the author line.

## corrections_to_prior_work
- a2_radius_Bp.tex:444: "c/2 - 2.6e-9" should be c/2 - 1.726e-8.
- BERICHT_2026-09-26.md table 1.1: "(das ist (c/2)*delta)" -> 0.006741 is just below c/2; the literal c/2 form is VERMUTUNG.
- a4b slot_exact.tex Remark 5 / results: bound "3rho+1e-4" -> 2rho+max(rho,1e-4) (<= 1/10 for rho <= 1/30).
- Lemma numbering: the labelling lemma cited as "Lemma 2.3" (ASSEMBLED, a4b, A5, task) is Lemma 2.2 of the compiled old draft; A5's "SAT Lemma 2.1" is Lemma 1.1.
- a2_radius_Bp.tex:259 "the last two rows keep ... (certall)": four certificates have keep_all_sweeps=true (0.006/1/125, 0.00337/1/100, 0.0055/1/125, 0.003/1/100).
- Old draft quotes only the Taylor bound -0.00219 for the weakest SAT line; the arb mean-value certificate gives -0.000834 (both valid).

## summary
See the structured answer; files: local_e1_v2.tex, local_e1_v2.pdf, CONSTANTS_CHECK.md, hashcheck.json, constants_auto.json, tools/, src/, gen/, logs/, MANIFEST.json, STATE.md in /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s3-tex.
