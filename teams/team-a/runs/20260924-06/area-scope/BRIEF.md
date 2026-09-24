# Brief: area-scope (queue A-20260924-012 revision 1, part 2: is a further area/zone round justified?)

Master (research/master/status-review-20260924-r10/REPORT.md at 8425ba2): the ZB band-weight mechanism cannot
handle an arbitrarily tilted exceptional square by more weight tuning alone, because a 45-degree square can miss the
entire band support (m_W(45) = 0; WITNESS-R45 in xaudit-rd-zone-2). Any further area-zone round must
- name an UNCOVERED MIXED-ANGLE PROFILE (a downward-closed domain of sorted tilts, not in the union of CM9, the 60 ZB
  profiles, H16-R3 and F15), and
- bring NEW INFORMATION addressing the band-support obstruction.
Tiny threshold improvements (for example, all-k 9.5 -> 10 deg) are explicitly not wanted.

Task: a bounded scoping study. It is exact where it claims anything; discovery floats must be labelled.
1. Map the uncovered complement in sorted-tilt space near the frontier: what the accepted results (CM9, H16-R3,
   F15) plus the ZB candidates leave open. Use coverage-map-v3 (`teams/team-a/runs/20260923-04/coverage-map-v3/`) and
   spec_ZB.json. Identify the mixed-angle profiles that matter, meaning those with one or a few large tilts (up to 45
   deg) and the rest moderate. E1 (tilts 39.805 x6, 36.624, 10 near 0) must remain outside every exclusion.
2. For the obstruction: find candidate mechanisms that give a 45-degree (or large-tilt) square a positive
   contribution. Examples:
   - a second weight family supported where band weights vanish;
   - coupling the exceptional square's actual footprint with the container boundary;
   - pairing with the known structural results (H16W three widths > 21/20, T12-RC).
   For each candidate, prove or refute (exactly) its key inequality on a small named test profile.
3. Deliver ONE of these:
   (a) a named target profile, a mechanism with an exact proof-of-concept inequality, and an exact scope and cost
       estimate for a full round; or
   (b) "no further round justified", with the exact obstruction (for example an explicit tilt configuration, or an
       exact feasible point of the relaxation, showing the mechanism cannot exclude the named profile).
At most 2 compute processes; no long certificate campaigns in this study.
