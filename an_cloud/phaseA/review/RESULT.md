# RESULT — rv-frame (adversarial review of the frame programme's framework and certificate semantics)

label: rv-frame
dir: /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/R/rv-frame
cpu_hours_used: 0.45

## gate_report
rv-frame: verdict per component (scaling, lemma A, lemma B, patterns, semantics, monotonicity, tbnb, lemma C, fast geometry, MT23/TT14) = accept, accept, accept, accept, accept, accept, ACCEPT-WITH-REPAIRS (S1 stale leaf-cert binding, S2 Σn=17 unasserted for theorem leaves), accept, accept (doc repair §6), accept; findings fatal/serious/minor/doc = 0/2/6/5; spot checks re-run = 5 (iv_fa4 tied aggregate with Kleddamag's original geometry PASS surplus 168873651; u12_none_2244 untied pattern PASS surplus 1861340923 + 9-class pool + own JS replays, all identical to cloud; tbnb_f10_c4 leaf r.0.6…1.2.1.1 built from a frozen snapshot, content == node, PASS surplus 37080140 fast = original = JS; MT23 PASS surplus 19171534; TT14 PASS surplus 5793800) + own exact pose spot-checker 8160 inequalities 0 violations + fast-vs-original 83 random cases 0 mismatches + third-implementation pattern counts; NCs = 7/7 behave as expected (tampered weight ×2, stale budget, missing interval, core=parent → rejected; enlarged box → FAIL −874206168; consistent halving → PASS at half surplus).

## milestones
- Analytical review of §0–8, Lemmas A/B/C, corner-zone lemma, tbnb splits/leaves/certifier, Addenda 3–7, theorem leaves, fast geometry, MT23/TT14 — reached.
- Independent re-derivations: pattern counts (3rd implementation), root-case lists (40 families), zone-lemma inequalities, coverage re-run — reached.
- Exact re-verification of 3 certificates + MT23/TT14 (separate invocation, exit codes) — reached.
- Independent exact spot-checker + negative controls + fast/original comparison — reached.
- REVIEW.md with findings and per-component verdicts — reached.

## claims (label → evidence)
1. Scaling §0 is sound incl. boundary conventions — BEWIESEN (REVIEW §1).
2. Lemma A (≤ 4 near a wall for D ≤ 1.1213, L < 5) — BEWIESEN (chord formulas rederived; chord disjointness incl. shared-edge case; constants rounded safely) (REVIEW §2).
3. Lemma B and "no square near opposite walls" — BEWIESEN (§3).
4. D4 counts 1,2,7,15,32,51,76,92,103,92,76,51,32,15,7,2,1; 57 patterns with f ≥ 12; E1 unique f=11/4-corner pattern with sides {1,2,2,2}; 50 non-E1 f=11 — VERIFIZIERT-EXAKT (rv_patterns.py, 655 orbits, orbit-size sum 4354).
5. Certificate semantics (budget over disjoint cores, tied/untied, rotated-rectangle polygon with closed box and contact, mirror for θ<0, exclusion statement, d = D boundary, D4 coverage) — BEWIESEN (§5); spot checks VERIFIZIERT-EXAKT.
6. Monotonicity rules in verify_coverage — BEWIESEN (§6); all 8 tied profiles sum to 17 (checked).
7. Tied B&B: root cases, x/y/t and ring/core splits, leaf types, tbnb_certify replay, Addenda 3–7 do not weaken validity — BEWIESEN; theorem leaves MT23/TT14 valid under Σn = 17 — BEWIESEN; certifier gaps S1/S2 — OFFEN until repaired.
8. Lemma C — BEWIESEN (SAT + sound interval relaxation); 8/8 sanity tests.
9. geometry_box_fast ≡ geometry_box — BEWIESEN (own proof; FRAMEWORK §6 wording wrong in general) + VERIFIZIERT-EXAKT (83 random cases, 2 full certificates, 0 mismatches).
10. MT23/TT14 statements match their certificates — BEWIESEN; re-run PASS with identical numbers — VERIFIZIERT-EXAKT.
11. iv_fa4: Γ = (999999791, 822349355), M = 16120521052, surplus 168873651 — VERIFIZIERT-EXAKT (original geometry, exit 0).
12. u12_none_2244: pattern surplus 1861340923; pool gammas/M/655 coverage flags identical to cloud — VERIFIZIERT-EXAKT (Python + own JS).
13. tbnb_f10_c4 leaf …1.2.1.1: PASS surplus 37080140, fast = original = JS; certificate content == node classes — VERIFIZIERT-EXAKT.
14. 56/57 patterns with f ≥ 12 covered (only (3,3,3,3) open); 91/540 for f = 5..11 without E1 — VERIFIZIERT-EXAKT (coverage logic re-run on the clone's verifier outputs; the other pools' minima are author+JS-checked, not re-run by me).
15. Kleddamag replay Γ = 1000026844 equals Kleddamag's own full-replay value; README explanation unnecessary — BEWIESEN (documentary).
16. E1 pattern at D = 4/5: f = 11, 4 corners, sides (2,2,1,2), nearest distance to threshold 0.0958 — FLOAT.

## open issues
- S1: bind pre-existing leaf certificates to the replayed node (content + weights) in tbnb_certify.build; record events.jsonl hash in report.json.
- S2: assert Σ n_k = 17 for theorem leaves (and root profile), full SHA-256 pinning of MT23/TT14 certificates.
- (3,3,3,3) and all f = 6..11 families still running (out of scope; not claimed done).
- Not re-run: the other 16 pools, iv_f12_c3/c4, iv_f5_c*, full tbnb trees (compute cap).

## corrections to prior work
- FRAMEWORK §6 justification (breakpoints outside queried strips) is false in general; correct proof supplied (conclusion stands).
- kled466_replay/README.md: the 3196-unit "difference" is not a difference to Kleddamag's replay (which also gives 1000026844).
- STATUS/SCHRITT1: JS pool replay missing for u12_BLTR_2323.

## next steps
1. Apply S1/S2 repairs to tbnb_certify.py (cloud + local), re-run tbnb_certify on every family before verify_coverage consumes the reports.
2. Add profile-sum asserts (verify_coverage, corner_zone_cases), full-hash pinning, events.jsonl hash in report.json.
3. Fix FRAMEWORK §6 text, kled466 README, D1/D2/D4/D5 doc items.
4. Optional: JS replay for u12_BLTR_2323; align absolute-sum bound to 2^50.
