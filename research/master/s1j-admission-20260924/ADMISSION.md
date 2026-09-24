# S1J-78: admission of the uniform centre neighbourhood

24 September 2026. Review **RR-20260924-054**, following RR-053.
Baseline main: `e59d37e3368d4535d3f4a0f5a86939274300c345`.
Producer and non-author auditor: `94723286ba3a25b3191e72efb4a1744077ffd32b`,
`teams/team-a/runs/20260924-18/consumer-design-v2/` and
`teams/team-a/runs/20260924-18/consumer-design-v2-check/`.

## Decision and relevance

**S1J-78, including the radius-1/1000 neighbourhood, is master accepted.**
Category: **Teilbeweis**, with **Absicherung** as a secondary contribution.
This admits a previously delivered candidate; it is not a new global theorem
or a new team discovery on this heartbeat. It excludes the stated centre
neighbourhood under the si12 fixed-token hypotheses. No whole angle box,
hole pattern, or tilt-count class is closed. The unrestricted bounds remain
`461300/99853 < s17 <= U`.

The applicable obligation is **O4**, with P0/P2/P5 review. The C14 portion of
RR-053's combined record had only O6 attached; that label must not suggest
that the S1J exclusion covers the many-tilt complement. This review corrects
that scope classification without rewriting the frozen earlier report.

The new information compared with the accepted registry is admission of the
explicit uniform centre obstruction. The relation of its whole extended-angle
domain to the union of all accepted exclusions has not been completely
subtracted. In the original `I7 x I8` consumer it meets ATCBOX77 only on the
shared angle face. XR may exclude the neighbourhood too, but XR is a separate
unadmitted candidate. Do not claim a new whole angle box or a global coverage
percentage from this result.

## Exact admitted statement

Use the three near-axis centre boxes `F_A,F_B,F_C` printed in
`S1J_NEIGHBOURHOOD.tex`, corresponding to tokens `(0,2),(0,3),(1,3)`.
The exceptional centres lie within coordinate radius `1/1000` of
`z0=(2143266,3105171)/10^6` and `z1=(1408515,2392746)/10^6`.
Their unsigned tilts are respectively at least
`2 atan(492689/1280000)` and `2 atan(497689/1280000)`, up to pi/4;
all signs are allowed. Such five squares cannot have pairwise disjoint
interiors. In si12 at `L<=V` the admitted C14-FOUND fixed-index result
supplies the three near-axis boxes, so the conditional obstruction applies.
The third exceptional square is unused. Contacts remain allowed.

Dependencies: C14-FOUND for the application, the accepted ORIENTATION-PATH
pair-distance inequality, and the elementary inscribed-disk distance bound.
No XR, TE, typing-window, NOTCH or Q4 claim is a dependency.

## What the master checked

1. Read both complete producer and non-author reports; read the full
   independent `k_check.py` and `k_geom.py`, the author's hand-proof arithmetic,
   and the relevant accepted fixed-index derivation in MASTER_LEMMAS.tex.
2. Checked the analytic chain: orientation distance is a metric modulo pi/2;
   SAT gives the support-sum radius; the rational trigonometric lower bound
   has the correct sign; its lower-angle use covers every larger unsigned
   tilt. The near-axis boxes are closed necessary outer domains.
3. Checked the independent K7/K8 verifier. Its adaptive quarters cover each
   parent, including boundaries. It discards a cell only when its maximum
   possible squared distance is strictly below the required threshold.
   Hulls of the remaining cells enlarge, rather than shrink, the possible
   A/C centres. B is discarded only when it cannot have distance at least
   one to A or C. Every terminal B cell is discarded; a depth-limited
   survivor would instead return an inconclusive result.
4. Freshly ran the **unchanged** non-author checker in an isolated temporary
   shared clone with immutable archived inputs. It reports **58 PASS, 0 FAIL**,
   including K7 point exclusion and K8 uniform exclusion (16 B leaves).
   The terminal `K CHECK PASS`, explicit failure count and exit status were
   all checked. `INDEPENDENT_REPLAY.txt` and `AUDIT_REPLAY.json` preserve this
   new run; it is not a claimed byte comparison with an unavailable old log.
5. All present files agree with their submitted SHA256SUMS: 13 producer files
   and 9 auditor files. The manifests also name 15 and 9 files, respectively,
   not included in the Git archive (principally old output artifacts).
   This does not substitute for those missing bytes; admission uses the fresh
   reproduced checker and its complete archived input set, pinned in INPUTS.json.
6. Checked a control guard more strongly than the old script. Its condition
   `|m|<=1/127` alone does **not** imply `2 atan(|m|)<=1/64`.
   All nine actual retained controls satisfy the stronger `|m|<=1/128`,
   which does imply it. CONTROL_TILTS.json records this repair. The S1J
   rejection itself never uses the loose control guard and is unaffected.
7. Wrote a full-English standalone presentation of the same neighbourhood
   exclusion, with coarse rational pins and two concavity endpoint bounds.
   Its arithmetic was checked with a separate small Fraction script.
   This presentation is not counted as another non-author audit: the admission
   relies on the delivered independent analytic review and fresh K8 replay.
   LaTeX compiles offline with cached Tectonic resources.

The unchanged replay also evaluates unrelated model witnesses and controls.
Their passing status is not blanket admission of XR, TE, S1J-WIT78, STAGE78,
the proposed XR1B78 pilot, or the complete consumer implementation.
The radius-1/500 extension printed as information is not promoted here.
No optimizer, discovery search, large cover, or old accepted certificate
campaign was rerun.

## Consequence for the current notch application question

The elementary pins are
`A in [.5,.514] x [3.1834,3.199225]` and
`C in [1.476375,1.5917] x [4.1077,4.1756]`.
They really do make large common inner cores available; their coordinate
spans are smaller than the sufficient `937/4000` threshold in A25.
However the resulting rectangles are

- `R_A=[.021875,.992125] x [2.7071,3.675525]`;
- `R_C=[1.099575,1.9685] x [3.683475,4.599825]`.

Each side exceeds 3/4, but their horizontal projections are disjoint, and
so are their vertical projections. These two cores cannot be truncated into
rectangles with a common vertical edge in the existing frame, or after a
quarter turn. This exact input obstruction does not forbid every alternative
source of a notch. More fundamentally, this whole neighbourhood is already
excluded by S1J, so another exclusion of it is not added coverage.

**Decision:** close the original S1J admission step. Preserve the running
NOTCH auditor. Its follow-up consumer must use an actually unresolved domain
and prove both size and alignment from that domain's hypotheses. Do not run
XR1B78, restart a strip, repeat S1J, or launch centre contractions solely to
manufacture a premise. General availability of notch geometry remains open.

## Delivery state

The only newly observed team commit is A
`3bb40a3664c7873ae2f771a3415894d122ef889e`: receipt of **A24**, launch plan
for the non-author notch audit, and a conditional consumer brief. It is not
a mathematical result. **A25 is not yet confirmed received** at that commit.
B remains `a370306a4418ce1e31604e707b8e45576122a3d3`; no new B result.
No active worker or team checkout was altered.

## German result card

**S1J-78 — Teilbeweis, jetzt vom Master geprüft und aufgenommen.** Zwei
gedrehte Quadrate zwingen drei weitere Quadrate in unvereinbare Bereiche;
das gilt für eine ganze kleine Umgebung der beiden Mittelpunkte und alle
zugelassenen Winkelvorzeichen. Die unabhängige Prüfung besteht frisch mit
58 erfolgreichen Kontrollen. Das sichert einen konkreten beschränkten
Ausschluss, verbessert aber keine globale Schranke. Die gewonnenen großen
inneren Rechtecke liegen für den aktuellen Aussparungssatz falsch zueinander;
außerdem ist dieser Bereich nun bereits ausgeschlossen. Nächster Schritt:
den laufenden Aussparungsaudit abwarten und seine Anwendung auf einen wirklich
noch offenen Bereich prüfen, ohne eine neue Rechenkampagne zu starten.
