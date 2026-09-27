# REPORT_v2 -- addendum, worker capdef (B-015 rev 1 continuation; v1 files frozen at be275f36)

Scope: Part 2 regions II/III (0 < th < pi/4, (c-s)/2 < h < 1/sqrt2), target F <= 1/64 for the relaxation
F = 1/2 - A_Q - h w_R/2. Details: CAPDEF_v2.md.

New results (author capdef; need a non-author adversary):
1. Obstruction to a proof route (exact): the single-shift sub-body bound Phi_A exceeds 1/64 at the exact
   region-II point t = 2/7, y = 20/401 (Phi_A = 88272091/5369145390), while F = 108417431/10738290780 < 1/64
   there. This is not a violation of F and not a square counterexample; it shows the two chord ends must be
   treated separately.
2. Two-ended bound (proved): in region II with h >= s - c/2, F <= F_M = h(1/2 + ys - cb)/(2c) - y^2/(2cs),
   where y = h - (c-s)/2 and b = sqrt(1/4 - y^2).
3. Main case certificate (proved): F < 1/64 on region II ∩ {h >= s - c/2} ∩ {h - (c-s)/2 <= c/2}. The proof
   reduces to a one-variable degree-12 polynomial in t = tan(th/2), with an exact Sturm count (no root on
   [0, 5/12]).
Still PENDING (precise, CAPDEF_v2 s.4): (P1) region II with y > c/2 (only when tan th > 1/2); (P2) region II
with h < s - c/2 (only when tan th > 2/3); (P3) region III, (c+s)/2 <= h < 1/sqrt2. No violating point of F is
known.

Review:
- Validity: items 1-3 are proved with exact certificates; P1-P3 are open.
- Classification: task progress on a local proof ingredient. It is a relaxation bound, so even complete it
  would not be a square theorem and does not by itself change any bound. EXT461 unchanged.
- Remaining gap: P1-P3; the Part 3 injective consumer charge (unchanged from REPORT.md); gamma in (1/22, pi/4).
- Decision: continue. P1-P3 are finite, of the same type as item 3, with the piece changes listed in
  CAPDEF_v2 s.4. Assign an adversary to the v1 reduction and to items 2-3.
Resources for the continuation: 3 script runs (wall 0.047-0.064 s each), CPU well under 1 s; one process at a
time; 05:41:41Z to about 05:47Z. No mesh, scan, float probe or git action.
