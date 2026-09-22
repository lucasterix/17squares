# Audit: thm:twoparameter / cor:thirteen (metric side, constants, constructive refutation)

Auditor: audit-twoangle-B (independent, adversarial). Started 2026-09-22.
Status: CHECKPOINT CREATED. No results yet.

Items to audit:
 (1) centre bound |x_1-x_2| <= D-(f_1+f_2)/2 (x and y)
 (2) pair-separation p_12 via separating axis (R3), l1-bound on normals, touching case
 (3) concavity of f(w)=w-gamma(w^2-1), endpoint minima, f_0, p_12 >= 1/W, the two margins
 (4) corollary hypotheses: L range, enlargement, s=3937/4000 vs ell(1/64), 4s<L<5s
 (5) constructive attack: 15 tilt<=1/64 + 2 with w<=121/100 inside [0,11689/2500]^2

## Checkpoint 1 (constants replayed)
`replay_constants.py` (own Fraction code, imports nothing from the producer): every rational constant in
thm:twoparameter / cor:thirteen replays exactly:
 d=3693/5000, gamma=1689/2500, D=34457/20000, h=s-d=4913/20000, (gamma+d)^2 = 49999041/25000000 < 2 (slack 959/25000000),
 (gamma+1)^2 > 2, 2*gamma > 1 (so f(w)=w-gamma(w^2-1) is strictly decreasing on [1,sqrt2], f<=1),
 ell(1/64) >= 1548095/1572864 = s + 451/196608000, 4s = 3937/1000 < L < 5s = 3937/800,
 f0 = 22411351/25000000, 2f0-D = 437863/6250000 > 0, 1/W-(D-f0) = 152221/3025000000 > 0 (= 5.03e-5, the binding margin),
 f0-d = 3946351/25000000 = 0.1579 < h = 0.2457 so the phase-length branch used is f_i-d, and 2(f0-d)-h = 437863/6250000 > 0.
Status: COMPUTED_RIGOROUS (exact rationals). Analytic steps audited separately below.

## Checkpoint 2: item-by-item derivations (metric side)

Notation: L=11689/2500, s=3937/4000, d=L-4s, gamma=L-4, D=s+d, h=s-d, I=(d,s), C_k=(ks+d,(k+1)s), J=U C_k,
closed gaps G_0=[0,d], G_k=[ks,ks+d] (k=1..3), G_4=[4s,L]; each has length exactly d; [0,L] = G_0 u C_0 u G_1 u ... u C_3 u G_4.

### Item (1): the centre bound  -- SOUND (conditional on lem:chord, thm:hole, thm:tokens/cor:packing, all audited elsewhere)
(a) Fat interval. By lem:chord (audited), for 0<=g<1 the set of x where the vertical chord of Q_i has length > g and is an
    interior chord (x strictly inside the projection) contains the open interval A_i=(x_i-f_i/2, x_i+f_i/2), f_i=w-g(w^2-1),
    w=w(t_i). I re-derived the trapezoidal profile: plateau width cos t - sin t at height 1/cos t, tail slope 1/(sin t cos t);
    superlevel set at g is {|x-x_i| < w/2 - g sin t cos t}, valid because g<1<=1/cos t and g cos t<=1 (tail reaches the level
    before the plateau). For t=0 the open projection of length 1=f_g(0). Horizontal chords: same profile by a quarter-turn
    (which fixes the tilt), so the horizontal fat interval B_i has the SAME length f_i (same formula, same tilt). OK.
(b) Forced column. At a generic phase a (no core endpoint in a+sZ, as defined in cor:packing) and k != kappa(a), four cores
    contain x=a+ks, so four selected squares have interior vertical chords of length >=1 at x, with pairwise disjoint relative
    interiors (disjoint square interiors) and disjoint from the relative interior of Q_i's chord at x. All lie in {x}x[0,L], so
    c_i(x) <= L-4 = gamma. Hence x in A_i (c_i(x)>gamma) forces k=kappa(a). No closed edge chord is ever counted (R4 OK).
(c) A_i meets J: A_i is an open interval of length f_i >= sqrt2-gamma > d (exact: (gamma+d)^2=49999041/25000000<2) inside
    [0,L]; a closed gap has length d and consecutive gaps are separated by an open band, so A_i cannot avoid J.
(d) Exactly one band: if A_i met C_k and C_{k+1} it would contain [(k+1)s,(k+1)s+d]; probes (k+1)s-eps in C_k give
    kappa(s-eps)=k, probes (k+1)s+d+eps in C_{k+1} give kappa(d+eps)=k+1, with d+eps<s-eps and generic eps dense:
    contradicts kappa nondecreasing. So A_i n J c C_{k_i}, and connectedness gives A_i c G_{k_i} u C_{k_i} u G_{k_i+1}
    = [k_i s,(k_i+1)s+d]  (for k_i=3 the right end is 4s+d=L; for k_i=0 the left end is 0). OK.
(e) Phase-length. T_i=(A_i n C_{k_i})-k_i s c I. With A_i=(alpha,beta), C=(c0,c1): if A_i contains C, |T_i|=h; else an
    endpoint of A_i lies in C and the other end overshoots by at most d (beta<=c1+d or alpha>=c0-d), so |T_i|>=f_i-d.
    Hence |T_i|>=min(h,f_i-d). If k_1!=k_2, kappa takes distinct values on the generic points of T_1, T_2, so T_1 n T_2 = empty
    (an open nonempty intersection would contain generic phases) and |T_1|+|T_2|<=h. Strictness: if some f_i-d>=h the sum is
    h+(positive); otherwise the sum is f_1+f_2-2d > D-2d = h. Contradiction, so k_1=k_2=k. OK.
(f) Centre box. A_i c [ks,(k+1)s+d] gives x_i in [ks+f_i/2,(k+1)s+d-f_i/2] (nonempty since f_i<=1<D); hence
    |x_1-x_2| <= (k+1)s+d-f_2/2-ks-f_1/2 = D-(f_1+f_2)/2. OK.
(g) y-direction with constant missing row r. B_i (horizontal fat interval, length f_i>d) meets J; if it met C_l, l!=r, a generic
    probe b+ls in B_i n C_l would force lambda(b)=l != r. So B_i n J c C_r only, B_i c [rs,(r+1)s+d], and the same bound
    holds for |y_1-y_2|. Here "full row" means four cores' vertical core intervals contain b+ls (thm:hole), giving four
    interior horizontal chords of length >=1 at that height. OK. Note the y-argument needs only constancy of lambda; the
    x-argument needs only monotonicity of kappa and f_1+f_2>D.
Verdict (1): SOUND.

### Item (2): pair separation -- SOUND (exactly tested, attained)
Two closed convex polygons with nonempty interiors have disjoint interiors iff some edge normal n of one of them satisfies
|n.(z_1-z_2)| >= h_1(n)+h_2(n) (support half-widths). This is a DISJUNCTION over the four normals u_1,v_1,u_2,v_2 (R3).
On EVERY branch: h_own(n)=1/2 and h_other(n)=(|n.u|+|n.v|)/2=(|cos Delta|+|sin Delta|)/2 with Delta=theta_1-theta_2
(u_1.u_2=cos Delta, u_1.v_2=sin Delta; same for v_1 and for the normals of Q_2 by symmetry), so every branch has the SAME
right-hand side N/2, N=1+|cos Delta|+|sin Delta|. Hoelder: |n.dz| <= ||n||_1 ||dz||_inf, and ||n||_1=|cos theta_i|+|sin theta_i|
=w(t_i) for both normals of square i. Branch i gives ||dz||_inf >= N/(2w(t_i)); the weakest of the four is
N/(2 max(w(t_1),w(t_2))) = p_12, which is therefore implied by the disjunction. Touching squares: the SAT condition is
non-strict (>=) for interior-disjointness, and the theorem's conclusion is non-strict, so contact is handled correctly.
Exact test (test_pair_bound.py, own code): 372 Pythagorean rotations, 20000 random pairs scaled to exact contact plus
+-0.1% (40000 disjoint pairs, 20000 exactly touching): 0 violations, min ratio ||dz||_inf/p_12 = 1 exactly.
Tightness: same rotation with c,s>0 and dz=(1/w)(1,1) touches along u and has ||dz||_inf = p_12 exactly. Verdict: SOUND.

### Item (3): concavity and the constants -- SOUND (replay_constants.py, exact)
f(w)=w-gamma(w^2-1): f''=-2gamma<0, concave, so min over an interval is at an endpoint. On [1,sqrt2]: f(1)=1, f(sqrt2)=sqrt2-gamma<1
because (gamma+1)^2>2 (exact); so f_i>=sqrt2-gamma. On [1,W]: f(1)=1>f_0=W-gamma(W^2-1)=22411351/25000000 (exact), so f_i>=f_0.
(Stronger: f'(w)=1-2gamma w<0 on [1,sqrt2] since 2gamma=1689/1250>1, so f is decreasing there and f<=1.)
p_12>=1/W: N>=2 since |cos|+|sin|>=cos^2+sin^2=1; denominator <=2W.  2f_0-D=437863/6250000>0 and
1/W-(D-f_0)=152221/3025000000>0 both replay exactly. So both alternatives of the theorem fail when w_1,w_2<=W. Verdict: SOUND.
Mechanism ceiling (ceiling.py, exact bisection): the binding alternative is the second; its ceiling W* solves
f(W)+1/W=D, W* in [1.21003818068941, 1.21003818068942]; 121/100 < W* with relative gap 3.16e-5 (tilt 13.828984 deg vs
13.825996 deg). The first alternative's ceiling is ~1.26226, far away. So 121/100 cannot be raised by more than 3.8e-5
within this mechanism.

### Item (4): corollary hypotheses -- SOUND
9/2<=L is NOT needed (it was a hypothesis of thm:robust in RESEARCH_LEMMAS, used there to place the min of f at sqrt2-gamma;
thm:twoparameter replaces it by the exact (gamma+1)^2>2 at L=11689/2500). A packing in [0,L']^2, L'<=11689/2500, is a packing
in [0,11689/2500]^2 (same squares, same tilts, same disjointness); tilts and cores are intrinsic to the squares, so "fifteen
tilts <=1/64" and the centred open s-cores are preserved. At the enlarged L: 4<L<5, 4s=3937/1000<L<5s=3937/800,
s<=1548095/1572864<=ell(1/64) (Taylor: cos x>=1-x^2/2, sin x>=x-x^3/6, sin 2x<=2x for x>=0, exact difference 451/196608000),
and ell nonincreasing gives ell(t)>=ell(1/64)>=s for every t<=1/64. The theorem is stated at exactly L=11689/2500, so no
smaller L is ever fed to it. Angle threshold: w(t)=sqrt2 sin(t+pi/4) is increasing on [0,pi/4], W/sqrt2=0.8556<1, so
w>W iff t>arcsin(W/sqrt2)-pi/4 = 0.2413091450 rad = 13.8259955672 deg (for the eye; matches the stated 13.825996).
Verdict: SOUND.
