<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_6460ae73-908). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Objection resolution — ff1-manuscript-audit finding 0

- resolution: **repair**
- severity_if_defect: proof-gap
- files: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/ff1-manuscript-audit-f0/REPORT.md, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/ff1-manuscript-audit-f0/RESOLUTION.md, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/ff1-manuscript-audit-f0/check_constants.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/ff1-manuscript-audit-f0/check_constants.out, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/ff1-manuscript-audit-f0/sat_slack.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/ff1-manuscript-audit-f0/certify_m1_m3.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/ff1-manuscript-audit-f0/certify_m1_m3.out, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/ff1-manuscript-audit-f0/check_pair_witness.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/ff1-manuscript-audit-f0/check_pair_witness.out, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/ff1-manuscript-audit-f0/e1_control.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/ff1-manuscript-audit-f0/e1_control.out, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/ff1-manuscript-audit-f0/scan_discovery.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/ff1-manuscript-audit-f0/scan_discovery.out, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/ff1-manuscript-audit-f0/scan_samecell_le_D.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/ff1-manuscript-audit-f0/scan_samecell_le_D.out

## Derivation

RESOLUTION of finding T2 (ff1-manuscript-audit): SOLUTION.tex lines 708-1491. Resolver resolve/ff1-manuscript-audit-f0, worktree HEAD 479b329. SOLUTION.tex sha256 abaf43c9…e25e17916; PROPOSED_MANUSCRIPT_EDITS.md sha256 4f9d6199…. No producer or auditor code is used as evidence. I read one line of family-B/exact_core.py for information only (how eps_n is assigned) and ran none of it.

RESOLUTION: REPAIR. Severity: proof-gap. Nothing is fatal, and no theorem, threshold or dependency changes.
Every theorem statement in lines 708-1491 that later text relies on is valid and matches the audited sources, and thm:threetilted includes sigma>=b_min. The finding is still correct, and the text cannot be promoted as written:
- one sentence is false (M1, refuted by an exact configuration);
- two sentences claim more than was proved (M2, M3);
- two written proofs have gaps (M6, M9);
- M11 and M12 are precision defects.
The repairs below fix all of them, and I prove each one sufficient.

Conventions. L0=11689/2500, s=3937/4000, d=L0-4s, gamma=L0-4, D=s+d, C_k=(ks+d,(k+1)s), B=U(i+gamma,i+1), f=w-gamma(w^2-1). Squares are closed; interiors are disjoint; boundary contact is allowed.
The SAT deficit is g(a1,a2)=min over n in {u1,v1,u2,v2} of (h-|n.(a1-a2)|), with h=1/2+(|cos D|+|sin D|)/2, where D here is th1-th2. The interiors meet iff g>0 (SAT with the edge normals of both squares).
The excluded class is: orientation pairs with f1+f2>D, a cell (k,r), and centres in the regions R_j of thm:samecell.

M1 (line 1443) is FALSE; exact counterexample.
Source: 0.0115 is the minimum over the 13336 leaf centres (0.01151, a COMPUTED sample).
Configuration: cell (0,1), theta1=0, frame2=(21107271/28892729, 19730000/28892729) (about 43.068 deg), f1+f2-D=0.0165>0.
- Exact vertex enumeration of R_j (closed box minus 24 open octagons Rect+intQ, each written as 8 strict support inequalities) gives inf over R1xR2 of g: m*=6115003153/577854580000=0.0105822.
- It is attained at a1=(1/2,22071/10000) and a rational vertex a2.
- Checked directly, without octagons: containment, the fat-interval box, SAT against each of the 24 open rectangles, and the bands all hold. The squares overlap (g=m*>0, consistent with SC1).
- Displacing a2 by g*n* (sup-norm displacement at most g) separates the pair.
So the class infimum is at most 0.01059, below 0.01151 and below "about 0.0115". This holds under both the directional-SAT reading and the sup-norm reading.
The calculation reproduces the cross-audit's float values (0.010582; about 0.0112 in the corner cells), and a labelled grid gives the same value in all 8 boundary cells.
The "1.3e-5 margins are artefacts" sentence is also unproved.
Repair: the auditor's M1 text (sampled leaf-centre gap; strict positivity proved per leaf). Sufficient because thm:samecell uses only the per-leaf strict inequalities.

M2 (line 1442) claims more than was proved. "Every pair of admissible centres" rests on 19607 sampled pairs.
The exact M1 pair is admissible, lies in the class, and has intersection area 0.000112<1.6e-4 (exact convex clip). So the universal reading is false. The pair is not in the 30 sampled leaves, so the literal sampled sentence is not contradicted.
Repair: the auditor's M2 text. Sufficient because the validation is used in no proof.

M3 (lines 1299-1303 and the subsection title) claims more than was proved.
Re-derivation. "One band" holds for each j separately, and lambda==r puts both A'_j in row r. "Distinct columns" gives only: f1+f2>D implies k1=k2. thm:samecell proves only that f1+f2>D is impossible, and the certificate skips boxes with f1^max+f2^max<=D.
So configurations with k1=k2 and f1+f2<=D are untouched. Read as an inequality, the second alternative is compatible with f1+f2<=D.
No counterexample was found. Four exact trials and a labelled 83-pair grid in cells (0,0), (0,1), (1,1) give m*>0.033. The sentence is UNPROVED, not refuted.
Repair: the auditor's M3 text (title "The branch f1+f2>D is empty", plus the caveat). Sufficient because cor:samecell, sec:complement and STATUS need only f1+f2<=D.

New lemma (PROVED): lem:pinnedcols needs only k1=k2=k, not f1+f2>D. Let T_j=(A_j∩C_k)-ks and T=hull of the T_j.
- A generic a in some T_j has kappa(a)=k.
- A generic a>inf T has a generic a' in (inf T,a) inside the T_j that attains the infimum, so kappa(a)>=k>k', and cor:pin applies.
- A generic a<=inf T with inf T>d gives a+k's<=min_j(x_j-f_j/2)-s<x_i-w_i/2, because w_i-f_i<=gamma<2s.
- Density finishes the argument; k'>k is symmetric.
lem:corner follows as well. So SC1's individual conditions hold on the whole same-cell case, and extending the certificate to f1+f2<=D is well posed. That extension is new work.

M6: the statement of thm:fivechain omits the chain property used at line 890. Its proof (lines 797-800) proves the chain and applies lem:chain in coordinate order. Repair: the auditor's M6 clause, which is exactly what the proof establishes.

M7: the bounds come from inside the proof of lem:chain: p2>=(w1+1/w1)/2+b2/2>=1+b_min/2, and so on; p4<=L0-1-b_min/2, and so on. The auditor's text is correct.

M9: the proof of lem:corner has gaps; the lemma is valid.
Gaps:
- (i) The chord at u=X lies at abscissa (k+1)s+d, which is not in the open band C_{k+1}; "contains all the others" does not show that it avoids B.
- (ii) "Chords at small u" lie beyond C_{k+1} when X>s-d, so they are unconstrained.
- (iii) t=0 is omitted.
Fix:
- For u in U'=(max(0,X-(s-d)),X), the open chords (y_R-u tan t, y_R+u cot t) lie in C_{k+1} and avoid B.
- They are nested, with union (y_R-X tan t, y_R+X cot t). This union is connected, lies in [0,L0], avoids B, and so lies in one window [m,m+gamma].
- y_R lies in all of these chords and in (r+gamma,r+2) (checked: (r+1)s+d-1-(r+gamma)=(3-r)(1-s)>0 and (r+1)s+d<r+2), so m=r+1.
- The rest re-derives correctly, down to w(d-2+2s)>=1 against 2*7071^2<10^8.
- At t=0, X<=(w-f)/2=0.
- X<=gamma sin t cos t uses the standing assumption A_j within [ks,(k+1)s+d], which the lemma should cite.
Repair: the auditor's M9 text plus that citation.

M11: |n(th_o)-n(th_o^c)|<=|th_o-th_o^c|<=eps_o, so eps n.(a1-a2)<=eps n^c.(a1-a2)+eps_o D_g. W is sqrt2-Lipschitz and sqrt2/2<3/4. Repair: define eps_n=eps_owner, which matches the code. Any larger bound is also sound.

M12 (own Machin/Taylor enclosures, outward rounding):
- 1/64 rad lies in (0.8952465, 0.8952466) deg, so "=0.89525" is a round-up. The safe lower rounding is 0.89524.
- c0=(2L0-4-sqrt2)/4 lies in (0.9842466094, 0.9842466095), so "0.98424661..." is a round-up.
- Addition: 0.8958548<delta*<0.8958549 deg, so "i.e. delta<0.8958548" (line 1083) is stronger than forced. Write "delta<delta*". This only affects remarks.

Other checks (check_constants.py: 49 checks, 0 FAIL):
- FC1 7.45: bound >=4.675658464 (the certified value 4.67565846499 means 4.675658465 would be a round-up); margin >=5.8e-5; at 7.46 the bound is below L0.
- FF1 (C1)-(C3) with sigma>=b_min hold at (1/64 rad, 8.031), (1/2 deg, 8.141) and (0, 8.289); the method fails at the next printed digit; the window at 8 deg is 1.08e-3.
- Safe roundings: w(13.8259)<1.21<w(13.826), w(2.40)<1.041, w(18.19)<1.2622.
- All exact identities hold.
- M8: the theorem at b* covers every b<=b*.
- M4: the auditor's complement is exactly right given M1, FC1, FF1 and SC1. State class (b)'s refinements precisely: "no tilt in (1/2 deg, 1/64 rad]" and "other fourteen axis-parallel".
- M5: own replay gives chord sum 511433/400000>gamma at y=59/20 in C2; the pair is contained and disjoint.
- E1 control: 7 tilts >1/64 (36.624, 39.805x6), so class (c); five-chain cost 4.13<=L. E1 is not excluded.

Replay (in resolve/ff1-manuscript-audit-f0, PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3):
- check_constants.py: DONE 49 checks, 0 FAIL
- certify_m1_m3.py: DONE 10 checks, 0 FAIL
- check_pair_witness.py, e1_control.py
- scan_discovery.py and scan_samecell_le_D.py are labelled DISCOVERY/HEURISTIC.

Remaining gap: master must apply M1-M3, M6, M9, M11 and M12 with the additions above. G is unresolved.
