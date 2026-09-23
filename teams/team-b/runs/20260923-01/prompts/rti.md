# Worker prompt: rti — robust transversal integrality and the first-order question at E1 (B-STRUCT)

Launched by the Team B spawner on 2026-09-23 for queue task B-20260922-002 rev 2
(a concrete new mixed-angle lemma/certificate or an exact obstruction), from the
next-wave design workflow `wf_53b86e7f-0d5` (leverage-2; both judges:
launch-with-changes). To resume, relaunch with this text plus the RESUME NOTE.

---

You are Team B research worker `rti`. Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-01\rti\ . Read teams/team-b/runs/20260923-01/WORKER_RULES.md first (no web, no git mutations, stdlib Python, newline='\n', checkpoint.json, runs <= 20 min, <= 3 processes). Report .md writes may be blocked: full report text in the final reply.

Inputs (pinned): TEAM-B-R02-TRANSINT (TI) at producer commit `fdb7ade` (teams/team-b/runs/20260923-01/void-couple/TI.tex, check_ti.py, REPORT.md) and its internal adversary at `43c3251` (void-couple-adv/AUDIT.md, adv_kernel.py; repairs R1-R5, especially R3: do not assert 'TI-tight at E1' without exact computation; R4: keep the fault line at its unshifted admissible height; R5: whether first-order information suffices is itself the question). Lemma A (chord lemma) of TEAM-B-R02-H16-R3 at `370fcae` (h16/H16.tex; audited SOUND by both teams, master review pending): a square of width w has open chords of length >= 1 on a centred set of parallel lines of measure l(w) = 1 + w - w^2. E1 data: archive/legacy_workspace/candidate_data.json (60-digit, NOT exactly admissible at U — use rigorous enclosures or K-exact data), exact copies at V: teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json (E1R), struct-extremal/e1v_certificate.json (E1V), and TI's exact flexed copies.

Work, in this order:
1. RTI theorem (guaranteed deliverable): take a frame direction d and a family F whose orientations are within eps of the frame (state F, the cut hypothesis H, measurability). Using Lemma A with the width measured RELATIVE to the frame, prove: for every admissible packing, sum over X in F not in H of l(w_X) <= cap_d(L, H, P\F) = integral over the line family of sum over components sigma of floor|sigma|. Prove carefully that chords of distinct F-squares are disjoint, miss every closed non-F square and every admissible cut line, and that the measure of lines with chord >= 1 through X is >= l(w_X). Exact checker (Fractions) on E1V, E1R, >= 40 random mixed packings, and negative controls (a deliberately overlapping configuration must violate it).
2. Falsification scan: the 42 signed single-parameter motions of the seven tilted squares near E1 (flexed to TI-tightness: square 13 touching square 9), each combined with dL = -1e-5 and the 13/4 flex, computing vertical, horizontal and fault-line capacities exactly with your own kernel (you may compare with check_ti.py / adv_kernel.py at their pinned commits; do not import them into certificates). Keep the fault line at its unshifted admissible height (R4).
3. (B2) search: an exact family C(t), t in (0, t0], of seven actual pairwise interior-disjoint unit squares with L(t) < U and every capacity >= 10 (vertical; fault-line at EVERY admissible height; horizontal), proved over the whole interval — this would show TI/RTI cannot exclude any neighbourhood of E1 below U; name the missing datum (e.g. 2-D consistency of the axis family). A single witness only covers a finite radius: state that radius.
4. Only then (B1)/(C): the exact first-order LP and its dual on the flex quotient (one-sided derivatives of the tight capacities w.r.t. the 21 motion parameters of the seven squares and L; linearised admissibility among the seven and with the walls). (B1) may be claimed ONLY with rational eps, rho, eta and an exact certificate with remainder control over the whole rho-neighbourhood, including the flat 13/4 flex directions and the kinks; the fault-line hypothesis and the eps-tilt error are part of the domain; the no-fault-line case is stated as open. Otherwise deliver (C): the exact first-order record with the gap stated. First-order duals without domain constants are evidence, not coverage.
Do not touch or optimise the archived LOC radius. Negative control: nothing you claim may exclude E1 or its exact copies (check at L = V and U).

Deliverables: RTI.tex (compile in %TEMP%), exact checker(s), scan records, claim.json (id TEAM-B-R02-RTI, status candidate) only for proved statements, checkpoint.json. Final reply under ~600 words plus the full report text: exact statements and domains, which of (B1)/(B2)/(C) was reached, replay commands and outputs, the precise remaining gap, and what an adversary should attack first (at least: the RTI chord claim in the frame d for nearly common orientations; the cut-line hypothesis when F-squares are tilted).

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json and your files first, continue from next_steps.
