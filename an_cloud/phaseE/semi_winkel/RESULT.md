# RESULT e2-semi-angle (final, 30 Sep 2026, 15:35 CEST)

Label e2-semi-angle. Dir /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E2/e2-semi-angle.
No ALERT: no packing with side < U was found or computed. Wall clock 10:16–15:35. CPU ≈ 4.3 CPU-h (cap 6), all at
nice 15, one heavy process at a time. German note: SEMI_WINKEL_FUER_CLOUD.md. LaTeX: tex/semi_aniso.tex (+ PDF).

## Gate report
G2: FLOAT min L-U on domain=6.82e-4 (AN domain outside the SEMI cube; face phi7=+0.036; block mode phi0/5/8- 1.00e-3;
2.3e-3 to 3.5e-3 at 5 deg; phi3+/phi8+ beyond 0.055 infeasible) | certified angle radius A=873/10000 rad = 5.002 deg for the
tilted squares 0,3,5,7,8 (other core angles 17/500), node side at growth level G=1/10000 | positions radius=3/100 (profile
AN873) and 17/500 (profile AN873P34) | checkers A/B/C=824/824 each (AN873, 105472 systems, exact tiling, exit 0) and 921/921
each (P34, 117888 systems); T1-AN 94/94 lines (two checkers, both profiles); zone Z4: slot checkers A7/B7 stage lines identical
to s12b | NCs=19/19 node-checker runs rejected + tiling NC + producer NCs (SEMI-cube box 0/32 closed; 6/6 genuine
near-minimisers open at 1.2 d_X) + T1 6/6 + Z4 control + handover 32/32 tests | handover checker updated=YES
(handover/code/check_aniso_handover.py: profiles AN873/AN873P34; PASS-Z4 unconditional, PASS-SLOT with localised 13/4/2,
PASS-COND needs H-SLOT-AN; d2 census: tilted-angle siblings s88-s97 10/10 PASS-SLOT with P34) | effect on 2c cost (est.)=the
G2 slabs (~70 % of d2's ~150 CPU-h slot part per E1 image) become one handover node per slab -> ~45 CPU-h per E1 image
(VERMUTUNG, range 10-200); unconditional in Z4 and wherever 13/4/2 are localised; H-SLOT-AN (T3 on the full domain) OFFEN.

## What is proved (status)
- **Domain AN (Def.)**: core centres within R_P (3/100 or 17/500), tilted angles 0,3,5,7,8 within A = 873/10000, other core
  angles within 17/500, in SEMI-E1's fixed labelled E1 frame. SEMI cube = all tilted angles within 17/500.
- **Proposition AN-node** — VERIFIZIERT-EXAKT (checkers A python-flint, B pure-integer Python, C JavaScript BigInt; all
  derived from the S1.3 checkers by asserted patch scripts): no AN node system (32 classes; SEMI relaxations 6:0|3, 15:0|3;
  TIGHT relaxation 7:3|8 dropping only pair:8:1:7:3) has a solution with L − U ≤ 1/10000 whose pose lies in
  [−A,A]^5 ∖ (−17/500,17/500)^5. S4 carries a nonzero multiplier only in leaves inside the zone Z4 (φ0,φ3,φ5,φ8 within
  17/500), asserted by all checkers. AN873: 1406 nodes, 824 leaves (52 use S4). AN873P34: 1600 nodes, 921 leaves (55 use S4).
- **T1-AN** — VERIFIZIERT-EXAKT (satA_an arb + satB_an mpmath, both profiles): on the AN box every separating line of the
  15 core contact pairs is E1-tight or one of 6:0|3, 15:0|3, 7:3|8.
- **Zone Z4** — VERIFIZIERT-EXAKT: s12b's SLOT-CONFINEMENT at 17/500 holds with square 7 at ±A (slot search bins
  set-identical to s12b's certified r0.034 bins; patched checkers A7/B7 give stage lines identical to s12b's certified
  runs; s12b's stage 5b unchanged; control with radius 1/2 fails in stage 1). With s12c Prop. 7 and s12a D034 (neither uses
  square 7): **Theorem AN on Z4 is unconditional** (BEWIESEN modulo VERIFIZIERT-EXAKT).
- **Theorem AN-slot** — BEWIESEN modulo VERIFIZIERT-EXAKT: if the non-core squares 13, 4, 2 satisfy the STRUT lemma
  hypotheses for (3,13,12), (8,4,16) and the SHELF lemma hypotheses for (2,6), then an AN-close packing with pose outside
  the SEMI cube has L − U > 1/10000. The handover checker verifies these hypotheses exactly over 2c node boxes.
- **Theorem AN (conditional)** — BEWIESEN modulo VERIFIZIERT-EXAKT and H-SLOT-AN (OFFEN): the same without localisation.
  With Theorem x: AN-close packings in [0,U]^2 are in the equality family; none exists in a smaller square.

## Key steps and findings
- FLOAT (genuine-packing SLSQP on the AN box, 360 solves): table in tex Section FLOAT; min 6.82e-4 at φ7 = +0.036.
- The SEMI relaxation of 7:3|8 is feasible at d = −5.4e-3 for φ8 = −0.0785 (FLOAT) → tight relaxation used.
- Without S4 the node systems reach d = −2.8e-4 at φ7 = −0.034 (FLOAT) → S4 policy (S4 only in Z4, where STRUT-4 applies).
- Production run v1 (producer Hessian inflation 1.05): checker C rejected 4 thin leaves (producer margins ~1e-7; the
  checkers' own Hessian enclosures are up to 0.21 % larger). Production uses inflation 1.06; v1 archived.
- Handover path A initially used arb midpoint-radius products (DISAGREE verdicts in a tolerance probe); fixed to exact
  endpoints. Slot-form tolerance: 13 within ±0.1/±5°, 4 within ±0.05/±3°, 2 within ±0.1/±10° pass at all tested corners.
- FLOAT evidence for H-SLOT-AN: slot search on the full AN core box passes stages 1–4 (hull 0.90152 < 1, 3 pocket
  components, bins 5630/11227/42595/32942 vs reference 5341/7954/24374/18977); genuine-packing margins: STRUT-13 slack
  ≥ 0.357, STRUT-4 slack ≥ 0.137, shelf ≥ 0.382, u4 ≥ −0.130, u13 ≥ −0.128.

## Files
- Certificates: data/an873/, data/an873p34/ (journal + shards), data/systems_an.json, data/satA_an_cert_AN873[P34].json,
  data/slot/ (Z4 slot certificate and checker reports); v1 archive data/an873_v1_hinf105/.
- Producer: code/abb.py, aproducer.py, acommon.py, aniso_systems.py, export_systems_an.py.
- Checkers: code/chk/checkA_an.py, checkB_an.py, checkC_an.mjs (+ patch_A/B/C.py, *_orig.*); code/sat/satA_an.py,
  satB_an.py (+ patch_sat.py); code/slot/check_slotA_7.py, check_slotB_7.py, slot_search_7.py, compare_bins.py.
- Controls: code/make_ncs.py, producer_ncs.py, tiling_nc.py; data/nc_an/, data/nc_sat/; logs/exit_codes_*.txt.
- FLOAT: code/aniso_scan.py, nodesys_nlp.py, nodesys_scan2.py, altA_test.py, droprow_test.py, slot_margins_an.py,
  code/slot/slot_search_an.py; data/scan_Rp030.jsonl, data/ns_scan_noS4.jsonl, data/slot_margins_an873.json.
- Handover: handover/code/check_aniso_handover.py (+ a3a copies), handover/tests/ (run_an_tests.py 32/32,
  d2_census_an.py, d2_census_an_cut.py, slot_tolerance.py), handover/logs/.
- Docs: SEMI_WINKEL_FUER_CLOUD.md, tex/semi_aniso.tex/.pdf, tex/numbers_an.tex (code/make_numbers_an.py),
  data/summary_an.json, MANIFEST.json (SHA-256), STATE.md, data/cpu_account.json.

## Open
1. H-SLOT-AN outside Z4 (T3 of s12b on the full AN domain: port the slot checkers to per-square radii for 0,3,5,8 and
   redo STRUT-13 stage 5/5b with square 3 at ±A). Until then: PASS-SLOT needs localised 13/4/2; drop variants PASS-COND.
2. Reviews (mathematical and numerical) of the node lemma with per-coordinate radii, the tight 7:3|8 relaxation, the S4
   policy, the slot form, the patched checkers and the handover checker.
3. Possible band 5.0°–5.5° if the cloud's LP/g10 closes square-8 slabs only from 5.5° (d2): rerun abb.py with A = 6°.
4. The number of replayed multiplier vectors differs by 0.05 % between checker A and B/C (early-exit bookkeeping);
   all leaves and systems close in all three; not investigated further.

## Next steps
1. Cloud: use check_aniso_handover.py (profile AN873P34, or AN873 with 3/100 position targets) in the E1 ladder of 2c.
2. Prove H-SLOT-AN (see Open 1).
3. Adversarial reviews.
