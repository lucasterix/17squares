# xaudit-family-D — adversarial audit of worker family-D (checkpoint)

Status: STARTED 2026-09-22. Nothing verified yet.

Target: /Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/r2_20260922/family-D/REPORT.md

## Checkpoint 1 (after independent replay)
- replay_xaudit.py (own Fraction kernel: Machin AND Euler pi cross-check, Taylor tails by first omitted term,
  own witness construction from the description): DONE 33/33 PASS, exit 0. Output: replay_xaudit.out.
- Hand re-derivation of T1 (box lemma, chain inequality, interval-graph chi=omega, AM-GM): no gap found.
  T2 re-derived directly (ends >= 1, interior tilted >= 1/w(b), interior near-axis >= 1/w(delta), at most
  min(m,3) tilted interior); T3 re-derived (phi-frame boxes side >= 1/w(eta), centre region x'-extent
  (L-w(a))w(phi), 4 gaps >= 4/w(eta)).
- Consistency controls I added: 20-box family FAILS containment at b=7.45, L=V (as T1 demands) and
  SUCCEEDS at b=7.46 (as W1 claims for b>=7.46).
- Items under examination: (i) tex defines w(t)=cos t+sin t and calls it even (false as written; the
  proof of Lemma box and all code use |cos|+|sin|); (ii) printed threshold "1+2beta+2q = 4.685238"
  (hand arithmetic gives 4.685138); (iii) W1 wording "any band reaching 7.46 deg" vs D's own general
  T1 which excludes all-tilted +-[a,b] with w(a)+1/w(a)+3/w(b) > V (e.g. +-[6,7.5]: 4.682793 > V).

## FINAL VERDICT: SOUND (theorems and every certificate), with three exact repairs recorded below
Files in this directory: replay_xaudit.py / replay_xaudit.out (33/33 PASS, exit 0),
check_threshold_digit.py / .out.  Nothing here changes the certified global bound s_17 >= 4.5625.

### 1. Re-derivation of the PROVED statements (from PROBLEM; no worker code used)
T1 five-chain theorem: PROVED (my re-derivation agrees at every step).
 - Box lemma: for |t|<=pi/4 the centred axis box of half-side r fits in Q_i iff r(|cos t|+|sin t|)<=1/2;
   so side 1/w(|t|), w := |cos|+|sin|. int B_i c int Q_i, hence int-disjoint boxes, hence the R3-correct
   DISJUNCTION |dx|>=(b_i+b_j)/2 OR |dy|>=(b_i+b_j)/2 (open boxes in a product meet iff both coordinate
   intervals meet). Containment: x_i,y_i in [w/2, L-w/2] (closed). All non-strict, boundary contact allowed.
 - Chain inequality: open x-projections pairwise disjoint + sorted => consecutive gaps >= half-sums;
   ends use the SQUARE inset w/2, giving L >= sum b_k + mu(t_1) + mu(t_m). Correct.
 - Interval graph G on OPEN x-projections of boxes: chi = omega (greedy by left endpoint; earlier open
   neighbours of I all contain (left(I), left(I)+eps)). Clique => pairwise |dx| < half-sum => by the
   disjunction pairwise |dy| >= half-sum => y-chain. Colour class => x-chain. No 5-chain => omega<=4 and
   classes <=4 => N<=16. The disjunction is used branch-correctly (R3): "not x-separated => y-separated".
 - (w+1/w)/2 >= 1 (AM-GM), 1/w(t) >= 1/w(b) for |t|<=b (w increasing on [0,pi/4]); min cost of a
   5-tuple with all |t|<=b is 2+3/w(b) at (0,b,b,b,0). If L < 2+3/w(b) no 17-packing. Correct.
 - No "generic", no chords (R4 n/a), no sampled grid or solver in any proof step (C3 mesh is declared
   non-proof and prints 1048576/1048576). R6 conventions stated and consistent.
T2 count-restricted corollary: PROVED by a direct bound (simpler than the tex's swap argument): ends >= 1
 each; interior tilted >= 1/w(b); interior near-axis >= 1/w(delta); at most j<=min(m,3) tilted in the
 interior and 1/w(b) <= 1/w(delta) => cost >= 2 + min(m,3)/w(b) + (3-min(m,3))/w(delta). K1 wording
 ("one of the OTHER two") is correct since the fifteen have |t| <= 1/64 rad < 11.7 deg.
T3 rotated-frame variant: PROVED. In the phi-frame all boxes are phi-aligned (side 1/w(|t_i-phi|) >=
 1/w(eta)), so the same disjunction/interval-graph argument applies; the centre regions are concentric
 axis squares of side L-w(t_i) <= L-w(a), whose x'-projection has length (L-w(a))w(phi); a 5-chain needs
 x'_5-x'_1 >= 4/w(eta). Correct; the mu terms are (soundly) not used.

### 2. Independent replay (own kernel; Machin AND Euler pi, tails by first omitted term; DEN 1e-32)
 C1: 2+3/w(7.45deg) in [4.675658465, 4.675658465] > V (margin 5.8465e-5) and > U_HI (1.2837e-4). PASS.
 C2 table (6.5, 7, 7.2, 7.44, 7.45 above V and U; 7.46, 7.5, 8 provably below V and U): 8/8 PASS.
 T1b comparisons vs the four gap-band values quoted from TYPED_CELL_AUDIT.tex: 4/4 PASS.
 Supersession of (L2): w(7.45)>1 and w(delta*)>1: PASS.
 K1-K4 (K4 provably below V): 4/4 PASS. R1-R3 (R3 provably not excluded): 3/3 PASS.
 W1 (b=7.5, L=V) 190/190 + containment PASS; W1' (b=7.46, L=V) PASS; W2 (b=7, L=4.692) PASS;
 W2' control (b=7, L=V) FAILS containment as required; extra control (b=7.45, L=V) FAILS as T1 demands.
 OVERLAP b=7.5 and b=7: PASS. W3 (23 points, 253/253, constants from TYPED_CELL_AUDIT.tex) PASS; the
 gap-band theorem's own bound on [-3,3]u+-[6,7] is 4.649734 < V (so W3 contradicts nothing).
 DONE 33/33.
 Consistency with the real E1 packing (candidate_data.json): ten squares at 0 deg, one at 36.62 deg, six
 at -39.80 deg; max |tilt| 39.80 > 7.4506 as T1 requires; min 5-tuple cost 4.130 <= U. No refutation.

### 3. Attempts to break the witnesses / construct counterexamples
 - W1/W2 rebuilt from the description, every pair and wall checked with outward-rounded constants: hold.
 - The same family at b=7.45 fails at L=V: consistent with T1 (had it fit, T1 would be refuted).
 - Counterexample search for T1/T3 not needed: both proofs are complete elementary arguments; the E1
   packing test above is the only real-packing test available and it is consistent.

### 4. Defects found (none affects a certified value)
 D1 (GAP, one-line repair; FIVE_CHAIN.tex Setting): w is defined as cos t + sin t and called "even".
   As written this is false, and Lemma box is literally FALSE for negative representatives: exact witness
   t = -7.5 deg gives w = cos 7.5 - sin 7.5 = 0.860919, box side 1/w = 1.16155 > 1, which cannot be
   inscribed in a unit square. The proof body already uses |cos t_i|+|sin t_i| and every certificate uses
   w_enc(abs(t)) or b >= 0, so no numerical claim is affected. REPAIR: define w(t) := |cos t| + |sin t|
   (as TYPED_CELL_AUDIT.tex does). With that the theorem statement (|t_i| <= b, w(b), b >= 0) is exactly
   what is proved.
 D2 (#7-pattern digit error; REPORT.md line 65 and the coordinator's W2 statement): "threshold exactly
   1+2beta+2q = 4.685238". Exact: 1+2beta+2q in [4.685138162, 4.685138162] (beta=(1+w(6.5deg))/(2w(7deg)),
   q=1/w(7deg), domain A). 4.685238 lies outside the enclosure (off by 1.0e-4) and contradicts the same
   sentence's "(its own grid bound)" = 4.685136 (the certificate's rounded-down C1, C2). The value is
   computed in no certificate file; W2 (feasible at 4.692) and the refutation of the 4.80 heuristic are
   unaffected. Candidate tenth catalogue instance (pattern of #7); impact nil.
 D3 (wording, W1 statement): "no single-frame l_inf argument can exclude ANY band reaching 7.46 deg" is
   false as literally stated: family-D's own general T1 (first sentence) is a single-frame argument and
   excludes all-tilted domains +-[a,b] with w(a)+1/w(a)+3/w(b) > V, e.g. +-[6,7.5] (cost_min 4.682793),
   +-[7.3,7.6] (4.682940), +-[6,7.7] (~4.6757). The W1 witness has A's at tilt 0, so its obstruction is
   exactly: domains containing tilt 0 (near-axis type) together with a tilt >= 7.46 deg. B1 states this
   correctly ("mixed domains ... all-tilted beyond ~7.85"); W1/REPORT should say the same. Consequently
   R1's "[7.3,7.6] is the only piece beyond 7.45 obtained" understates: the general T1 already excludes
   +-[7.3,7.6] with both signs, dominating the same-sign-only R1.
 Not a defect: E10's nominee (the "0.12 headroom / infeasible until 4.80" heuristic GB3) is registered
   as COMPUTED_HEURISTIC and never entered a claim; W2 correctly refutes its number for both the typed and
   the uniform relaxation (the uniform threshold is 1+2beta+2q = 4.685138, min over ATTTA/TTTTA/... chains,
   my check_threshold_digit.out). A wrong heuristic is not a catalogue-type error.

### 5. Labels
PROVED: T1, T2, T3 (with repair D1 applied to the write-up).  COMPUTED_RIGOROUS (replayed 33/33): T1a,
T1b, K1-K4, R1-R3, W1, W2, W2', W3, OVERLAP.  REFUTED (by W2, replayed): the 4.80 heuristic.
CONJECTURED (not audited, none claimed): B1.  The certified global bound remains 4.5625; T1 is a
domain-restricted exclusion (all |t| <= 7.45 deg at L <= V), not a global bound.
