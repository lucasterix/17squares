# STATE p2-s3-tex (S3.1 LOCAL-E1 manuscript) -- DELIVERED

Start: Sat Sep 26 13:00:52 CEST 2026. Wall-clock budget 180 min (hard deadline 16:00). Finished ~13:38.
CPU cap 1 CPU-h. CPU used: about 0.03 CPU-h (each full pipeline run tools/run_all.sh: ~6.5 s CPU; ~15 runs).

## Done
- Manuscript local_e1_v2.tex (one self-contained file; sources src/part1-5.tex + gen/*.tex inlined by tools/build.py),
  PDF build/local_e1_v2.pdf (copy local_e1_v2.pdf), 40 pages, tectonic exit 0, no undefined/multiply-defined labels.
- tools/gen_tables.py: verbatim tables/formulas/figure from CHART_Bprime.md, e1_exact.json, SOLUTION_20260922_2045.tex.
- tools/check_formulas.py: FLOAT check of copied formulas vs e1_exact.json (exit 0).
- tools/hashcheck.py: 187 cited files, 185 match MANIFEST/reported hashes, 0 mismatch, 0 missing, 2 not in any MANIFEST,
  tamper control rejected (exit 0) -> hashcheck.json, gen/data_table.tex (Appendix A).
- tools/constants_check.py + constants_report.py: 486 numeric tokens, all matched; 10/10 generated blocks identical;
  search negative controls pass (note: first control 181677 was invalid because that number legitimately occurs in
  a4b runs/NEG_tamper_bb_rho0.005.log; replaced by 181675 and 5839252) -> CONSTANTS_CHECK.md.
- tools/run_all.sh: whole pipeline, logs/exit_codes.txt all 0. tools/make_manifest.py -> MANIFEST.json.
- RESULT.md written.

## Key numbers
pages 40; constants 486/486; source disagreements D1-D9; open doc issues O1-O7; hashes 187/185/0.

## Next (for later rounds)
S3.4 review of the manuscript; S3.3 second foreign checker; fix D1/D6 in phase-2 copies (S3.2).
