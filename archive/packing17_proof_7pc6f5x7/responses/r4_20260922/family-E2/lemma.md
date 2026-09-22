# Directional Transversal Lemma (DTL) — statement and proof

Notation. B = [0,L]^2. Q_i = a_i + R_{theta_i} Q, i = 1..n (n = 17), interiors
pairwise disjoint, Q_i subset B. Direction u = (cos phi, sin phi); lines
ell_c = { x : <x,u> = c }. For a convex body X with nonempty interior put
chord_X(c) := length of ell_c ∩ int(X)  (an open segment or empty; R4: the
edge of X lying on ell_c has chord 0).

Folded angle. For t in R let fold(t) in [0, pi/4] be the unique value with
{|cos t|, |sin t|} = {cos fold(t), sin fold(t)}. Put alpha_i := fold(theta_i - phi),
beta := fold(phi), w(a) := cos a + sin a, M(a) := 1/cos a.

Fact 1 (chord profile of a unit square, a := alpha_i in (0, pi/4]).
Let t := c - min_{x in Q_i} <x,u>, so t in (0, w(a)) iff ell_c meets int Q_i.
Then chord_i(c) = min( t, w(a) - t ) / (sin a cos a) for t <= sin a or
t >= cos a, and = 1/cos a for sin a <= t <= cos a.
Proof. Rotate so that ell_c is horizontal and the lowest vertex V of Q_i is the
origin; the two edges at V have directions (cos a, sin a) and (-sin a, cos a).
At height t <= sin a the line meets them at x = t cot a and x = -t tan a, so
the chord is t (cot a + tan a) = t/(sin a cos a). For sin a <= t <= cos a the
line crosses the two parallel edges of direction (-sin a, cos a), whose unit
normal is (cos a, sin a); a horizontal chord between two parallel lines at
distance 1 with that normal has length 1/cos a. The descent is symmetric.
(Check: integral = 1 = area.)  For a = 0: chord_i = 1 on t in (0,1). QED

Definition (window). For 0 < h <= M(alpha_i):
   W_i(h) := { c : chord_i(c) >= h },   lambda_i(h) := |W_i(h)| = w(alpha_i) - h sin(2 alpha_i).
By Fact 1, W_i(h) is an interval: closed [h sin a cos a, w - h sin a cos a] for
a > 0 (note h sin a cos a <= sin a iff h <= 1/cos a), and the OPEN interval
(0,1) for a = 0 (the edge lines have chord 0). Its length is w - 2h sin a cos a.
Monotonicity: d/da lambda(a,h) = (cos a - sin a)(1 - 2h w(a)) <= 0 for h >= 1/2,
so for h >= 1/2, lambda(a,h) is nonincreasing in a on [0, pi/4].

Fact 2. If rho > 0 and rho < lambda_i(h) then EVERY progression c0 + rho Z meets
W_i(h). (Any interval, open or closed, of length > rho contains a point of the
progression.)  Strictness matters: for a = 0, rho = 1 and c0 = min <x,u> the
open window (0,1) is missed.

Fact 3. On ell_c the open segments ell_c ∩ int Q_i (i = 1..n) are pairwise
disjoint (disjoint interiors) and lie in ell_c ∩ int B, an open segment of length
S(c) := chord_B(c). If m of them have length >= h > 0 then m h <= S(c), so
m <= floor(S(c)/h).

Container profile. S(c) = L * chord_unit(t/L; beta) with t := c - min_{x in B} <x,u>,
i.e. Fact 1 with a = beta scaled by L: extent L w(beta), max L/cos beta, rise
length L sin beta; for beta = 0, S = L on (0, L).

THEOREM (DTL). Let (phi, h, rho, c0) satisfy 0 < h <= min_i M(alpha_i) and
0 < rho < min_i lambda_i(h). Then
      n <= N(L; phi, h, rho, c0) := sum_{k in Z} floor( S(c0 + k rho) / h ).
Proof. Count pairs (i,k) with chord_i(c0 + k rho) >= h. By Fact 2 every i occurs
in at least one pair, so there are >= n pairs. By Fact 3 the line with index k
occurs in at most floor(S(c0 + k rho)/h) pairs. QED

Corollary (crude product). n <= N_lines * floor( L/(h cos beta) ), where
N_lines = #{k : S(c0 + k rho) > 0} <= ceil( L w(beta)/rho ).

Definition. For a tilt multiset T (the theta_i, hence the alpha_i for each phi),
   Phi(T) := sup{ L' > 0 : exists (phi,h,rho,c0) admissible for T with N(L';...) <= n-1 }.
Lemma (monotone). If L'' < L' and N(L'; ...) <= n-1 then N(L''; ...) <= n-1 for
the same parameters: [0,L'']^2 subset [0,L']^2 gives S_{L''}(c) <= S_{L'}(c) for
every c (same absolute coordinates). Hence the excluded set is an interval
(0, Phi(T)) or (0, Phi(T)], and:

COROLLARY (Phi). Every admissible packing of n squares with tilt multiset T in
[0,L]^2 has L >= Phi(T).   (PROVED; admissibility of (h,rho) depends on T only.)

Special case (common tilt, chords exactly 1). If all alpha_i = 0 for the chosen
phi (all squares have edges parallel to ell_c), then with h = 1 every interior
chord equals 1, and N = sum_k floor( S(c0 + k rho) ) with any rho < 1.

Universal admissibility. For h in [1/2, 1] and all a in [0, pi/4]:
lambda(a,h) >= lambda(pi/4, h) = sqrt2 - h (monotonicity above), and h <= 1 <= M(a).
So (phi, h, rho) with h in [1/2,1], rho < sqrt2 - h is admissible for EVERY T.

Labels: everything in this file is PROVED (elementary). Boundary conventions:
windows closed for a > 0, open for a = 0; rho < lambda strictly; floor(S/h)
counts chords of length >= h; a line through an edge contributes chord 0 (R4).
