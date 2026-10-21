<!-- Materialized by the Team A spawner from the worker's structured final output (wf_3ee12326-cfd). -->

# Result: chord-audit (non-author audit of UNIT-CHORD-FENCE, plus a bounded C13 comparison)

Overall: **UNIT-CHORD-FENCE items 1-5 are SOUND in this independent non-author audit. There is no exact additional rejection. The c=4 branch is redundant with FOLD-SUM (proof RED-C), and nothing fires at root level (0 of 3750). The specific undecided comparison is the c=2 mixed branch against the actual FOLD-HM rows. There is no gain against accepted scopes, and the bounds are unchanged: 461300/99853 < s_17 <= U.**

## Relevance (spawner, per control/RESULT_REVIEW.md; master assigns the final category)

- **Validity stage:** non-author audit of the master candidate UNIT-CHORD-FENCE. Items 1-5 are SOUND. One scope note: the four-square control has tilt ~44.8 deg with w*d > 1, outside every C13 tilt range.
- **Auditor additions (proved):**
  - The combined-rule violations are exactly three patterns (c = 4, c = 2, c = 0).
  - **RED-C:** for w < 1/d, i.e. tilts below ~28.8 deg, a centre within d/2 of a line forces a chord longer than d. Every probe gap in (0,V) has length exactly d, so the c = 4 branch contradicts FOLD-SUM and is logically redundant on all C13 tilts.
- **Bounded comparison:** an exact null root scan, 3,750 root x-projections with 0 rejections, and a proved reason for the null. The comparison left undecided is the **c = 2 branch** against the actual FOLD-HM node rows: an exact x-only witness exists where only the pair branch fires. Deciding it needs a proof about y-positions or a bounded instrumented node replay; neither was done.
- **Gain against the ACCEPTED scopes:** none. This is verification plus a redundancy proof.
- **Proposed decision:** hand UNIT-CHORD-FENCE to the master for admission, with the control scope note. Launch no consumer on the 13.5-deg roots. If C13-T135 closes all 8 roots, no gain is possible there anyway. Reopen only with a c = 2 escape proof, or for a domain that C13 does not close.
- **Budget:** about 10 minutes wall time and about 1.2 s CPU, well inside the 30 min / 5 CPU-min cap.

## Verdicts

- **1. Unit-length chords through near-axis cores; min chord min(1,sqrt2-2u)**: SOUND. Chord formula re-derived and checked exactly against polygon clipping (500 pairs). The r-bound is strict via 1/(w+1). Core margin 451/196608000, core inside the square. The general bound holds by the negative w-derivative. Tilt signs and square contacts are handled correctly.
- **2. Central empty band d/2, joint one-centre width-one band, same full line**: SOUND. Margins 959/25000000 and 5257279/6250000. Both lemmas have the same hypothesis, so one full line serves both. The full line exists by the 13>12 pigeonhole on the lines k=0..3.
- **3. Owner removal, rational open-interval box test, generic phases, six wide-only patterns**: SOUND. The phase sets are open, so a nonempty intersection yields a generic phase. Corollary (2) and the six patterns are re-derived. Added (PROVED): the combined-rule violations are exactly c=4, c=2 and c=0.
- **4. Four-square probe-only control and projected-x control**: SOUND. Rebuilt independently; values match the author's. The projected-x control is a c=4 pattern. Scope remark: the four-square control has tilt about 44.8 deg with w*d>1, outside all C13 tilt ranges. The controls are not packings or full-model roots. E1 has only 10 tilts <=1/64, so it lies outside the hypothesis. Note: Add a scope note that the four-square control is outside the C13 tilt domain.
- **5. Wide-band-only inactivity on all 13.5-degree roots**: SOUND. Exact check that r*w <= R at the root tilt top; the guards hold. The argument is re-derived. It does not cover the central band or the combined rule.
- **Bounded comparison with C13 FOLD/HM**: UNVERIFIED. Root scan: 0 of 3750 rejected, with a proof why. RED-C proves the c=4 branch is implied by FOLD-SUM for w<1/d. The c=0 branch is inactive. The c=2 mixed branch remains: the specific undecided comparison, with an exact x-only witness at phase 59443/80000. Note: Decide whether c=2 configurations in the 13.5-deg roots already give need_i+need_(i+1)>=2 via probe counts or HM. Optional sound combined rule: need_k=max(count, HM 2, chord 1).

## Report

FULL REPORT (/Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260925-04/chord-audit/REPORT.txt; the harness refused REPORT.md)

chord-audit (A-20260925-019 rev 2): non-author audit of UNIT_CHORD_FENCE, plus a bounded C13 comparison.
Object pinned at main 61ef939: research/master/interface-integration-20260925/{UNIT_CHORD_FENCE.tex, chord_check.py, CHORD_CHECKS.json, FULL_COLUMN_FENCE_V2.tex, REPORT.md, TEAM_A_NEXT.md}. I read chord_check.py but did not import or run it. Every check uses my own exact code, chord_audit_check.py, with Fractions only. Wall time about 10 minutes, CPU about 1.2 s, one process.

Dependencies (control/claims.json at 61ef939):
- UNIT-CHORD-FENCE (the object): master-proof-audit-pending.
- FULL-COLUMN-FENCE, C13-PIN17, F15, CM9, WP147, H16-R3, NOTCH, MULTI-NOTCH: accepted-master-audited.
- C13-T135: candidate-master-integration-pending.
- FOLD-SUM, HM and FOLD-HM are lemmas in C13_RESIDUAL2.txt Section 5, so they sit inside candidate C13-T135.

Conventions: closed unit squares, disjoint interiors, contact allowed. Container [0,L]^2 inside [0,V]^2 with L<=V. Chords are open. The central band is closed (distance <=d/2) and the wide band is open (distance <1/2). A generic phase means no core-projection endpoint lies on a+sZ.

ITEM VERDICTS
1. Unit chords: SOUND.
   - The chord formula min(1/c,(w/2-u)/(cz)) is re-derived and checked exactly against polygon clipping at 500 rational points.
   - Offset u<1/2 gives chord >1/(w+1) >= sqrt2-1.
   - Core lemma: margin 451/196608000, and s(1+eps)<1.
   - General bound min(1,sqrt2-2u): the w-derivative numerator is -(w-2u)^2+4u^2-1<0.
   - Tilt signs and square contacts are handled correctly.
2. Bands and the shared line: SOUND.
   - Empty-band margin: 959/25000000. Wide-band margin: 5257279/6250000.
   - Both lemmas need only "a line meets four near-axis cores", so the same full line satisfies both.
   - Such a line exists: only lines k=0..3 lie in (0,V), at most four cores per line (5s>V), and 13>12.
3. Box test, phases and patterns: SOUND.
   - The N and W phase sets are open, so any nonempty intersection contains a generic phase.
   - Corollary (2) and the six wide-only patterns are re-derived.
   - Own addition (PROVED): the combined rule's violations are exactly three patterns. c=4: each column has its own centre within d/2. c=2: two central columns plus two adjacent columns holding the same two remaining centres in both wide bands. c=0: the six wide-only patterns.
4. Controls: SOUND as stated.
   - Values match the author's: pair gap 3361/8450, minimum band-box gap 37627/1690000 over 64 checks, cylinder margin 311/40000.
   - The projected-x control is a c=4 pattern.
   - Scope remark: the four-square control has tilt about 44.8 deg, w=239/169 and w*d>1. It lies outside every C13 tilt range.
   - E1 at V has exactly 10 unsigned tilts <=1/64, so the 13-core hypothesis fails and nothing here excludes E1.
5. Wide-only inactivity on the 13.5-deg roots: SOUND.
   - Checked exactly: r*w <= R=59055/524288 at the root tilt top (margin about 1.04e-6, float label).
   - Guards hold: h+2R<s-delta, and h-2R-delta=757441/163840000.
   - This says nothing about the central band or the combined rule.

BOUNDED COMPARISON
(a) Root scan (COMPUTED_RIGOROUS): 6 kappa_x assignments x 625 site tuples = 3750 root x-projections, with 0 rejections. PROVED reason: a pair needs an x-box narrower than delta<2R, and c=4 needs max e(kappa=d) < min e(kappa=s), which cannot hold uniformly on [-R,R].
(b) RED-C (PROVED): for w<1/d (tilt below about 28.8 deg), a centre within d/2 of a line gives an open chord longer than d, since (w-d)/(w^2-1)-d = w(1-dw)/(w^2-1) > 0. The gaps between probe windows in (0,V) all have length exactly d. So the chord meets a window and sup_b count_k>=1. A c=4 violation therefore contradicts FOLD-SUM, so the c=4 branch is logically redundant on all C13 tilts. This does not say which implemented node rejects first.
(c) SPECIFIC UNDECIDED COMPARISON: branch c=2.
   - Exact x-only witness: kappa_x=(d,d,s,s), sites (0,0,1,2), e_x=(1/1000,1/1000,0,0), phase 59443/80000. Only the pair branch fires. The pair offset is 7819/16000, and the pair chord at the tilt top is shorter than d (exact).
   - Undecided: whether probe counts or HM already give need_i+need_(i+1) >= 2 in every such C13 configuration, or whether some sub-box is rejected by the c=2 rule but not by P3/FOLD-HM/SITES.
   - Deciding it needs a proof about y-positions, or a bounded instrumented node replay. Neither was done.
   - If C13-T135 closes all 8 roots, no coverage gain on those roots is possible anyway.
Optional repair (sound): per column, need_k=max(probe count, 2 if HM, 1 if chord condition); reject when sum_k need_k>=4.

REPLAY: cd teams/team-a/runs/20260925-04/chord-audit && /opt/homebrew/bin/python3 chord_audit_check.py
Expected: PASS 500 chord checks; root scan 3750 tested 0 fired; sha256(json)= 3b70be24aea42587

RELEVANCE
- Validity stage: independent non-author audit, items 1-5 SOUND. Master acceptance is still open.
- Exact gain against ACCEPTED scopes: none. Bounds are unchanged: 461300/99853 < s_17 <= U.
- Contribution: verification, the proved redundancy RED-C, and an exact null root scan.
- Remaining gap: the c=2 branch against the actual FOLD-HM node rows. FOLD-SUM is candidate-level. k=7 and tilts above 13.5 deg are untouched.
- Proposed decision: admit UNIT-CHORD-FENCE as a proof ingredient, with a scope note on the control. Do not launch a consumer on the 13.5-deg roots. Reopen only with a c=2 escape proof, or for a domain C13 does not close.
