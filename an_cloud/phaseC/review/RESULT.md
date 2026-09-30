# RESULT rv-leaves (30 Sep 2026, 00:51–01:35 CEST)

label: rv-leaves
dir: /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/R/rv-leaves
CPU: about 0.08 CPU-h of 2 (all at nice 15, one process at a time). No packing below U found or computed (no ALERT).

## gate_report
rv-leaves: SEMI handover verdict=ACCEPT-with-repairs (no mathematical defect; declare Kleddamag dependency, wire
the adapter to bnb_certify replay dirs, 0-node batches are errors), g10 node test verdict=ACCEPT-with-repairs (no
mathematical defect; hard rule "leaf = check_chain exit 0 AND g10_contain_exact exit 0, never the primary's ok flag"
because the primary accepted >3/2-rad full-period windows that the checker rejects; assert x0,y0>=0 and n==17;
strengthen the NCs; full-period rattler classes need one bnb2 split first), findings fatal/serious/minor/doc=0/2/7/6
(the 2 serious: shared Kleddamag dependency contradicting FRAMEWORK §0; primary-vs-checker rule), re-runs=a3a suite
513/513 + wall_touch + allowance + JS 495/495 + FLOAT 300/300 + 4 native batches (1 PASS + 6 FAIL each) + 12 real
replay residuals 0/12 PASS + g10 check_chain 16 certs (15 accepted, full-period one correctly rejected) + containment
16/16 + 12/12 residual leaves in root box, own spot checks=own_semi_check.py 25/25 requests consistent with a3a (incl.
16 adversarial and a ±1e-12 threshold) + own_g10_check.py 8 certificates + 1 leaf fully re-derived from the tex,
NCs=SEMI 12 adversarial FAIL cases + suite 30/30 + threshold; g10 L_min 16/16, format-target 16/16, strong-target 3/3,
corrupted-line 3/3, boundary+1e-12 1/1 — all rejected as required.

## Milestones
- Read all leaf documents, the theorem statements they use, the frame-programme semantics and all checkers: reached.
- Mathematical chain of (A) verified item by item (wall touch incl. exact zeros, translation lemma, Thm C(i)/x(i)
  usage with Def. 4.1, commuting lemma, bilinear corner argument, core restriction/injectivity, angle/sign/chain
  semantics vs FRAMEWORK §5 + make_intervals + pair_overlap convention): reached, no defect.
- Mathematical chain of (B) verified (what CHAIN proves, target U_hi exact, back-scaling containment incl. boundaries,
  angle representatives/sign sets/wrap-45, rattler pieces cover FULL exactly, checker independence): reached, no defect.
- Re-runs of both evidence sets: reached (Section 4 of REVIEW.md).
- Own independent spot-checkers for one SEMI case (25 requests) and one g10 certificate (8 certs): reached.
- REVIEW.md with findings and verdicts: reached.

## Claims (labels)
- U < U_hi < T with U_hi = 6516737830346070288263373431971037812025159/2^140 = upper end of the U isolating
  interval; P_L(U_hi) > 0, P_L(cU) < 0: VERIFIZIERT-EXAKT (own).
- FULL chain = 2486 intervals with a_k = k/6000, b_k = min((k+1)/6000, 20711/50000), as both leaves assume:
  VERIFIZIERT-EXAKT (frame programme's make_intervals re-run).
- Angle-sign convention identical in e1_exact.json, g10 ratgeom and bnb2 pair_overlap (u = (cos, sin), sign −1 =
  sin negated): VERIFIZIERT (code reading).
- Handover Theorem 6 (a3a) is correct given SEMI-E1 C(i)/x(i), LE1 Prop. 3.3 and Kleddamag: BEWIESEN (reviewed).
- CHAIN theorem + node test logic (b2/g10) is correct given Kleddamag: BEWIESEN (reviewed); instances:
  VERIFIZIERT-EXAKT (check_chain + own checker).
- a3a checker two paths + JS + own checker agree on every request tried (513 suite, 495 JS, 300 float, 25 own):
  VERIFIZIERT-EXAKT.
- The g10 primary accepts full-period windows (rat_*_A45, ok:true) that the checker rejects: VERIFIZIERT (re-run).
- Both leaves need Kleddamag's L > 4.66001; FRAMEWORK §0 claims independence from it: BEWIESEN (structural).
- Exact square-1 position threshold X1 = 0.52397926555063042…: both checkers flip between X1 ∓ 1e-12:
  VERIFIZIERT-EXAKT.

## Corrections to prior work
- B2_FUER_CLOUD / b2 RESULT: the NC "Ziel T + 0,01 37/37 abgelehnt" is a format check only (certificate target <
  requested target); the arithmetic is exercised only when the certificate's own target/Lmax is raised (done here,
  rejected 3/3).
- runs/g10_rattler.jsonl records ok:true for full-period windows (A45) that are not valid certificates (angle range
  > 3/2 rad); the two-piece construction (84° + 6°) in B2_FUER_CLOUD is the correct statement.
- a3a README §1 lists Kleddamag as a hypothesis (correct), but FRAMEWORK §0 says it is not needed by the frame
  programme; the two documents must be reconciled in the final dependency list.
- a3a bnb2_adapter: live bnb2 run directories carry no 'residual' results (only 'split'); the adapter works on
  bnb_certify replay directories.
- My own g10_rerun.sh captured tail's exit codes; the JSON fields were used instead (no effect on conclusions).

## Open issues
- Kleddamag dependency (declare or replace by an internal frame-programme bound at T' = 4.66001).
- Integration in bnb_certify not done by anyone yet: leaf record format (node hash, L_min, T, target), the hard
  checker rule, and the full-period-class split rule.
- B2's "enlarged node p + 0.02" NC and the 130 all-variant certificates were not re-run here (16 certificates were).
- Theorem C(i)/x(i) themselves and STRUT-4/SLIDE-4 were not re-reviewed (out of scope; rv-semi-e1 covered Thm x).
- No real bnb2_e1p residual node exists yet; all SEMI PASS cases are synthetic or native-by-construction.

## Next steps
1. Cloud: implement the leaf types in bnb_certify with the hard rules above; store per-leaf certificates.
2. Add the strong NCs (raised target inside the certificate, corrupted line/multiplier) to verify_nodecerts.py.
3. Add asserts (x0, y0 >= 0; 17 classes) to g10_contain_exact.py; make 0-node batches an error in the a3a CLI.
4. Decide the Kleddamag question at programme level (declare EXTERN dependency or derive internally).
5. Split rule for full-period classes before the node test; re-test the rattler pieces as real bnb2 children.

## Files
REVIEW.md, STATE.md, RESULT.md, own_semi_check.py, own_g10_check.py, make_semi_adv.py, runs/ (logs, g10_rerun.jsonl,
semi_batch_*.json, semi_req/, semi_adv/ (_expected.json, _results.json), nc/).
