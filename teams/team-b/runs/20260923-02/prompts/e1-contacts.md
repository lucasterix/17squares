# Worker prompt: e1-contacts (neutral reconciliation of E1's contact inventories)

Queue task B-20260922-002 revision 3, deliverable "Reconciled exact contact list
and definitions". Launched by the Team B spawner on 2026-09-23. The worker is the
author of NEITHER inventory. To resume, relaunch with this text plus the RESUME
NOTE.

---

You are Team B worker `e1-contacts`. Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-02\e1-contacts\ . Read teams/team-b/runs/20260923-01/WORKER_RULES.md and teams/team-b/runs/20260923-02/WORKER_RULES_ADDENDUM.md. No git mutations; stdlib Python (Fraction / Decimal with explicit precision and proved error bounds); newline='\n'; checkpoint.json; <= 1 process. Report text in the final reply if .md writes are blocked.

Two inventories disagree: the labelled E1-local report (teams/team-b/runs/20260923-01/cons-e1local/REPORT.md and e1_contacts.py: "22 touching square pairs, 29 wall vertices", smallest non-tight pair gap 0.02316 for squares 4,5, tightness threshold gap < 1e-40 on the 60-digit data) and the RTI work in progress (teams/team-b/runs/20260923-01/rti/, see its checkpoint.json, logs and scripts: "24 exact pairs"). The master requires, before any proof shares an active set: square indexing, whether "contact" means closed intersection or a stressed constraint, all zero multipliers, and the actual exact pair list (research/master/state-review-20260923/TEAM_B_NEXT.md item 4).

Tasks:
1. Data: archive/legacy_workspace/candidate_data.json (60 digits, E1 at U; not exactly admissible), and every exact version available in the repo (e.g. teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json (E1R), struct-extremal/e1v_certificate.json (E1V), TI's exact flexed copies under teams/team-b/runs/20260923-01/void-couple/, any K-exact/algebraic data under archive/legacy_workspace/, e.g. root_exact3.py). Fix ONE canonical square indexing (state it: order in candidate_data.json, 0-based) and give the mapping to the indexing used by cons-e1local and by rti.
2. Definitions, each computed exactly or with a rigorous enclosure: (C1) closed-contact pairs: separating gap = 0 for the algebraic E1 at U (decide via enclosure width << smallest nonzero gap, and state the enclosure); (C2) near-contacts: 0 < gap < 1e-3 (list with gaps); (C3) wall contacts (vertex on a wall) by square and wall; (C4) for each closed contact, which separating faces/directions are active (pairs with more than one active separating face, e.g. the 7 "ambiguous" contacts of cons-e1local); (C5) stressed constraints: which contacts carry a positive multiplier in an equilibrium stress certifying first-order optimality, which carry zero multiplier in every such stress (if computable exactly/rigorously: say how; if only numerically, label it), and whether the stress is unique. Distinguish flexed copies (e.g. square 13 slid to touch 9) from E1 itself.
3. Reconcile: explain EXACTLY why one count is 22 and the other 24 (e.g. a flex that closes additional contacts, different data (E1 vs E1V vs flexed), wall contacts counted as pairs, 1-based vs 0-based indexing, threshold choices). Produce `E1_CONTACTS.json` (canonical indexing; per pair: indices, gap enclosure, active faces, class C1/C2, multiplier status, which inventory includes it) and a replay script `e1_contacts_exact.py` printing a PASS line.
4. Negative controls: the enclosures must separate every C1 pair from every nonzero gap; E1R/E1V at V must show all gaps > 0 (inflated) — state the gap values.
Final reply (under ~500 words) plus the full report text: the canonical list, the exact reason for 22 vs 24, definitions, replay command and output, and what a checker should attack first.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json and your files first, continue from next_steps.
