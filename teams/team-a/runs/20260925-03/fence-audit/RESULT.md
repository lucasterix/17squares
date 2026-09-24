<!-- Materialized by the Team A spawner from the worker's structured final output (wf_52560607-fbe). -->

# Result: fence-audit (non-author audit of the master's FULL-COLUMN-FENCE)

Overall: **SOUND as a proof ingredient: no load-bearing objection; editorial repairs O1-O3 and optional R5. Full report text (REPORT.txt, written because the .md write was refused):

fence-audit: non-author analytic audit of FULL-COLUMN-FENCE (A-20260925-019 rev 1).

HEAD: pinned master commit 7228c84 (queue revision 29). Object: research/master/full-column-fence-20260925/ (TeX sha256 4c63c367...). I read the producer's check.py but did not import or run it. Bounds are unchanged: 461300/99853 < s_17 <= U. E1 optimality is not assumed.

Dependency status from claims.json at 7228c84: FULL-COLUMN-FENCE mast**

## Relevance (spawner, per control/RESULT_REVIEW.md; master assigns the final category)

- **Validity stage:** non-author analytic audit of the master candidate FULL-COLUMN-FENCE delivered.
  - SOUND as a proof ingredient, with no load-bearing objection. There are editorial repairs O1-O3 and an optional proved strengthening R5 (no non-owner centre lies on a full line).
  - Two corrections to the producer's material: its one-centre control attains the bound only with s = 1, and the auditor's control 3 attains it at s = 3937/4000 (O2). The registry's NOTCH dependency is unnecessary, because the proof is self-contained (O3).
- **Scope (confirmed):** at least one full line exists at every generic phase for A >= 13 (two for A = 14). A = 10 forces nothing, so there is no extrapolation to k = 7 / E1. The eleven-square paragraph makes no optimality claim.
- **Overlap:** it uses the same phase probe as C13-PIN17. Lemma 2's cost bound is identical to NOTCH's gap-budget derivation.
- **Gain against the ACCEPTED scopes:** none. It is a reusable structural ingredient and excludes nothing.
- **Proposed decision:** admit it after O1-O3. No campaign.

## Verdicts

- **(1) Lemma 1: two-incircle uniqueness for one gap g<=1**: SOUND. Corner distances give y_i in [Y_-+r_i, Y_+-r_i], so |dy|<=g-Q and Q<=g. d_1-d_2 < 1/2-d_2 <= r_2 <= Q, so dist^2 < Q^2+(1-Q)^2 < 1. g<=1 is used only through (g-Q)^2<=(1-Q)^2. The statement should name the gap endpoints as rectangle corners (O1). Repair: O1 editorial
- **Lemma 2: cost g >= sqrt2-2d > sqrt2-1**: SOUND. The chord through the interior point (X,y) lies in [-b,a]. The triangular-cap endpoints (1/2-ds)/c and (dc-1/2)/s were re-derived. The plateau case gives chord length 1/max(c,s) >= 1. Then 2d >= w-g(w^2-1) is concave in w, so g >= sqrt2-2d. This is identical to the cost derivation in NOTCH's collective gap budget theorem.
- **(2) End gaps added to the strip count; inequality (1); capacity 2, or 1 when B<=2sqrt2-2**: SOUND. A centre in a closed rectangle range is excluded by incircle openness. An occupied end gap has E>1/2, only one end can be occupied, and two centres in one end gap would be less than sqrt2/2 apart. The occupied gaps are disjoint with strict lower bounds, giving (1). 3(sqrt2-1)>1 and 1/2>sqrt2-1 are checked exactly.
- **(3) A-q(q-1) full columns and proved availability for A>=13**: SOUND. Each core index lies in 0..q-1. Distinct cells follow from the disjoint open cores, so A <= q(q-1)+F. There is at least one full line at every generic phase for A>=13 and at least two for A=14. A=10 forces nothing. The 15/16 clauses are vacuous at L<=V by F15 (accepted-master-audited). This is the same phase probe as C13-PIN17.
- **(4) Positive surviving widths after truncation at the actual line**: SOUND. u < X < u+s, so the width is positive on both sides. The rectangle interior lies inside the owner's interior, so every non-owner avoids it. B = d < s <= 1.
- **Closed contacts, strict strip boundaries, excluded owners, no tilt restriction**: SOUND. Only open incircles and corner neighbourhoods are used. A centre exactly at X+1/2 is not counted. Only the q owners of the line are excluded. Lemma 2 covers all frames. Optional R5 (proved): no non-owner centre lies on the line itself. Repair: R5 optional strengthening
- **Corollary constants and eleven-square paragraph**: SOUND. Checked exactly: d=3693/5000 < 2sqrt2-2 and 1-s(1+eps)=19/51200. For eleven squares: d11=3789/4000 and capacity two. The eleven-square text makes no claim about the optimal value or about existence.
- **Producer five-square controls, rechecked with my own code**: REPAIRABLE. Both are exact packings, with minimum margins 21/16900 and 0. The two-centre control attains t=2. The one-centre control attains t=1 only with s=1; at s=3937/4000 it gives 0 counted centres. My control 3 attains t=1 at the corollary parameters. Repair: O2: add control 3 or restate the scope of the producer's one-centre control

## Report

This is a non-author audit of FULL-COLUMN-FENCE at master 7228c84. Dependency statuses come only from control/claims.json at 7228c84: FULL-COLUMN-FENCE master-proof-audit-pending; NOTCH, C13-PIN17, S2, F15 and EXT461 accepted-master-audited; C13-T135 candidate-master-integration-pending. S1 has no registry id; it sits inside the NOTCH record. I read check.py but did not run or import it.

I re-derived all four load-bearing points and found no load-bearing objection:
1. Lemma 1: the two corner-distance bounds plus |dx| < Q give distance squared < 1 - 2Q(1-Q) < 1.
2. The end gaps are correctly added to the strip count: an occupied end gap has E > 1/2, two centres cannot share one, and inequality (1) holds exactly.
3. The generic phase-lattice probe gives A <= q(q-1) + F, so F >= 1 for A >= 13 at every generic phase. A = 10 forces nothing.
4. Truncated widths are positive. The rectangle interiors lie inside the owners, so every other square avoids them with no tilt restriction.

Contacts, the open strip boundaries and the exclusion of exactly the q owners are all handled correctly.

There are three editorial repairs:
- O1: Lemma 1 should state that the two gap endpoints are rectangle corners.
- O2: the producer's one-centre control attains the bound only with s = 1. My exact control 3 attains it at the corollary's s = 3937/4000.
- O3: the registry lists a NOTCH dependency, but the proof is self-contained.

One optional strengthening (R5) is proved: no non-owner centre lies on a full line. My exact controls reproduce the producer's controls, and the E1 negative control at V (A = 10) is consistent with the fence. The fence excludes nothing.

Replay (bash, from the fence-audit directory): /opt/homebrew/bin/python3 fence_audit_check.py <(/Library/Developer/CommandLineTools/usr/bin/git show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json). Expected last line: PASS.

The full report text is in REPORT.txt, reproduced in the overall field. The .md write was refused, so I used .txt.

SOUND as a proof ingredient: no load-bearing objection; editorial repairs O1-O3 and optional R5. Full report text (REPORT.txt, written because the .md write was refused):

fence-audit: non-author analytic audit of FULL-COLUMN-FENCE (A-20260925-019 rev 1).

HEAD: pinned master commit 7228c84 (queue revision 29). Object: research/master/full-column-fence-20260925/ (TeX sha256 4c63c367...). I read the producer's check.py but did not import or run it. Bounds are unchanged: 461300/99853 < s_17 <= U. E1 optimality is not assumed.

Dependency status from claims.json at 7228c84: FULL-COLUMN-FENCE master-proof-audit-pending. NOTCH, C13-PIN17, S2, F15 and EXT461 are accepted-master-audited. MULTI-NOTCH is master-proof-audit-pending. C13-T135 is candidate-master-integration-pending. S1 has no registry id; it is the auditor's strengthening inside the NOTCH record. The fence proof is self-contained.

Verdicts:
- Lemma 1: SOUND.
- Lemma 2: SOUND.
- End gaps, inequality (1) and capacity 2/1: SOUND.
- A-q(q-1) full columns, with availability for A>=13: SOUND. A=10 forces nothing. The 15/16 clauses are vacuous at L<=V by F15.
- Truncation widths: SOUND.
- Contacts, strict boundaries, owners and tilt freedom: SOUND.
- Corollary and eleven-square paragraph: SOUND. The latter makes no optimality claim.
- Producer controls: exact packings, but the one-centre control attains the bound only with s=1 (O2).

Derivations:
- Lemma 1: the corner distances give |dy| <= g-Q and |dx| < Q, so dist^2 < 1-2Q(1-Q) < 1.
- Lemma 2: the chord lies in [-b,a]. The triangular-cap endpoints (1/2-ds)/c and (dc-1/2)/s give 2d >= w-g(w^2-1), which is concave in w, so g >= sqrt2-2d. This is the same derivation as NOTCH's collective gap budget.
- Strip theorem: a centre in a closed range meets the rectangle. An occupied end gap has E > 1/2, only one end can be occupied, and a shared end gap forces distance below sqrt2/2. Summing the strict costs gives (1).
- Columns: each index lies in 0..q-1 and the cells are distinct, so A <= q(q-1)+F.
- Truncation: the width is positive, the rectangle interior lies inside the owner, and B = d < 1.

Objections:
- O1: Lemma 1 should state that the gap endpoints are rectangle corners.
- O2: my own control 3 attains one centre at s=3937/4000. Owners are at x=1/2 and y = 1/2, 3/2, V-3/2, V-1/2. The fifth square has frame (119/169,120/169) at (29/20, V/2). The minimum margin is 0, and phase 97/100 gives t=1.
- O3: the registry dependency on NOTCH is really an overlap.
- R5 (proved): no non-owner centre lies on a full line, so the half-open strips [X, X+1/2) and (X-1/2, X] carry the same bound.

Controls (Fraction arithmetic, independent support-function SAT):
- Two-centre control: minimum margin 21/16900, t=2, B=22/25.
- Producer one-centre control: t=1 at s=1, 0 counted at project s.
- Control 3: t=1.
- 16-square grid: 4 full columns and 4 full rows.
- E1 exact at V: A=10. Each of 96 sampled phases has one full column and one full row, with at most 1 counted centre. The fence excludes nothing.
- Replay: python3 fence_audit_check.py <(git show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json). Expected last line: PASS.

Overlap:
- With NOTCH: the fence adds single-gap uniqueness up to g<=1, the end gaps, and full-column availability for A>=13. The hypotheses of the two results are otherwise incomparable. At project parameters the fence strictly extends NOTCH's conclusion to the full height.
- With C13-PIN17: the phase-lattice probe is identical. What is new is pairing a full column with the strip bound.
- C14-FOUND and C13-T135 were not compared.

Remaining gap: this is a necessary constraint. It needs a consumer, and A=10/k=7 is not reached.

Relevance:
- Validity stage: independently audited candidate, not master accepted.
- Exact gain against accepted scopes: no excluded domain and no bound change.
- Proposed decision: admit it as a proof ingredient after master inspection, with O1-O3. Hand over to fence-apply. No campaign.
