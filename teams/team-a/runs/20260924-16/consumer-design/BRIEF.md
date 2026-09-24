# Brief: consumer-design (A-20260924-015 revision 3: one named consumer versus the new master mechanism; DESIGN ONLY)

Master (main 5b7ff74, `research/master/spatial-structure-20260924/`: REPORT.md, TEAM_A_NEXT.md, ROTATION_ARCS.tex,
SHARED_ANGLE_ADMISSION.md, run_exact.py, replay_geometry.py, check_quartic.py).

New candidate results; Team B is auditing them, so do NOT audit them yourself:
- **ROTATION-ARC:** for a fixed centre and one fixed square obstacle, the feasible orientations form an arc.
- **SPATIAL-ELIM:** a planar near-graph with degree <= 8.
- **FREE-SQUARE-Q4:** existence of one extra square with free translation and rotation among fixed rational obstacles
  is decidable with event polynomials of degree <= 4.
- The **six-probe corollary** uses fixed INNER obstacles (side 1-9rho) over rho-boxes, and connectedness, to exclude a
  continuum without a near-axis premise.

Task (at most small exact checks; no campaign; no new si12 tiling; no pilot restart):
1. Choose ONE named residual consumer with a proved domain. Candidates:
   - si12 (0102,0102;-,-): the stopped ATC-pilot box I_7 x I_8 and its strip, from `teams/team-a/runs/20260924-13/atc-pilot`;
   - si138 E-E pairs;
   - the C13 HOME witness class.
   State its old necessary model and its proved domain exactly: which centre ranges and tilt boxes are certified, and
   which premises (C14-FOUND typing, Fix token ranges, ATC admitted scope) hold.
2. Write down exactly what the new mechanism needs from that consumer:
   - fixed obstacles, or a uniform moving-obstacle contract;
   - token domains;
   - which body is the "free square";
   - how inner obstacles of side (1 - c*rho) over centre and frame boxes would be used, as in the six-probe corollary.
   Identify the precise missing hypotheses: moving obstacles, token centre ranges wider than rho, T-square frames over
   tilt boxes.
3. Decide, with a proof sketch or an exact small counterexample, whether an "inner-obstacle extension test" is sound
   for that consumer's boxes. The test: shrink every obstacle to its guaranteed inner square over the box, then decide
   one-square extension. Soundness is the relaxation direction: packing implies inner-obstacle extension feasible.
   Also decide whether it can plausibly refute a box of the consumer's actual size. Use exact inner-square side
   bounds for the box widths involved. If the inner squares are too small to matter, say so exactly. That would be a
   precise obstruction, and a valid result.
4. Relation to ATC and SHARED-ANGLE (both accepted): does the new mechanism add the "corner" information that
   ATC-CROSS says is missing?
5. Give the fields of the experiment gate for ONE proposed follow-up pilot, or a "defer" with the exact missing
   premise. Anything depending on FREE-SQUARE-Q4 is conditional on Team B's audit and on master admission.
Include a relevance section. Bounds: 461300/99853 < s_17 <= U. At most 2 processes.
