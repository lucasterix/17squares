<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_6460ae73-908). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Objection resolution — e1-exact-at-U finding 0

- resolution: **repair**
- severity_if_defect: cosmetic
- files: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/e1-exact-at-U-f0/REPORT.txt, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/e1-exact-at-U-f0/f0_check.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/e1-exact-at-U-f0/f0_check_output.txt, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/e1-exact-at-U-f0/f0_check_summary.json, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/e1-exact-at-U-f0/mutation_output.txt

## Derivation

OBJECTION f0 (e1-exact-at-U): wording and provenance of exact_certificate.txt, and the sympy dependency. RESOLUTION: repair, proved true. SEVERITY: cosmetic. E1's validity is unaffected.

Resolver: Team A run 20260923-01, resolve/e1-exact-at-U-f0. I did not write E1 or the audit, and I imported or ran nothing from the archive or from that worker.
Inputs, read-only at HEAD 479b329:
- certificates/exact_certificate.txt, sha256 aed253f9…, the copy claims.json cites
- legacy_workspace/exact_certificate.txt, sha256 f9944ade…
- SOLUTION.tex tab:squares
- candidate_data.json
Dependencies: only the PROBLEM.tex definitions and the E1 data. No RP3, RP4, MP6, MP7, STRUCT or RP4O1.

Convention: a pair is "in contact" if the closed squares meet. The archived root_exact2.py (lines 179-212, read as data) uses a different test. It takes the first weakly separating edge line in its search order and counts a pair when some vertex of the other square has margin 0 on that line.

1. "136 pairs, 24 with a contact" is FALSE for the geometric meaning. PROVED.
- By tab:squares: Q1 = [0,1]x[L-1,L], Q9 = [1,2]x[0,1], Q12 = [L-2,L-1]x[0,1], Q14 = [L-1,L]x[L-1,L].
- For (1,9) the chosen line is x = 1, and Q9's margins are [1,0,0,1]. But Q1 ∩ Q9 lies in {1} x ([L-1,L] ∩ [0,1]), which is empty when L > 2.
- For (12,14) the chosen line is x = L-1. The intersection lies in {L-1} x ([0,1] ∩ [L-1,L]), also empty.
- L = (t+1)(t+5)/(1+2t-t^2) >= (473/64)/(7/4) = 473/112 > 2 on all of [3/8,1/2]. So the gap is exactly L-2 > 0, and the K-sign is +1.
- The edge lines v- of sq1 and v+ of sq12 separate these pairs strictly, with margins >= L-2.

2. There are exactly 22 contacts.
- Lemma: if an edge line ell of Q_o weakly separates Q_o from Q_p, then Q_o ∩ Q_p = edge(Q_o) ∩ conv{zero-margin vertices of Q_p}. Proof: the intersection lies in ell. A convex combination of Q_p's vertices lies on ell only if every vertex with positive margin has weight 0.
- So the pair touches iff tau_min <= 1/2 and tau_max >= -1/2, where tau is the tangential coordinate along the edge.
- f0_check.py recomputes all 136 x 4 printed signs exactly in K = Q[t]/(P_t), and they all match. Of the pairs, 112 are strict and 24 have a zero margin.
- Of those 24, 22 touch: 9 edge-edge, 11 vertex-edge, and 2 corner-corner (6-9, 12-16). The two that do not touch are (1,9) and (12,14).
- A cross-check that uses no chosen line gives the same 22 pairs. Two squares are disjoint iff one of the 8 edge normals of the two squares strictly separates them.

3. Validity is unaffected. Weak separation plus convexity gives disjoint interiors. I recomputed containment (243 strict, 29 zero). The contact count is used nowhere, and SOLUTION.tex (V4) states none. E1 stays an actual packing at U < V; nothing here excludes it.

4. The two copies differ only in line 2.
- Both intervals isolate t0. [239/512,15/32] is (1/8)/2^6 wide and [479/1024,15/32] is (1/8)/2^7 wide, and the second is nested in the first.
- Each has P_t(a) < 0 < P_t(b) and Sturm count 1. The Sturm count on (3/8,1/2] is also 1.
- root_exact2.py always prints "after {n} bisections". The cited certificates/ copy lacks this, so it is not verbatim output of the archived script, and its origin is undocumented.

5. The sympy dependency is confirmed. root_exact2.py and root_exact3.py import sympy, and root_verify.py imports mpmath, flint and sympy; only exactsign.py is stdlib. The archived zero test also needs irreducibility, which was checked with sympy.

REPAIR. Master records an erratum as an annotation, not an edit, because archived evidence must not be rewritten:
"read: 136 pairs weakly separated; on the listed edge line 24 pairs have a vertex of the other square on the line; exactly 22 pairs are in contact (9 E, 11 V, 2 P); (1,9) and (12,14) are at distance L-2 > 0; both isolating intervals are valid; the certificates/ copy is not verbatim root_exact2.py output."
The same misstatement also appears in:
- archive/packing17_proof_7pc6f5x7/notes/ROUND_REPORT_20260920_1813.md, line 18
- the print strings in root_exact2.py, lines 206 and 212

Stdlib replay:
- f0_check.py is my own, standard library only. It replays every statement in the certificate file. It also checks 4.6755 < L < 4.6756 = V, P_L(L) = 0, and a P_L Sturm count of 1.
- It needs no irreducibility: every zero is an identity mod P_t, and every other sign comes from an exact interval-Horner enclosure.
- e1_exact_verify.py imports only stdlib (checked with grep). I did not run it or audit it beyond that.

REPLAY:
/opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/resolve/e1-exact-at-U-f0/f0_check.py
- Takes about 30 s and ends with "F0 CHECK: ALL ASSERTIONS PASS".
- Controls:
  - The transcription matches candidate_data.json to 1e-55.
  - Synthetic tests pass, including zero-margin non-contacts at gaps 1e-30 and 1.
  - Mutations fail as they should: moving sq9 by +1e-30 in x gives "pair (1,9) recomputed [1,1,1,1] != printed", and moving sq14 by -1e-30 in y fails the containment count.

REMAINING GAP: none for f0. G and the Lean work are untouched.
