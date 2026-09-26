# STATE g7-methods-lit
Start: 2026-09-26 18:39:50 CEST; wall-clock 240 min -> deadline 22:39:50; stop new work 21:39:50.
CPU cap 0.2 CPU-h. CPU used: ~0.001 CPU-h (pdftotext only; no heavy runs).
## Done (as of ~19:10)
- Read GLOBALPROGRAMM, PLAN 0a, G1 report, S7 front result, local Kleddamag v1.1.0 METHOD/README.
- (a) circle packing: Markot-Csendes 2005 (n=28-30, 53/50/21 h), Markot 2021 JOGO (n=31-33; 26/61/13 CPU-h; 6x8 tiling; 4.24e12/2.25e12/1.09e12 tile combos; 40-100x faster; n=34,35 'similar effort'); Szabo survey (active areas, Grow/Join, proof history n<=20 Peikert 1992, n<=27 Nurmela-Ostergard 1999). Montanher et al 2019: unit squares in circle, only n=3 solved rigorously.
- (b) squares: Stromquist 2003 (nonavoidance lemmas, s(10), s(11)>=3.789), Bentz 2010 (s(13), s(46)), Nagamochi 2005 (s(k^2-1)=s(k^2-2)=k), Kearney-Shiu 2002 (duality, s(6)=s(7)=3), Friedman DS7 (unavoidable sets). No proof of a generic algebraic optimum; only 2+1/sqrt2 and 3+1/sqrt2.
- (c) jlevy: no commits after 2026-09-25 08:00Z; rung 0 closed (T-035/T-036), rung 1 priced (exp-234: no box closes at cap), PR #235: 'per-node bound must be a counting bound'; Kleddamag n=11: s(11) > 31/8 (gap 0.00208).
- (d) partial: Flyspeck numbers (23,000 ineqs, 5000 proc-h; 43,078 LPs 15 h; 2771 tame graphs), Cohn-de Laat-Leijenhorst 2024 exact SDP, de Laat-Vallentin 2015 hierarchy, Oliveira-Spomer-Vallentin 2026, Musin-Tarasov N=14, empty hexagon Lean 2024, Szeider 2026 LRAT streaming.
- (e) Kleddamag limits from local METHOD.md; no new release after v1.1.0; Guzhou no commits after 25.09 16:50Z.
- PDFs + text in lit/
## Next
- (d) more: SDP for packing in bounded containers, interval tools, Lean status; then write table + recommendations; MANIFEST; RESULT.md
## Update ~19:25
- Added: Markot 2021 n=32 step table (2nd fetch; totals consistent), Hales-Kusner pentagons (MITM, 60 h), Musin-Tarasov N=14 numbers, Flyspeck numbers, VIPR/Lean items, recent s17 claim timeline.
- numbers_check.py: 27 PASS, 5/5 negative controls, exit 0 (log numbers_check.log). My own mental unit sum was wrong (84.96M); checker caught it -> 85,462,259.
- sources.json (39 sources) written.
- CPU used so far: ~0.001 CPU-h.
## Next
- write RESULT.md (table + recs), MANIFEST.json, final STATE, StructuredOutput
## Final (~19:35)
- RESULT.md written (table a1-e2, R1-R6, 15 labelled claims); MANIFEST.json (SHA-256 of RESULT.md, sources.json, numbers_check.py/.log, lit/*).
- Verified PR #235 quotes verbatim ("so the per-node bound must be a counting bound"; "...until about twenty pairs are fixed").
- CPU used total: ~0.001 CPU-h (pdftotext + numbers_check 0.2 s). No heavy runs.
- Unfinished: see RESULT.md open_issues (paywalled full texts; n=31/33 step tables; R2 unmeasured).
