# Adversarial audit of TEAM-B-R01-DTLOFF (worker `dtl-offset-adv`)

- Target: `teams/team-b/runs/20260922-01/dtl-offset/` at commit `66e9704` (working copies
  identical). SHA-256 of committed bytes (`git show 66e9704:<path> | sha256sum`):
  OFFSET.tex `c598a7ee...b1e931`, claim.json `db197aad...9cfd6`,
  witness_roff_tight_L467085.json `ddea70b7...1fdb42`, witness_roff_L4671.json `5441a903...c2f8ee`,
  witness_roffA_L46731.json `76c22bf3...03d1f5`, witness_roffA_L4675163.json `98d32805...7eb3a`.
- Background: dtl-coupled/COUPLED.tex (window lemma (W), Lemma 11) and dtl-coupled-adv/AUDIT.md.
  Controls: lp-branch/e1_rational_at_V.json, struct-extremal/e1v_certificate.json,
  dtl-coupled/witness_E1class_L465.json and witness_E1class_anchored.json (these differ from
  their committed bytes only by CRLF).
- The auditor did not author the claim. No producer code is imported; `roff_exact.py` was read
  only to review its R4' routine. All certificates below are Fraction arithmetic (stdlib).
- Nothing here excludes configurations or changes `4.5625 <= s_17 <= U`.

## Verdict summary

| Item | Verdict |
|---|---|
| 1a. Witnesses 4.67085, 4.670925 and 4.6731 (also the superseded 4.675163): R1, R2 on every line of the four directions (continuum), R3/R5 | SOUND (independent exact kernel) |
| 1b. Tilt vectors (half-angle data; theta# vs E1 <= 1.916e-10 rad; theta* = dtl-coupled tilts, < 0.0187 deg) | SOUND (sharper bound 1.5712e-10 rad; 0.01854 deg) |
| 1c. Not a packing for all 128 sign choices (all four witnesses) | SOUND |
| 1d. R4' holds for 4.6731 (and 4.675163), fails for 4.67085 and 4.670925 | SOUND (fail slack -0.06274 and exactly -29745797603/474695200000) |
| 1e. Continuum reduction for R4' (Sec. 7 text: "constraints affine on each interval") | SOUND-WITH-REPAIR: anchors are min/max of several affine functions, not affine; the conclusion holds by convexity (below) |
| 2a. Lemma 2, Theorem 3 (axis pair certifies exactly int Z), Minkowski identity | SOUND; extends to arbitrary chord-value predicates (proof below) |
| 2b. Theorem 6 (diagonal pair: exactly int D) | SOUND |
| 2c. Prop. 7 (axis+diagonal or parallel pairs certify nothing, 0 < fold < pi/4) | SOUND (also for arbitrary predicates) |
| 2d. Remark 4 (strict thresholds add nothing) | SOUND (special case of 2a extension) |
| 2e. Remark 5 (tip area 4p^2 sin 2a; O and Z incomparable) | SOUND (exact at 33 tilts x 8 representations) |
| 3. Theorem 10 (three concurrent lines certify every interior point, every tilt) | SOUND (re-proved; exhaustive exact test) |
| 3'. Theorem 12 (superseded offset construction, tan a > 1/2) | SOUND (identities proved; construction tested, fails exactly when tan a <= 1/2) |
| 4a. Theorem 16 / Corollary as stated (consequences of R_off; rules valid for every centre in R^2) | SOUND |
| 4b. claim.json coverage_gain / REPORT "blocks point-uniqueness for any two-line rules" | OVERSTATED: false for CONTAINER-AWARE two-line rules (exact counterexample at all four witnesses) |
| 4c. Sec. 9 / REPORT "exactly one intermediate level between R_perp and the packing problem"; "a certificate reaching U near E1 must use >= 3-line rules" | OVERSTATED (precise repaired statement below) |
| 4d. Prop. 13(c) "not covered" list | INCOMPLETE: add container-aware validity, mixed 2-line/3-line uniqueness |
| 4e. Summary item 4 "close about 80% of the gap" | NUMERICAL only (proved: the R_off value at theta# is <= 4.67085, so at most ~82% of 4.65..U) |
| 5. Controls (E1V and e1_rational_at_V satisfy R_off and R4'; R_perp witnesses fail R5) | SOUND |

## Replay (from `teams/team-b/runs/20260922-01/dtl-offset-adv/`, Python 3.12, never -O)

    python adv_roff.py ../dtl-offset/witness_roff_tight_L467085.json --anchor --signs --e1dist
      -> R1 True (clearance 2e-05), R2 True (max nontrivial limit -1.004e-4 at x=1.00002),
         R3/R5 True (1224 piece pairs), R4' False (slack ~ -0.06274 at x -> 1.00002),
         overlaps (3,6),(5,16),(7,8); 128 sign patterns all non-packings;
         max|theta - theta_E1| <= 1.5712e-10 rad; ADV VERDICT: R_off HOLDS; NOT A PACKING
    python adv_roff.py ../dtl-offset/witness_roff_L4671.json --anchor --signs --e1dist
      -> same pattern; R4' slack -29745797603/474695200000; tilt distance <= 0.01854 deg
    python adv_roff.py ../dtl-offset/witness_roffA_L46731.json --anchor --signs --e1dist
      -> R1..R5 True, R4' True, 128 signs non-packing; NOT A PACKING
    python adv_roff.py ../dtl-offset/witness_roffA_L4675163.json --anchor --signs   (same)
    python adv_roff.py ../lp-branch/e1_rational_at_V.json --anchor --expect-packing
    python adv_roff.py ../struct-extremal/e1v_certificate.json --anchor --expect-packing
      -> ADV CONTROL: PACKING, SATISFIES R_off (both; R4' True)
    python adv_roff.py ../dtl-coupled/witness_E1class_L465.json      -> NOT AN R_off CONFIGURATION (28 piece pairs)
    python adv_roff.py ../dtl-coupled/witness_E1class_anchored.json  -> NOT AN R_off CONFIGURATION (22 piece pairs)
    python adv_selftest.py 300   -> pointwise R2/R4' at 1800+ offsets per file incl. every breakpoint agree;
                                    negative controls (R1, R2, R5) REJECTED        (~30 s)
    python adv_rules.py 3        -> RULES-ADV: ALL CHECKS PASSED (192984 points; incl. the
                                    Theorem 12 construction test)                  (~5 min)
    python adv_rules.py 16       -> RULES-ADV: ALL CHECKS PASSED on 467544 points (rules_N16.log;
                                    run before the Theorem 12 construction test was appended)
    python adv_wall_rule.py      -> WALL-RULE: all four witnesses violate container-aware
                                    two-line point-uniqueness

## Layer 1: witness validity

**Kernel.** Squares `c + R_theta [-1/2,1/2]^2` with the stored rational (cos, sin); pieces built
from the definitions by exact half-plane clipping: `O = Q cap (c + R_{-theta}Q)`,
`Z = Q cap (c + [-rho,rho]^2)`, `rho = (C+S)/2 - |C-S| C S`, `D = Q cap {|u+v|,|u-v| <= r_d}`,
`r_d = C_m - S_m (C_m^2 - S_m^2)`. Tilts: `cos^2+sin^2 = 1` and the half-angle formulas are
asserted exactly. theta# (squares 0,3,4,5,8,13: t = 38167/81487; square 7: t = 31041/93794) is
the tilt vector of both theta#-witnesses; theta* equals the dtl-coupled tilt vector entry by entry.

**R2 over the continuum (own argument).** Fix n in {(1,0),(0,1),(1,1),(1,-1)}, lines
`<v,n> = t`, lengths in `u = <v,(-n2,n1)>` (common factor 1/|n|). For a convex polygon P with
support [a_P, b_P] the closed chord f_P is continuous on [a_P, b_P] and affine between
consecutive vertex projections; the interior chord is f_P on (a_P, b_P) and 0 elsewhere
(Correction 9). Let T be all vertex projections of the squares and of B. On an open interval
(t_k, t_{k+1}) inside [a_B, b_B] the active set is constant and G = sum chi - S is affine, so
G <= 0 there iff both one-sided limits (closed chords evaluated at t_k, t_{k+1}) are <= 0. At a
breakpoint t_k in (a_B, b_B): chi_i(t_k) <= chi_i(t_k^+) for every square and S is continuous,
so G(t_k) <= G(t_k^+). Outside (a_B, b_B) all chords vanish (R1). `adv_roff.check_R2` evaluates
exactly these limits; `adv_selftest.py` independently evaluates G pointwise at every breakpoint
and at random rational offsets (agreement, max -1.28e-4 for the tight witness).

**R3/R5.** For each of the 136 pairs and 9 piece pairs the exact intersection polygon has area 0
(for convex bodies: area 0 iff disjoint interiors); an edge-normal separating axis is required
to agree (asserted, 1224 pairs per file). Negative control: pushing square 5 of the tight witness
1/100 of the way toward square 16 is rejected.

**Overlaps.** At the stored signs exactly (3,6), (5,16), (7,8) overlap; for each of the 128 sign
patterns of the seven tilted squares an exact point strictly inside two squares is found (vertex
average of a positive-area intersection, strict inequalities re-checked). Note that R_off is
sign-aware, so the 128-sign statement is only a non-packing statement; R_off feasibility is
certified only at the stored signs (which are E1's signs). This is all the Corollary needs.

**Tilt distance.** With t_W = sin/(1+cos) exact and t_E1 from the 60-digit decimals,
`|theta_W - theta_E1| <= 2|t_W - t_E1| / (1 + min(t)^2)` (mean value theorem for 2 atan); max over
squares 1.5712e-10 rad for theta# (claim: 1.916e-10 with the cruder factor 2) and 3.2349e-4 rad
= 0.01854 deg for theta* (claim < 0.0187 deg). The 60-digit truncation error of E1 (~1e-59) is
irrelevant at this scale.

**R4' (anchoring).** Own implementation of the Sec. 7 definition: item set A(l) = squares with a
piece P, `a_P < t < b_P`; anchor = hull of those pieces' closed chords; chord length of Q_i;
J_i inside the closed section. Breakpoints = vertex projections of squares, all pieces and B.
*Repair of the producer's justification:* on an open interval the anchor ends are
`alpha_i = min_P lo_P` (concave) and `beta_i = max_P hi_P` (convex), because the lower/upper
boundaries of two pieces of the same square can cross strictly inside an interval (e.g. an
edge of Z against an edge of D; the crossing point is not a vertex of either piece). So the
constraints are not affine. They are, for the anchor order fixed at the midpoint,
`s0 + sum_{k<i} l_k <= alpha_i`, `beta_j + sum_{j<k<i} l_k <= alpha_i` (j <= i, with l_i
subtracted for j = i) and `beta_j + sum_{j<k<=n} l_k <= s1`: each is convex <= concave, i.e. a
convex function <= 0, which holds on the interval iff it holds at both ends. If the anchors cross
inside the interval, the midpoint order violates one of these at an end, so the check still
detects it. The producer's code (read, not imported) does fix the order at the midpoint and
evaluates both limits, so its verdicts stand. Breakpoint lines: items/anchors are subsets of a
one-sided limit's, lengths and sections continuous, so they are implied. Pointwise cross-check:
`adv_selftest.py` (tight witness: a genuine line with slack -0.058 exists; anchored: min 0).
My reported min slack for the anchored witness is 0 (axis squares whose anchor is the whole
chord); the producer's "1/50000" uses a slack that omits these trivial zeros. Not an error.

## Layer 2: the rule-class theorems

**Theorem 3 (re-derived).** For 0 < a < pi/4 the hypothesis set of a vertical+horizontal rule is
a closed box of half-widths X, Y in [pi_a, w/2), pi_a = (c-s)/2 (W), so the certification sets are
closed boxes `tau + [-X,X]x[-Y,Y]` inside int Q_theta. Each is a union of translates of
B = [-pi_a,pi_a]^2 lying inside it, and B is admissible; hence the union is T + B,
T = {t : |<t,n_k>| < 1/2 - pi_a(C+S) = s^2}. T + B is open convex, equal to int(cl T + B), and
cl T + B is cut out by the eight normals of T and B: `s^2 + pi_a w = 1/2` for +-n_k and
`pi_a + s^2 w - rho = s(s^2+c^2-1) = 0` for +-e_k. So certified set = c_i + int Z. Folds 0 and pi/4
as in the paper. Exhaustive exact test (`adv_rules.py`): at 33 base tilts (theta#, theta*,
2 atan(k/64) k = 1..26, 2 atan of 1/1000, 41/100, 207/500) in all 8 representations
(+-cos, +-sin, swapped), certification was decided *directly* (min over t in m + B of
max_k |<t,n_k>|, by vertex enumeration, compared with s^2; when certified the four corners of
t + B are checked inside Q) and equals `m in int Z` at every test point (grid, points
(1 +- 10^-k) times every vertex/edge midpoint of Q, Z, D for k up to 15, and points on all case
lines of Theorem 10): 467544 points at N = 16 (192984 at N = 3, 224664 at N = 6).

**Extension (proved here): arbitrary chord predicates.** Let a rule on x = t1, y = t2 have any
hypothesis Pi(chi_1, chi_2) (thresholds, strict thresholds, two-sided windows, equalities, joint
conditions) and certify the point P0; let it be valid for every centre in R^2. The chord is
g(|c'_x - t1|) with g constant on [0,pi_a] and strictly decreasing on [pi_a, w/2). If c'
satisfies Pi, put r_k = |c'_k - t_k| and r~_k = max(r_k, pi_a); the four centres
t + (+-r~_1, +-r~_2) have the same chords, so satisfy Pi, so P0 - (those centres) lie in int Q;
by convexity the box (P0 - t) + [-r~_1,r~_1]x[-r~_2,r~_2] lies in int Q and contains m = P0 - c'; it contains a translate of B through m, so m in T + B =
int Z. Hence no container-free two-line axis rule of any kind certifies more than int Z; this
covers Remark 4. The same argument in the rotated frame gives int D (Theorem 6), and for an
oblique pair it produces a centrally symmetric parallelogram of half-widths >= the plateaus in
int Q, contradicting Prop. 7 / COUPLED Lemma 11.

**Theorem 6** checked the same way with the diamond {|u+-v| <= S_m} and threshold
1/2 - S_m C_m; equals int D everywhere. **Prop. 7**: for every tilt/representation, each of the
four minimal oblique plateau cores has a vertex outside int Q (exact); central symmetry
(E subset int Q => -E subset int Q => (E + (-E))/2 = P subset int Q) handles offset rules;
parallel pairs give unbounded sets. **Remark 5**: `|Q \ Z| = 4 p^2 sin 2a` holds exactly at all
264 tilt representations; area(Z cap O) < min(area Z, area O).

**Theorem 10 (re-proved).** In the frame theta = a, P = {|v_x| <= X, |v_y| <= Y, |v_x+v_y| <= S}
is centrally symmetric, so P subset int Q iff sup_P f_k < 1/2. Weak duality:
f1 = (c-s)v_x + s(v_x+v_y) <= (c-s)X + sS, f2 <= sX + cY. For m_x >= |m_y|: (phi) m_x <= p gives
(c^2-s^2)/2; m_x > p >= |m_y| gives s m_x + c p < s(c+s)/2 + c p = 1/2 (m_x < (c+s)/2 strictly
in the interior); m_x, |m_y| > p gives -f2(m) (m_y < 0) or f1(m) - (c-s)(m_x-m_y) <= f1(m)
(m_y > 0). (psi) m_x <= p: sigma in [0, c-s], bound (c^2-s^2)/2 or 1/2 - s(c-s); m_x > p,
sigma >= s: psi = f1(m); sigma < s: (c-s)m_x + s^2 < (c^2+s^2)/2. All < 1/2. Rotation by pi/2
(swaps |m_x|,|m_y| and sigma/delta) and the mirror (x,y) -> (x,-y) (theta -> -theta, swaps
sigma/delta) give all cases; windows are admissible (X < w/2, S < C_m for interior m). No gap
found. Exact test: at every interior test point (282472 at N = 16) and every representation, the
triple named in the theorem (sigma iff |m_x| >= |m_y| in the +a frame, mirrored for -a; both
on the diagonal) gives P(m) with all vertices strictly inside Q (304896 point/triple checks).
Teeth: the other triple fails at 81456 points, and enlarging all windows by 1/1000 fails at
58736 points. Consequently
point-uniqueness over container-free 3-line rules from Phi is the packing condition (SOUND).

**Theorem 12 (superseded).** The two identities are polynomial of degree <= 8 after clearing
(1+t^2)^4 and are verified at 12 rational points (proof). The construction E(m) was tested at
interior/base points of the tip triangle for 26 folds: it works for all 11 folds with
tan a > 1/2 and fails near P_L for all 15 with tan a <= 1/2, as remarked.

## Layer 3: scope

**Criterion.** A certificate is blocked at theta# for bounds L_* > 4.67085 iff every inequality
and case split it uses holds for every R_off configuration. Correct members (SOUND): per-line
capacities (sum chi <= S, floor(S/h), weights, types, several thresholds) on lines of the four
directions; point-uniqueness among certifications by rules that are valid for EVERY centre in
R^2 and use <= 2 lines from Phi (offset or concurrent, sign-aware) or are sign-blind; everything
in the audited R_perp scope (R_off subset R_perp); R4' anchoring (then L_* > 4.6731). R_off is
invariant under the container's dihedral group (Z, D, O are equivariant), so E1's images are
covered by the transformed witnesses. Feasibility is monotone in L.

**Finding (exact counterexample to the broad scope wording).** Call a rule *container-aware*
if its validity is required only for squares c' + Q_theta contained in [0,L]^2. Such rules are
sound for packings in [0,L]^2 by the same one-line argument, and they are natural (wall-limited
chords are used by RP3 and M5). They are NOT covered by R5. Instance (tight witness, L =
93417/20000; `adv_wall_rule.py`): square 5 (tilt theta#_B, fold a with cos a = 3110114329/4048425529)
has centre abscissa 1983173/500000, gap ~3.02e-4 below L - w/2 = 321173567952593/80968510580000.
Rule: vertical line x = t1 = 509894383234117/126513297781250, horizontal line
y = t2 = 10599915790915403/4048425529000000, both with the plateau threshold
h = 4048425529/3110114329, point
p = (8158330373873517/2024212764500000, 8048694406205403/4048425529000000) ~ (4.030372, 1.988105)
(12/1000 above the bottom vertex of square 5). By (W) and containment the admissible centres form
[L - w/2 - delta, L - w/2] x [t2 - p_a, t2 + p_a] (delta = gap + 1/100000), and the four corners of
p minus this box lie strictly inside Q_theta: the rule is valid for all contained squares, and
square 5 satisfies it (chords computed directly). The axis square 16 contains p in its interior,
so the ordinary cross rule (x = p_x, y = p_y, chords >= 1) certifies square 16 at p. Two squares
are certified at p, impossible in a packing in [0,L]^2. p lies outside int O_5, int Z_5, int D_5,
so there is no conflict with R5. The same construction works for all four witnesses
(4.670925: gap 3.5e-4; 4.6731: gap 2.0e-5; 4.675163: gap 2.2e-4), each through the (5,16) overlap
(square 5 is the tilted square that touches the right wall in E1).

Consequences: (i) claim.json coverage_gain ("point-uniqueness for any two-line rules") and the
REPORT's coverage row must say "rules valid for every centre in R^2 (container-free)";
(ii) Prop. 13(c) must add container-aware validity (and mixing a <= 2-line certification for one
square with a >= 3-line certification for another) to "not covered"; (iii) the R_off value in
E1's class under container-aware two-line uniqueness is OPEN — none of the current witnesses
survives it. (Not checked here, but the same question should be asked of the dtl-coupled R_perp
scope item "at most one square per certified crossing point": when containment truncates the
centre box, the reflection symmetry behind the octagon principle is lost.)

**"Exactly one intermediate level" (Sec. 9) — repaired statement.** For point-uniqueness
relaxations over the full continuum of rules that are valid for every centre in R^2 and use
probe lines from Phi = {0, pi/4, pi/2, 3pi/4}: rules with <= 2 lines certify exactly
int(O cup Z cup D) (O via sign-blind rules), giving R_off; rules with 3 concurrent lines certify
every interior point (Theorem 10), giving the packing condition. Each qualifier matters:
container-aware two-line rules give a strictly stronger relaxation (excludes all current
witnesses); with a direction outside Phi equal to a square's own frame, two lines already certify
its whole interior (relative fold 0: window [0,1/2) open, E subset int Q forces tau = 0), so at a
fixed tilt vector two extra directions make 2-line uniqueness the packing condition; finite probe
systems are weaker. So "a DTL-coupled certificate reaching U near E1 must use rules with >= 3 probe
lines" is a non sequitur: it may instead use container-aware 2-line rules, other directions,
actual chord positions, SAT or area arguments.

**Numerical statements.** "R_off about 4.6708", "R_off+R4' about 4.673", "close about 80% of the
gap" are float discoveries; the proved content is only the upper bounds 4.67085 and 4.6731 on
the respective relaxation values at theta#.

## Remaining gaps and where to push

- Decide whether R_off plus container-aware two-line uniqueness (pieces enlarged near walls:
  for a square at wall gap g, thin boxes of width ~g and full plateau height become admissible)
  is feasible below U in E1's class; the tip of square 5 inside square 16 must disappear or
  square 5 must leave the wall. Not attempted here.
- Theorem 10 is sound, so the rule-class hierarchy over container-free Phi-rules is settled;
  further DTL-type progress must come from finite probe choice, container-aware rules, extra
  directions or positional information.
- Cross-team use should cite `66e9704` plus this audit's commit.
