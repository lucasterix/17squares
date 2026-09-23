<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_04ce973d-921). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — verify-manuscript-repairs

## Summary

I checked all fifteen proposed manuscript edits (M1-M15) and both resolutions (f0, f1) at f505750 against SOLUTION.tex lines 708-1491. The file is unchanged (sha256 abaf43c9...17916). Nothing is rejected. I found one new precision item, N1.

Verdict mapping: SOUND = APPROVE, REPAIRABLE = APPROVE-WITH-CHANGE, FAILED = REJECT.
- **APPROVE:** M1, M2, M6, M8, M11, M13, M14, M15.
- **APPROVE-WITH-CHANGE (exact LaTeX in APPROVED_EDITS.md):** M3, M4, M5, M7, M9, M10, M12, N1.

Every defect is real.
- **M1 is false.** I rebuilt the exact in-class configuration with my own Fraction code. Its SAT deficit is g = 6115003153/577854580000 ≈ 0.01058, below 0.0115.
- **M2 overclaims.** The same pair has intersection area 0.000112 < 1.6e-4.
- **M9 and M10 have real proof gaps.** Each needed more than the auditor proposed: for M9 a citation of the standing assumption; for M10 the displayed '<' must also become '<='.
- **f1's complement text is right apart from wording.** Its equivalence claim is correct and its witness and constants replay. I use thresholds 8.031/8.141/8.289 so it matches cor:threetilted, and made three small wording fixes.

Checkers:
- verify_geometry.py: 22 checks, 0 FAIL.
- verify_constants.py: 27 checks, 0 FAIL.

E1 is in class (c) and is not excluded by any approved text. The LaTeX was not compiled (no TeX engine). No new domain is excluded, and G is unresolved.

## Overall

All fifteen edits and both resolutions (f0, f1) are checked: none rejected, eight approved as proposed, eight approved with an exact changed text (seven edits plus the new item N1). APPROVED_EDITS.md is the vetted list master can apply to the manuscript.

Full report (the harness refused the REPORT.md rewrite, so REPORT.txt on disk holds this text):

verify-manuscript-repairs is a non-author audit at f505750 of ff1-manuscript-audit's M1-M15 and resolutions f0/f1. Target: SOLUTION.tex lines 708-1491, sha256 abaf43c9...e25e17916, unchanged.

Conventions follow the manuscript: L <= L0 = 11689/2500; squares closed, interiors disjoint, boundary contact allowed; chords at interior abscissae are open; generic phases exclude core endpoints.

Dependencies:
- FC1, M1, TKPG/TA1 and SC1 are inherited audits. I counted SC1's certificate leaves but did not re-run the certificate.
- FF1 was freshly audited in this run.
- RP3/RP4, MP6/MP7, STRUCT and RP4O1 are not used.

Verdicts:
- APPROVE: M1 (+ optional sentence O1), M2, M6, M8 (+ optional 8.03), M11, M13, M14 (optional), M15.
- APPROVE-WITH-CHANGE: M3, M4, M5, M7, M9, M10, M12, and new item N1 (line 1336).
- REJECT: none.

Key derivations:
- **M1 (false):** exact configuration, cell (0,1), theta1=0, frame (21107271/28892729, 19730000/28892729). Both centres lie in R_j (checked by exact SAT). g = 6115003153/577854580000 ≈ 0.010582. A separating shift of sup-norm 0.00773 exists. Leaves: 13336 OK + 2784 F<=D.
- **M2:** exact intersection area 0.000112 < 1.6e-4.
- **M3:** only f1+f2>D is excluded; I reordered the auditor's non-sequitur 'Hence'.
- **M4/M5:**
  - Equivalence of (i)-(iv) with (a)/(b)/(c) proved.
  - Own kernel windows: 8.031° 2.41e-5, 8.141° 2.24e-5, 8.289° 9.2e-6, 8.03° 5.8e-5, (1°, 7.8°) 6.98e-3. 8.0317/8.1416/8.2892 also certified.
  - FC1TWO margin 1.83e-5.
  - Pair witness fully replayed, including the chord sum 511433/400000 and f1's derivation that r=3.
  - I use 8.031/8.141/8.289 to match cor:threetilted.
- **M9:** three real gaps. The replacement takes the union of the nested open chords and cites the standing assumption.
- **M10:** the displayed '<' must also become '<='.
- **M12:** 0.8958548 < delta* < 0.8958549.
- **N1:** line 1336 cites the proof of thm:twoangle, not its statement.

Replay, from the worktree root:
- `/opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/verify-manuscript-repairs/verify_geometry.py` → "GEOMETRY: 22 checks, 0 FAIL".
- `/opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/verify-manuscript-repairs/verify_constants.py` → "CONSTANTS: 27 checks, 0 FAIL".

Controls and independence:
- E1 is in class (c) (N=7, cheapest five-chain 4.13007) and is not excluded.
- Nothing was imported from producer, auditor or resolver code.

Remaining gap:
- The LaTeX was not compiled (no TeX engine).
- The SC1 certificate itself is not re-verified here.
- f0's remark extending lem:pinnedcols/lem:corner to k1=k2 is not an edit or a claim.
- FC1TWO needs formal candidate handling.
- G is unresolved.

### M1 (lines 1443-1445, '0.0115 true slack in sup norm') — SOUND

APPROVE. The sentence is false. I rebuilt the exact counter-configuration with my own Fractions: cell (0,1), theta1=0, frame (21107271/28892729, 19730000/28892729), a1=(1/2,22071/10000). It has f1+f2-D=0.0165>0. Both centres lie in R_j: containment, band box, and all 24 rectangles by exact SAT. SAT deficit g=6115003153/577854580000≈0.010582 < 0.0115. A shift of g*n* (sup-norm 0.00773) separates the squares. Leaf files give 13336 OK + 2784 F<=D = 16120, min width 2^-9, smallest float eye-margin 1.33e-5. So the auditor's replacement text is accurate.

Repair / gap: Optional sentence O1 may be appended (exact configuration, deficit ≈0.01058).

Evidence: teams/team-a/runs/20260923-01/verify-manuscript-repairs/verify_geometry.py, teams/team-a/runs/20260923-01/verify-manuscript-repairs/verify_geometry.out

### M2 (lines 1441-1443, 'every pair of admissible centres') — SOUND

APPROVE. The 19607-pair sample comes from the SC1 cross-audit record. The M1 pair is admissible and in the class, and its exact clipped intersection area is 0.000112239 < 1.6e-4, so the universal reading is false. The validation is not used in any proof.

Evidence: teams/team-a/runs/20260923-01/verify-manuscript-repairs/verify_geometry.out

### M3 (title and lines 1299-1303, same-cell 'never realised') — REPAIRABLE

APPROVE-WITH-CHANGE. The overclaim is real: the certificate treats only f1+f2>D, and the same-band case with f1+f2<=D is unproved (not refuted). The auditor's text puts 'Hence f1+f2<=D' after the regime description, which is a non sequitur. The replacement reorders it and defines 'same-cell regime' as f1+f2>D, so the lemma and theorem names stay correct.

Repair / gap: Exact replacement title and paragraph in APPROVED_EDITS.md.

Evidence: teams/team-a/runs/20260923-01/verify-manuscript-repairs/APPROVED_EDITS.md

### M4 + f1 REPLACEMENT_sec_complement (lines 1466-1477) — REPAIRABLE

APPROVE-WITH-CHANGE, consolidated with f1's text. I proved that (i)-(iv) is equivalent to (i) plus one of (a) N=2 with f1+f2<=D, (b) N=3 with the stated maxima, (c) N>=4. The N=2 case uses 2f(6311/5000)>D. My own rigorous kernel certifies FF1 windows: 8.031°/1/64 rad 2.41e-5, 8.141°/0.5° 2.24e-5, 8.289°/0 9.2e-6, and 8.0317/8.1416/8.2892 too. The f1 instance (1°, 7.8°) has window 6.98e-3. The optional FC1TWO bound 2+2/w(0.924°)+1/sqrt2 >= 4.6756182 > L0 is verified and its logic re-derived. The E1 description matches its tilts (float): ten 0°, one 36.624°, six 39.805°; E1 is in class (c).

Repair / gap: Changes: use 8.031/8.141/8.289 (as in cor:threetilted) instead of 8.0317 etc.; write the interval as (pi/360,1/64]; 'some packings in class (c)'; replace the inaccurate 'thm:threetilted has instances for L<L0' with 'its proof applies verbatim with L0 replaced'.

Evidence: teams/team-a/runs/20260923-01/verify-manuscript-repairs/verify_constants.py, teams/team-a/runs/20260923-01/verify-manuscript-repairs/verify_constants.out, teams/team-a/runs/20260923-01/verify-manuscript-repairs/APPROVED_EDITS.md

### M5 (pair witness, lines 1481-1488) — REPAIRABLE

APPROVE-WITH-CHANGE: use f1's paragraph. The auditor's text assumes r=3 without saying why. f1 derives it: kappa takes the values 1 and 2, so thm:tokens makes lambda constant, and the forced row at A1'∩C3 gives lambda=3. Exact replay: frames (21/29, ±20/29); containment and disjoint interiors; A1 meets only C1, A2 only C2, both A' only C3; T1=(d,0.7398) < T2=(0.98305,s); the 24 rectangles are avoided; f1+f2<=D; y=59/20 is in C2 and interior to both projections; the chord sum is exactly 511433/400000 > gamma.

Evidence: teams/team-a/runs/20260923-01/verify-manuscript-repairs/verify_geometry.out

### M6 (thm:fivechain statement, 777-782) — SOUND

APPROVE. The proof builds the chain and applies lem:chain in coordinate order. Chain intervals are disjoint, so centres are distinct and the order is strict. thm:threetilted uses the chain's ends, so the added clause is exactly what the proof gives.

### M7 (pinning, 899-903) — REPAIRABLE

APPROVE-WITH-CHANGE (precision). Re-derived: p2 >= (w1+1/w1)/2 + b2/2 >= 1 + b_min/2, and so on; p4 <= L - (w5+b5)/2 - b4/2 <= L0 - 1 - b_min/2.

Repair / gap: Add 'p5 <= L - w5/2 <= L0 - w5/2' and 'b_k >= b_min for every member' (exact text in APPROVED_EDITS.md).

### M8 (cor:threetilted 'every b up to 8.031') — SOUND

APPROVE. Both reasons are valid: the tilted set is unchanged, and (C3) is monotone because b_min and z are nonincreasing in b when rho>1/2. The historical bracket end is 8.03171°; I also certified 8.031° and 8.0317° directly. The optional change [-8°,8°] to [-8.03°,8.03°] is approved (window 5.8e-5).

### M9 (lem:corner proof, 1367-1378) — REPAIRABLE

APPROVE-WITH-CHANGE. All three gaps are real: the chord at u=X is not in C_{k+1}; X>s-d is possible (X<=0.338 while s-d=0.246); t=0 is omitted. The proof also uses an uncited standing assumption. Re-derived: y_R lies in (r+gamma, r+2); a1 + a2 tan t <= 0; hence w(d-2+2s) >= 1, contradicted by 2*7071^2 < 10^8.

Repair / gap: Full replacement LaTeX in APPROVED_EDITS.md: union of the nested open chords for u in (max(0,X-(s-d)),X), m=r+1 forced, t=0 excluded, standing assumption cited, symmetric step via cor:pin rows.

### M10 (lem:pinnedcols a=inf T, 1351-1352) — REPAIRABLE

APPROVE-WITH-CHANGE. Changing only 'a<inf T' to 'a<=inf T' leaves the displayed strict bound false at a=inf T when k-k'=1. That bound must become 'a+k's <= inf T+ks-s = min_i(x_i-f_i/2)-s'. The next inequality is strict, so the proof survives.

### M11 (eps_n undefined) — SOUND

APPROVE. |n-n^c|_2 <= |theta_o-theta_o^c| <= eps_o, and W is sqrt2-Lipschitz with sqrt2/2 < 3/4. The code uses the owner's eps (read for information only). Optional: rename the sign epsilon to avoid the clash with eps_j.

### M12 (decimals, 1065 and 1082-1083) — REPAIRABLE

APPROVE-WITH-CHANGE. Own enclosures: 1/64 rad = 0.89524655°; c0 is in (0.9842466094, 0.9842466095); L0/5 < c0; 0.8958548 < delta* < 0.8958549. So line 1082's 'delta < 0.8958548°' rounds the wrong way. ell(0.896°) < c0 is certified.

Repair / gap: Add f0's text: delta < delta*, with 0.8958548° < delta* < 0.8958549°.

### M13 ('three ways' -> 'four ways', line 110) — SOUND

APPROVE. Four results are listed. The optional 8° -> 8.03° changes at lines 48 and 117 are safe.

### M14 (provenance note, optional) — SOUND

APPROVE (optional). Not a mathematical defect.

### M15 (z' sign, line 912) — SOUND

APPROVE. z' = (cos t - sin t)(1/2 - rho w) <= 0, with equality only at pi/4. rho = 0.7367, 0.7101, 0.6756 in the three instances.

### N1 (new: line 1336 'by that theorem') — REPAIRABLE

The common band, A_j within [ks,(k+1)s+d] and A_j' within [rs,(r+1)s+d] come from the proof of thm:twoangle, not its statement (the same kind of issue as M6).

Repair / gap: Replace with 'by the proof of that theorem (steps One band, Distinct columns and Centre box)'.

### Resolution f0 (T2) — SOUND

REPAIR confirmed. I reconstructed the M1 counterexample and the M2 area exactly and confirmed the M12 delta* addition. The M3 'unproved, not refuted' verdict is correct. Its lem:pinnedcols extension remark (k1=k2) is sound as sketched, but it is not an edit or a claim.

### Resolution f1 (T3) — REPAIRABLE

REPAIR confirmed with changes: exactness proof verified; witness replayed; (1°, 7.8°) and 0.924° verified. It needs threshold consistency with cor:threetilted and three wording fixes, all folded into the M4/M5 text.

## excluded_domains_if_sound

No new domain is excluded. This is an audit of manuscript wording and proofs. It confirms that the approved text states only proved content: FC1, two tilts > 1/64 rad, FF1 at 8.031/8.141/8.289 deg, and SC1's f1+f2<=D.

## adversary_should_attack

(1) My consolidated M4 text, especially whether the claimed equivalence is exact relative to the listed statements, and whether N_{pi/360} and N_0 are handled correctly in class (b). (2) My M9 replacement: that each open chord for u in (max(0,X-(s-d)),X) lies in int Q, and that the union is contained in [0,L0] \ B. (3) The M10 change at a = inf T when inf T > d. (4) The outward-rounding directions in verify_constants.py, in particular z_lo and sigma/b_min taken as lower bounds.

## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/verify-manuscript-repairs/APPROVED_EDITS.md
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/verify-manuscript-repairs/REPORT.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/verify-manuscript-repairs/REPORT.md
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/verify-manuscript-repairs/verify_geometry.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/verify-manuscript-repairs/verify_geometry.out
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/verify-manuscript-repairs/verify_constants.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/verify-manuscript-repairs/verify_constants.out
