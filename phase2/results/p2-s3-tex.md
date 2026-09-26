# Result: p2-s3-tex

## label
p2-s3-tex

## dir
/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s3-tex

## gate_report
manuscript: pages=40, pdf=yes (tectonic exit 0), constants checked=486 hand-written numeric tokens + 10/10 verbatim generated blocks (85 E1 pose values) (mismatches=0 manuscript-vs-source; 9 source-vs-source disagreements D1-D9 reported, one a wrong number in a2_radius_Bp.tex), open doc issues=7 (O1-O7); hash check: 187 cited files, 185 match, 0 mismatch, 0 missing, 2 in no MANIFEST

## milestones
- {"name": "Manuscript local_e1_v2.tex", "reached": true, "detail": "English, one self-contained file (all generated parts inlined), title 'Local optimality and isolation of Bidwell's packing of 17 unit squares'. It contains every item the task lists: E1 data verbatim from SOLUTION_20260922_2045.tex (K, P_t, W, coordinates, P_L), isolating intervals with denominators 2^139, 2^140, 2^138, e1_exact.json SHA-256 c83fd451..., a pose table and figure; chart B'; STRUT, SHELF (midpoint form), SAT r=17/1000 and SLOT; zero cones in K^47; kappa and c; the one- and two-sided bootstrap theorems with the 10 certificates; Theorems A and B with the assembled proof; all repairs; independence caveats; Appendix A (data availability) and Appendix B (repairs, concordance, discrepancies, open points)."}
- {"name": "PDF via tectonic", "reached": true, "detail": "build/local_e1_v2.pdf (copy local_e1_v2.pdf), 40 pages, exit 0. No undefined or multiply defined labels. One 3 pt overfull box remains in the verbatim coordinate display."}
- {"name": "CONSTANTS_CHECK.md", "reached": true, "detail": "All 486 numeric tokens of the hand-written text matched the sources: 425 by automatic first hit, 34 with the source line chosen by hand because the first hit had another meaning, 11 derived/prefix/rounding annotated, 16 theorem reference numbers. Search negative controls pass. The 10 generated blocks are byte-identical after regeneration. The 85 E1 pose values differ from the source table by at most 3.8e-7 (rounding). 9 source disagreements listed."}
- {"name": "Hash check", "reached": true, "detail": "tools/hashcheck.py re-hashed 187 cited files (414 MB, including all bootstrap and SLOT certificates): 185 match their MANIFEST or reported hashes, 0 mismatch, 0 missing. Two files are in no MANIFEST (LOCAL_E1_ASSEMBLED.md, a4-lemmas/MANIFEST.json); their hashes are now recorded. Tamper control rejected, exit 0. No replay was re-run."}
- {"name": "Data-availability appendix", "reached": true, "detail": "Maps every result to its certificate files, checkers and exit codes (human-proof results included), plus a generated table of all 187 files with SHA-256 and re-hash status."}

## claims
- {"claim": "Theorem A (LOCAL-E1, fixed side). Let P be a packing in [0,U]^2 with delta(P) <= 1/100, and let (g,pi) be a pair attaining delta(P). Then gP lies in the E1 family (its core is exactly E1). No packing in [0,L]^2 with L < U has delta <= 1/100, whether D4 acts on [0,L]^2 or on [0,U]^2.", "status": "BEWIESEN", "evidence": "BEWIESEN modulo VERIFIZIERT-EXAKT computations. Proof in Section 13: Prop. 13.1 (reduction) plus Thm 12.8 row 1. Same content as LOCAL_E1_ASSEMBLED.md steps 1-7. Numerical inputs: Lemma 9.1, Thm 10.1, Thm 11.2 and Thm 12.8, each VERIFIZIERT-EXAKT by the producers and by A3. Human lemmas read by A5.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s3-tex/local_e1_v2.tex"]}
- {"claim": "Theorem B (side growth). L-U > 0.006741 delta for 0 < delta <= 1/125, and L-U > 0.006 delta for 0 < delta <= 1/100. Robust variants with Hessian bounds x1.01: 0.0055 delta up to 1/125 and 0.003 delta up to 1/100.", "status": "BEWIESEN", "evidence": "BEWIESEN modulo VERIFIZIERT-EXAKT computations. Uses the two-sided certificates (rows 9, 10), SLOT for L <= U+1e-4, and is trivial for L > U+1e-4. As assembled by A3/A5.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s3-tex/local_e1_v2.tex"]}
- {"claim": "The literal form L-U >= (c/2) delta holds. Also the chart-level c/2 bound up to 1/100.", "status": "VERMUTUNG", "evidence": "The certified constant 0.006741 is 1.726e-8 below c/2 = 0.0067410172609. FLOAT growth ratios are >= 0.0135. A3's chart-level check at 1/100 is single-code and near-critical.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s3-tex/local_e1_v2.tex"]}
- {"claim": "Every phase-1 file cited in the manuscript still has the SHA-256 recorded in the phase-1 MANIFESTs or result files: 185 of 187 match, 0 mismatch; the other 2 are recorded now.", "status": "VERIFIZIERT-EXAKT", "evidence": "hashcheck.py compares SHA-256 on disk with hashes written by the other agents' own MANIFEST code. A flipped-bit copy is rejected. Exit 0.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s3-tex/hashcheck.json", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s3-tex/tools/hashcheck.py"]}
- {"claim": "Every hand-written numeric constant (486 tokens) occurs in the phase-1 sources or is derived by exact arithmetic (for example 2^139/2^140/2^138, and c/2-0.006741). The 10 generated blocks are byte-identical to what regeneration from the sources produces.", "status": "VERIFIZIERT-EXAKT", "evidence": "constants_check.py plus manual annotation of 11 derived tokens and 34 re-pointed source lines. Negative controls: tampered constants are not found, true ones are.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s3-tex/CONSTANTS_CHECK.md", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s3-tex/constants_auto.json"]}
- {"claim": "a2_radius_Bp.tex:444 states '0.006741 = c/2 - 2.6e-9'.", "status": "WIDERLEGT", "evidence": "c/2 - 0.006741 = 1.72609e-8 from the LP value c = 0.0134820345218190, or 1.72605e-8 from the certified c >= 0.013482034521. A3 also wrote 1.7e-8. No mathematical consequence.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a2-radius/a2_radius_Bp.tex"]}
- {"claim": "a4b's repaired labelling argument writes N(h, 3rho+1e-4) against a table at radius 1/10. At rho = 1/30 that bound is 0.1001 > 1/10. The precise bound 2rho+max(rho,1e-4) <= 1/10 closes the gap for rho <= 1/30. The lemma is not used downstream.", "status": "BEWIESEN", "evidence": "Lemma 4.3 of the manuscript, from |L-U| <= max(rho,1e-4) and the square-14 wall argument.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s3-tex/local_e1_v2.tex"]}
- {"claim": "The E1 formulas copied verbatim from the source agree with e1_exact.json.", "status": "FLOAT", "evidence": "check_formulas.py evaluates them at t0 with 50 digits: max difference 0 at double precision, chain-identity residual 1e-50, exit 0.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s3-tex/tools/check_formulas.py"]}

## open_issues
- O1: The exact identities u4 = -2/25 and u13 = -13/125, and the family constants u4+ and gamma_{9,13}, are 80-digit FLOAT values only; the rattler pocket is given only by float ranges. Not used in the proofs.
- O2: No second cross-agent checker besides A3 exists for the bootstrap certificates (plan item S3.3). The human lemmas have one second reader (A5).
- O3: The full a2 pipeline and the SLOT replays (about 1 GB) were not re-run end to end; only hashes were re-checked, here and by A5.
- O4: A3 and A5 did not re-derive E1 from the source tex. The a1b checker did recompute it, and my FLOAT formula check agrees.
- O5: In certs_Bprime.json, the member rows for pair (11,16) option 1 are not position-aligned (format caveat).
- O6: The priority statement ('first rigorous ... theorem for n=17') is unchecked (plan item S7).
- O7: The manuscript itself has not been reviewed yet (plan item S3.4).
- Layout: one 3 pt overfull box remains in the verbatim coordinate display.

## cpu_hours_used
```
0.03
```

## summary
Plan item S3.1 is done. /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s3-tex/local_e1_v2.tex is a self-contained English manuscript, 'Local optimality and isolation of Bidwell's packing of 17 unit squares'. It compiles with tectonic to local_e1_v2.pdf (40 pages, exit 0).

It follows LOCAL_E1_ASSEMBLED.md, with A5's repairs included:
- **Theorem A** (fixed side, rho = 1/100) and **Theorem B** (growth 0.006741 delta up to 1/125, 0.006 delta up to 1/100) are labelled BEWIESEN modulo VERIFIZIERT-EXAKT computations. The proof is Proposition 13.1 (reduction to chart B') plus the bootstrap certificates.
- **Labelling lemma**: holds only for rho <= 1/30. The 1/(2 sqrt2) radius is withdrawn, and only the existence of a minimising pair is used.
- **Growth constant**: 0.006741 < c/2. The literal c/2 form is Conjecture 12.9 (VERMUTUNG).
- **Status updates**: old Thm 8.2 is no longer OFFEN; old Lemmas 6.2 and 7.1 are now Theorem 10.1 (VERIFIZIERT-EXAKT).
- **Named certificates**: robust 0.0055/0.003 (x1.01) and near-critical fixed side 1/100 (~10%) and rows 5, 6 (~0.3%).
- **Independence**: Section 14 says who checked what (A3 Node, A5 review) and what was not re-run.

E1's formulas, the chart-B' row tables, the pose table and a TikZ figure are generated by script, verbatim from the sources, so nothing was retyped.

**Checks.**
- **Constants**: all 486 hand-written numeric tokens matched the phase-1 sources (CONSTANTS_CHECK.md: constant, manuscript line, source file:line, match). 11 derived values are annotated, and 34 first hits were re-pointed to the correct source line. The search's negative controls pass. The 10 generated blocks regenerate byte-identically.
- **Hashes**: 187 cited files were re-hashed (414 MB, including all bootstrap and SLOT certificates). 185 match, 0 mismatch; 2 had no MANIFEST entry and are now recorded. The tamper control is rejected.

**Source disagreements** (reported, not silently resolved; Appendix B.3):
- D1: a2's 'c/2 - 2.6e-9' should be 1.726e-8.
- D2: BERICHT calls the growth constant '(c/2)delta'.
- D3: D4 count <= 7 (a4b) vs <= 8 (A3, centre-only). Different quantities, both < 9, so consistent.
- D4: a4b's '3rho+1e-4' bound exceeds the table radius 1/10 at rho = 1/30; the precise bound is 2rho+max(rho,1e-4).
- D5: lemma numbering 2.2/2.3 and 1.1/2.1 differ between the compiled old draft and later citations.
- D6: a2's 'last two rows certall' is really four certificates.
- D7: SAT weakest bound -0.000834 (arb) vs -0.00219 (Taylor).
- D8: STRUT-4 slacks 0.0048/0.0084/0.00823 from three checkers.
- D9: A4's float SLOT numbers are superseded by a4b's certified values.

**Open documentation issues**: O1-O7 (see open_issues).

Everything is reproducible with tools/run_all.sh (all exit codes 0 in logs/exit_codes.txt). MANIFEST.json covers all 44 files plus the external inputs. CPU used is about 0.03 h. There is no ALERT.

## key_numbers
- manuscript pages: 40 (PDF yes)
- Theorem A radius 1/100; Theorem B 0.006741 (<=1/125), 0.006 (<=1/100); robust 0.0055, 0.003 (Hessian x1.01)
- kappa >= 0.002767491; c >= 0.013482034521 (LP 0.0134820345218190); c/2 - 0.006741 = 1.726e-8
- constants: 486/486 matched; generated blocks 10/10 identical; 85 pose values max diff 3.8e-7
- hash check: 187 cited, 185 match, 0 mismatch, 0 missing, 2 not in MANIFEST
- source disagreements: 9 (D1-D9); open doc issues: 7 (O1-O7)
- SHA-256 local_e1_v2.tex 8dc27f8bafa2028cf011f3373ae79b51c668c6dc6c9c5d073ffe91204deb08a1
- SHA-256 local_e1_v2.pdf 7a1657786acb02e45ea482638656f547efcade3f0fe6337ff853f2d9b28aa68e

## next_steps
- S3.4: adversarial review of local_e1_v2.tex, preferably by another model.
- S3.3: a second foreign checker for bootstrap certificates rows 1, 9, 10 and the robust rows 7, 8.
- S3.2: in phase-2 copies, fix a2's D1 typo and the D6 wording, and re-export certs_Bprime.json with aligned member rows.
- Optional: fixed-side multipliers at 1/100 with more than 20% Hessian slack.
- Optional: exact identities of the family constants in K.
- Before publication: priority check (S7) and a decision on the author line.

## corrections_to_prior_work
- a2_radius_Bp.tex:444: 'c/2 - 2.6e-9' should read c/2 - 1.726e-8.
- BERICHT_2026-09-26.md table 1.1: '(das ist (c/2)*delta)' is not accurate. 0.006741 is just below c/2, and the literal c/2 form is VERMUTUNG.
- a4b slot_exact.tex Remark 5: the bound '3rho+1e-4' should be 2rho+max(rho,1e-4), which is <= 1/10 for rho <= 1/30.
- The labelling lemma cited as 'Lemma 2.3' (ASSEMBLED, a4b, A5, task) is Lemma 2.2 in the compiled old draft. A5's 'SAT Lemma 2.1' is Lemma 1.1 there.
- a2_radius_Bp.tex:259: it is four certificates, not 'the last two rows', that keep all sweeps: keep_all_sweeps=true for 0.006/1/125, 0.00337/1/100, 0.0055/1/125 and 0.003/1/100.
- The old draft quotes only the Taylor bound -0.00219 for the weakest SAT line; the arb mean-value certificate gives -0.000834.
