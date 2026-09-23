<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_b9dfe0c3-85a). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — xaudit:joint-x-decide

## Summary

Non-author adversary audit of joint-x-decide (family A-JX). The harness refused my REPORT.md write, so this object is the report; the spawner may materialize it. No producer code was imported or run. All five statements are SOUND. I found no load-bearing objection. The audit applies to the untracked producer files at HEAD f7a2bc1, with SHA-256 values in ax_cert_hashes.json.

Own kernel ax_verify.py re-derives every row from geometry. It checks tree completeness and active rows, rejects wall-side splits and foreign statuses, and checks coverage by fine-grid marking (not the producer's quadtree), with mirror images for the symmetric classes.
- X-mode: 36/36 classes; 20,716 Farkas leaf pairs plus 128 empty-box leaves; 755,924 Farkas leaves.
- Scale s': 756,004 Farkas leaves.
- R-mode: 60,230 plus 128 empty-box leaf pairs; 920 SC1 leaves; 2,494,612 Farkas leaves.
All counts equal the producer's.

Other checks:
- ax_tamper.py: my verifier rejects all 12 manipulations.
- ax_rowtest.py, 3000 random exact configurations (1521 with a variable boundary b), 0 failures:
  - pw rows hold exactly when the exact chord lies in the window;
  - np/pe rows match the sign of the poke;
  - chord length = p/K, and p <= gamma*K < min(a,c);
  - psum rows are implied;
  - some SAT row holds exactly when the interiors are disjoint;
  - 100k interval-enclosure checks pass.
- ax_components.py: the component table (including Pin) and Prop G' checked against my own W3/W4 recursion on 2925 kappa step functions per scale (skips included): 0 failures.
- Cross-check with joint-lp-decide: the 230 R-mode open boxes of C1c r1 are exactly joint-lp-decide's 230 unresolved const11 boxes (up to swapping Q1 and Q2).

Minor notes, none load-bearing:
- N1: jx_verify.py silently accepts records with status 'sc1' or 'empty'. None exist; repair: accept only the statuses inf, outF and open.
- N2: X-mode leaves reach depth 3 at most (width MMAX/64), not depth 6.
- N3: the depth-9 refinement behind "SC1 genuinely used" is not in the deliverable, so I did not replay it. It is COMPUTED evidence, not a proof.

Remaining gap: packings with at least three tilts > 1/64 (E1 has seven), G, and Lean. Replay commands are given with each verdict below.

### TEAM-A-R02-JX — SOUND

Domain: L <= V (container enlarged to V), closed squares with disjoint interiors (contact allowed), at least 15 unsigned tilts <= 1/64, both F<=D and F>D.

Own re-derivation:
- W1-W5 hold. In W2 the normal (cos, sin) gives |dx| >= 1 - d/64; the other normal gives |dx| >= 64(1-d) > V.
- Typing is complete: an interior {kappa=k} gives |A_j| < h < f; boundary columns because (w+f)/2 >= 1 > s; k1 < k2 forces SW. So 9 types x 4 rows, and skips are harmless.
- The component table, including Pin (p = ks+b from W4(ii) on both adjacent pieces), is correct for every type.
- Rows are implied by any packing:
  - fat: A_j contains a point strictly inside the component and misses the abutting X4 parts.
  - side disjunction: a strict poke has p <= (w-f)/2 = gamma*K < min(a,c), so the chord at the line is bounded by the two edges at the extreme vertex. It is the limit of chords that lie in closed, separated windows on the abutting X4 lines. Otherwise np holds.
  - psum: when both pokes are strict, six disjoint chords give p1/K1 + p2/K2 <= gamma. A non-positive poke makes its own term <= 0, and fat bounds the other term.
  - SAT (8 options) and the container.
- Enclosures are safe: MMAX > sqrt2-1; w is unimodal (exact test m^2+2m <= 1); the mirror argument holds for the 32 same-component classes.

Replay: ax_verify.py ../joint-x-decide/certs --mode X gives 36 OK, 755,924 Farkas leaves, AX-VERIFY PASS.

The CONDITIONAL label on STRUCT is registry-correct. STRUCT is re-derived here, and JX-R reaches the same conclusion without it.

Repair / counterexample: No counterexample to any row or step found. Non-load-bearing repair N1: jx_verify.py should accept only the statuses inf, outF and open.

Evidence: teams/team-a/runs/20260923-01/xaudit-joint-x-decide/ax_verify.py, teams/team-a/runs/20260923-01/xaudit-joint-x-decide/ax_verify_X.json, teams/team-a/runs/20260923-01/xaudit-joint-x-decide/ax_rowtest.json, teams/team-a/runs/20260923-01/xaudit-joint-x-decide/ax_components.json, teams/team-a/runs/20260923-01/xaudit-joint-x-decide/ax_tamper.json

### TEAM-A-R02-JX-R — SOUND

The rows use only audited inputs:
- TKPG: cor:packing, lem:gaps, cor:pin.
- TA1: each A_j meets a single band, and A_j lies in [ks, (k+1)s+d].
- T1 and the boundary lemma.
- R-full neighbourhoods of each component end, with generic-phase limits: C_{k-1}; (ks+b, (k+1)s); (ks+d, ks+b); C_{k+1}; and rows C_{r-1}, C_{r+1}.

Replay: ax_verify.py ../joint-x-decide/certs_R --mode R --sc1 --procs 4 gives inf 60,230, empty 128, sc1 920, 2,494,612 Farkas leaves, PASS.

Every SC1 leaf has f1_lo + f2_lo > D exactly; there are 230 in each of C1c r1, C1c r2, C2c r1 and C2c r2. SC1 (thm:samecell) is inherited-audited and was re-audited SOUND in this run.

Independent cross-check: the open set of C1c r1 equals joint-lp-decide's unresolved const11 set, box for box. COMPUTED_RIGOROUS is correct, so STRUCT is not needed for the conclusion.

Repair / counterexample: N3: the depth-9 refinement file is not in the deliverable. The statement that refinement cannot avoid SC1 is heuristic, and the claim does not depend on it.

Evidence: teams/team-a/runs/20260923-01/xaudit-joint-x-decide/ax_verify_R.json, teams/team-a/runs/20260923-01/xaudit-joint-x-decide/ax_verify_R.log, teams/team-a/runs/20260923-01/joint-lp-decide/certs_patch/const11.summary.json

### JX-PROPG — SOUND

Own proof, conditional on W1-W4.

(a) If kappa(s^-) >= k, core k has index k-1 on the last piece. W4(ii) gives p < ks and p+s >= ks; W4(iii) gives p+s >= ks + iota + (k-1)delta_0. G_{k-1} = (P+_{k-1}, ks + iota + (k-1)delta_0) with P+_{k-1} < ks.

(b) Otherwise kappa <= k-1 everywhere. Core k has index k on the first piece, so p+s > ks+d and p <= ks + d - iota - (3-k)delta_0 = P+_k.

The two cases are exhaustive. Neither Corollary K nor STRUCT's case list is used.

ax_components.py (2925 kappa per scale, 7050 checks at each of s and s'): 0 failures.

Repair / counterexample: none

Evidence: teams/team-a/runs/20260923-01/xaudit-joint-x-decide/ax_components.py, teams/team-a/runs/20260923-01/xaudit-joint-x-decide/ax_components.json

### JX-SPRIME — SOUND

The typed class list is complete at s' under STRUCT:
- s' <= 1548095/1572864, and delta_0' = 27/6400 > 0.
- Prop G' makes every gap component of the complement of X4 at most d' - iota' < sqrt2 - gamma <= f long, and forbids A_j from meeting two bands.
- T1 holds because h' < f, and the boundary lemma because (w+f)/2 >= 1 > s'.

Replay: ax_verify.py ../joint-x-decide/certs_alt --mode X --scale 12303/12500 gives 20,716 + 128 leaf pairs, 756,004 Farkas leaves, PASS.

This is a second, STRUCT-conditional proof of the same exclusion. It is consistent with the untyped R-witness at s', which X kills by 5179048971/659181620000.

Repair / counterexample: none

Evidence: teams/team-a/runs/20260923-01/xaudit-joint-x-decide/ax_verify_alt.json

### JX-CONTROLS — SOUND

Reproduced exactly with my own code:
- |A cap X4|:
  - PAIR-WITNESS: 47563/6728000 for each square;
  - N1 (Q2): 306160099/38809000000;
  - s' witness (Q2): 5179048971/659181620000;
  - NCORE_r1 (Q1): 25519182071/2109381184000.
- |A' cap Y4| for PAIR-WITNESS: 122579/134560000.
- My R-mode rows accept the s' witness in its gap class (all rows and one option per disjunction), and reject PAIR-WITNESS (SW, r=3, b=(s+d)/2) only through psum:B.
- E1 (legacy file, and Team B's rational packing at 49d4f23): 10 near-axis squares, 7 not, 0 unclear, using tan(1/64) in [x - x^3/6, x/(1-x^2/2)]. E1 is outside the class, and nothing here excludes it.

Replay: ax_controls.py gives AX-CONTROLS PASS.

Repair / counterexample: none

Evidence: teams/team-a/runs/20260923-01/xaudit-joint-x-decide/ax_controls.py, teams/team-a/runs/20260923-01/xaudit-joint-x-decide/ax_controls.json

## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-joint-x-decide/ax_verify.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-joint-x-decide/ax_verify_X.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-joint-x-decide/ax_verify_X.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-joint-x-decide/ax_verify_alt.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-joint-x-decide/ax_verify_alt.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-joint-x-decide/ax_verify_R.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-joint-x-decide/ax_verify_R.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-joint-x-decide/ax_components.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-joint-x-decide/ax_components.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-joint-x-decide/ax_controls.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-joint-x-decide/ax_controls.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-joint-x-decide/ax_rowtest.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-joint-x-decide/ax_rowtest.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-joint-x-decide/ax_tamper.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-joint-x-decide/ax_tamper.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-joint-x-decide/ax_cert_hashes.json
