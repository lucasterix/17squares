# Brief: notch-consumer (A-20260924-017 item 5: ONE forced-rectangle application, only after the notch audit)

Read the notch audit first: `teams/team-a/runs/20260924-20/notch-audit/`. If it does not validate the NOTCH theorem
(and, where relevant, the gap budget), stop, and report exactly which premise is missing.

Existing consumer: `teams/team-a/runs/20260924-18/consumer-design-v2/` and
`teams/team-a/runs/20260924-16/consumer-design/`, for si12 (0102,0102;-,-) on the unresolved box I_7 x I_8. Its
proved forced rectangles are the 28 XR rectangles (Lemma XR, which a non-author checked SOUND; candidate). Its
typing boxes come from the accepted C14-FOUND.

Task:
- Decide whether the EXISTING consumer already has two JUSTIFIED forced rectangles (XR rectangles, or container
  walls) that satisfy the NOTCH hypotheses UNIFORMLY over one genuinely unresolved box, meaning I_7 x I_8 or a named
  sub-box of it with all centres in its typing boxes.
- Return EITHER a concrete necessary inequality, with its full input provenance and an exact check that it rejects
  or trims a named region, OR the precise failed premise.
- Do NOT start XR1B-78, do NOT enlarge the strip pilot, and do NOT invent universal anchors.
- Exact small checks only. No campaign.

Controls:
- the nine si20 actual packings (where applicable);
- INNERWIT78 and S1J-WIT78, reporting what the inequality does to them;
- E1 lies outside C14.

Include a relevance section. At most 2 processes. Bounds: 461300/99853 < s_17 <= U.

## MANDATORY master guards (queue revisions 25-26, added by the spawner before this worker started)

Read `research/master/centre-stars-followup-20260924/TEAM_A_NEXT.md` (main e59d37e) and
`research/master/s1j-admission-20260924/TEAM_A_NEXT.md` (main 7779d0f).

- **A25 raw-XR size obstruction (exact, by master).** Every raw XR rectangle, and each same-owner convex hull of XR
  rectangles, has bounding-box sides <= 811/2500. The NOTCH theorem needs sides >= sqrt(2)/2, so the raw XR bodies
  CANNOT feed NOTCH. Do not test NOTCH on them.
- **A26 S1J cores.** S1J-78 is now master-admitted, but only in its radius-1/1000 neighbourhood of INNERWIT78.
  - Its pinned A/C cores do have sides > 3/4, but their horizontal and vertical projections are disjoint. So they do
    NOT supply the common-edge premise.
  - That neighbourhood is already excluded, so a repeated exclusion there is NOT added coverage.
- **What a meaningful consumer needs:**
  - a genuinely UNRESOLVED named domain;
  - PROVED large rectangles, for example from proved centre-box widths <= 937/4000 with the side-s core, which give
    fixed sides >= 3/4;
  - the common-edge premise, with the width preserved under common-edge truncation.
- **If only raw XR rectangles or the S1J cores are available,** report the precise failed premise and STOP. No search,
  no contraction campaign, no radius maximisation. Do not duplicate the master's size check; cite it.
- **Tilt guard:** in any control code, use a proved angular check, not the insufficient implication from |m| <= 1/127.
