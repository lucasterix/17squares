# C13 geometric foundation admitted; computational exclusion remains pending

Review **RR-20260924-055**, 24 September 2026.
Baseline main: `7779d0f26cb2f0a8c578b6d823f6617a53743751`.
All mathematical team inputs are pinned at
`07ea2cd881be8f42f1e3bce3b8b59029f5c4753e`.
The incoming push `184ba50862c6c36c9471bd9839639c3ebafd438d` is only
Team A's receipt of A25/A26; Team B remains a370306a.

## Result and decision

**Admit C13-PIN17:** the P3/FREE/PIN' corner assignment, site range and
distinctness, lower-angle cut and symmetric eight-sign-case reduction,
under exactly four unsigned tilts above 1/64 radian and all four at most
17 degrees, in a seventeen-square packing at L<=V.

Category: **Fortschritt in Aufgabe C13**, with **Absicherung** of a delivered
candidate foundation. Obligations O5, examination cards P0/P5/P8.
The proof is geometric and analytic; it does not rely on a search outcome.
The numerical margins were checked exactly, with a new simple rational
derivation avoiding tight trigonometric enclosures.

**C13-T135 remains an independently audited candidate.** Admitting the
necessary normal form and checking root input coverage does not prove that
the eight roots are empty. No whole new packing domain is excluded by this
checkpoint and no global bound changes:
`461300/99853 < s17 <= U`.

## Exact content

The thirteen near-axis squares contain disjoint concentric axis-parallel
cores of side s=3937/4000. At each generic phase of the s-lattice in the
phase rectangle (d,s)^2, thirteen of the sixteen container probe positions
are occupied by those cores. Thus the four exceptional squares together
contain at most three interior lattice points. At least one exceptional
square has none, at each phase.

For a square of unsigned tilt t<=17 degrees its zero-count phase set is
an s-periodic union of closed squares parallel to it, with half-side
`r=(s(cos t+sin t)-1)/2`. These sets cover the closed phase rectangle.
For each exceptional square only one translate can meet that rectangle,
and it can contain at most one corner. Four sets covering four corners
therefore give a bijection. Their centres have the exact representation

`c_j = kappa_j + (s/2,s/2) + e_j + s(i_j,l_j)`,

where `e_j` belongs to the corresponding rotated free square,
`|e_j|_infinity <= r_j(cos t_j+sin t_j)`, and
`i_j,l_j in {-1,0,1,2,3}` with four distinct pairs.
Every exceptional tilt exceeds 0.9 degrees. Label by phase corner and
swap coordinates to make the (d,d)-square sign positive. Eight sign
choices remain in a symmetric common tilt interval.

The corners in this statement are **lattice-phase corners**, not container
corners or physical shared edges. The result does not supply NOTCH obstacles.
Exactly four exceptional squares is a premise; no k=7 claim follows.

## Evidence read and checked

- Original producer `c13-residual-2/C13_RESIDUAL2.txt`, especially token/core
  counting, P3, FREE, PIN/PIN', container and symmetry arguments.
- Original independent `xaudit-c13-residual-2/REPORT.txt` and
  `AUDIT_NOTES.txt`, including the complete independent FREE/PIN derivations.
- Extension `c13-t14/T14RC.txt` and its independent audit in
  `xaudit-c13-t14/REPORT.txt`, including the normalisation argument.
- The full `xa_tau.py` checker and the numerical-guard code `xa_facts.py`.
  The latter's printed pi bracket is not established merely by testing
  whether 355/113 lies between its endpoints. The new standalone presentation
  avoids that reliance entirely: pi<22/7 follows from a positive integral,
  and Taylor bounds at 3/10 radians give every required strict margin.
  This is an evidence clarification, not a refutation of the old constants.
- Exact root JSON inputs of all eight independently reported runs.
  The actual independent kernel files are hashed against their root records;
  the CORNERS mapping and roots function were inspected. Their **complete
  implementations have not been reviewed here**.

The full-English `C13_PIN17.tex` proves the scoped foundation from the square
geometry. It re-proves the required single-square core inclusion, so it
does not import the separate full C14 foundation. It has been compiled
offline with cached Tectonic resources. Its alternate elementary numerical
presentation is not counted as a new non-author audit; that audit is supplied
by the earlier independent FREE/PIN reviews, whose argument was checked by
the master. `check.py` records eleven positive rational margins and the
polynomial identity proving the pi bound.

## Bounded root reconciliation

The unchanged non-author `xa_tau.py` was freshly run on all eight archived
root files, not an empty argument list. It checks every one of the 32 slots:
the exact rational half-angle interval encloses [0.45,6.75] degrees,
and the initial offset box contains the required r*w bound.
`ROOT_ENCLOSURE_REPLAY.txt` ends in `XA_TAU PASS`.

The master checker additionally requires exactly eight roots indexed 0..7,
four slots per root, all four corners, positive first sign, every other
sign combination exactly once, common target/parameters, and the actual
source hashes of xc_cert.py and xc_trig.py. The summary node counts total
1,466,316. Those counts and CLOSED strings are **recorded outputs only**:
zero search nodes were recomputed in this checkpoint. The JSON files are
search summaries, not leaf-by-leaf proof certificates. This reconciliation
does not admit their closure outcomes.

## Next exact integration step

Retain all eight reconciled root inputs; do not repeat corner proofs or
root-endpoint checks on unchanged data. Next inspect the full independent
`xc/xc_cert.py` and `xc/xc_trig.py`, in particular the FOLD-HM count assembly,
strict inner membership, side attribution, inherited tuple deletions and
checkpoint termination. The FOLD/HM analytic arguments were read but are
not registered as a separately admitted full implementation here.
Then determine the required computational closure check from the pinned
independent run. A summary ledger alone is not that check.

This is master integration, not permission to rerun the producer, pursue
14 degrees, restart TLS, launch a new auditor, or repeat a many-hour search
without the separate code/closure review. Existing NOTCH and independent
Team B research continue. The received A26 guards were incorporated before
the conditional notch consumer started; no new mathematical result was
delivered in that receipt.

## German result card

**C13-PIN17 — Fortschritt in Aufgabe C13, jetzt geprüft.** Die geometrische
Begründung dafür, dass bei genau vier stärker gedrehten Quadraten bis 17°
acht Vorzeichenfälle genügen, ist aufgenommen. Auch die Eingabebereiche der
acht gemeldeten 13,5°-Läufe sind exakt abgeglichen. Noch offen bleibt die
vollständige Prüfung ihrer rechnerischen Schließung; der 13,5°-Ausschluss
wird daher noch nicht als bewiesen übernommen. Keine globale Schranke und
kein Bereich mit sieben stärker gedrehten Quadraten wurden verbessert.
