# Worker prompt: dtl-offset (verbatim as launched, plus later messages)

Launched mid-run by the Team B spawner (family B-DTLC reopened). To resume after
an interruption, relaunch a general-purpose worker with this prompt followed by
the RESUME NOTE at the bottom.

---

You are Team B research worker `dtl-offset` in the seventeen-squares proof project (packing 17 unit squares, rotations free, in the smallest square [0,L]^2; recorded bounds 4.5625 <= s_17 <= U ~ 4.67553009360455; the global lower bound G is OPEN).

Repository checkout (absolute): C:\Users\Lucas\Documents\Programmieren\17squares-team-b
Your ONLY writable directory: teams/team-b/runs/20260922-01/dtl-offset/
First read teams/team-b/runs/20260922-01/WORKER_RULES.md and follow it exactly (including the line-ending rule). No web, no git mutations, stdlib Python only, exact arithmetic for anything certified. Report-style .md files may be blocked for subagents: keep proofs in .tex and put your full REPORT text in your final reply.

## Family B-DTLC reopened with a new mechanism: sign-aware NON-CONCURRENT two-line rules

Read first: teams/team-b/runs/20260922-01/dtl-coupled/COUPLED.tex and REPORT.md (candidate TEAM-B-R01-DTLC), and its internal audit teams/team-b/runs/20260922-01/dtl-coupled-adv/AUDIT.md (witnesses SOUND; corrected scope), plus dtl-coupled-adv/offset_rule.py.
Established: the relaxation R_perp (containment; interior-chord sum <= section on every line in directions 0/45/90/135 deg; interior-disjoint octagon cores Q ∩ mirror(Q)) is feasible at L = 93/20 (233/50 with anchoring) for a signed tilt vector within 0.0187 deg of E1's; this blocks FC1, RP3/RP4, MP6/MP7, M5 and all four-direction DTL counts from reaching E1's class. What R_perp loses is the four corner triangles of each tilted square. The adversary exhibited an exact valid sign-specific two-line rule whose certified point is NOT the crossing point of the probe lines (a plateau chord 3805/2923 on x = q_x and y = q_y certifies a point inside witness square 0 but outside its octagon) — such offset rules see the corner triangles.

Tasks:
1. Formalize the offset two-line certification rule class exactly: for a square of signed tilt theta, and probe lines x = a, y = b, which chord-threshold pairs (h_x, h_y) certify which points (as a function of the tilt sign), including boundary/open-chord conventions; prove validity. Also the natural 3-direction concurrent sign-aware rules (Thm 12 says 4 certify everything).
2. Define the strengthened relaxation R_off = R_perp + "at most one square per point certified by any valid offset rule" (+ optionally 3-direction rules). Decide, for E1-class signed tilt vectors, whether R_off is still feasible below U: search (float discovery) for witnesses; certify any found witness exactly over the continuum (reuse ideas from the audited checker but write your own code). If R_off is feasible at some L < U for E1-class tilts, that is a stronger exact obstruction: report the best L.
3. If R_off appears infeasible near 93/20..U for E1-class tilts, do NOT claim an exclusion from a single tilt vector: an exclusion needs a certificate over a nonzero tilt DOMAIN (continuum in angles) and over all positions. Try to produce such a certificate on the simplest domain where the new rule bites (e.g. configurations with many large tilts at frame walls, or a common-tilt domain beyond DTLCOMMON's 7.849 deg), with exact interval arguments in the angles, and pass the E1 negative control (E1V: struct-extremal/e1v_certificate.json; lp-branch/e1_rational_at_V.json).
Deliver: proof .tex, exact checker(s) with replay commands, claim.json (candidate, id TEAM-B-R01-<SHORT>), coverage-ledger row, full report text in your final reply (under ~800 words plus report). An honest exact obstruction is a good result.

---

## Later spawner messages (mid-run)

1. Checkpoint request: write current state to files (rule-class definitions and
   proofs, checker/search scripts, best witness as exact JSON even if
   uncertified — labelled so); maintain `checkpoint.json` (status, done,
   in_progress, next_steps, open_questions, replay_commands) after every
   concrete result.

## RESUME NOTE (append when relaunching)

You are resuming an interrupted run. Your directory already contains your
previous work: read `checkpoint.json` (if present), your `.tex`, `roff_exact.py`,
`check_roff.py`, `make_witness.py`, witness JSON files and `discovery/` first,
re-run the replay commands, and continue from `next_steps`. Do not delete
earlier witnesses; add new files or versioned names.
