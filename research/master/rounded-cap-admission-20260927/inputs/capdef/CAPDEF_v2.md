# CAPDEF_v2 -- continuation (B-015 capdef, same task, same caps). CAPDEF.md (v1) is frozen.

Notation as in CAPDEF.md: th in (0,pi/4), c = cos th, s = sin th, u0 = (c-s)/2, u1 = (c+s)/2,
F = 1/2 - A_Q - h w_R/2, w_R = t_+(h) + t_+(-h), tau = (-s,c). Region II: u0 < h < min(u1, 1/sqrt2).
Write y = h - u0 (0 < y < s) and, when y <= 1/2, b = sqrt(1/4 - y^2).

## 1. The single-shift sub-body bound is insufficient (exact, PROVED)
Phi_A := 1/2 - A_Q - (h/2)(1/c + 2b) (CAPDEF.md s.5 with rho = y) is a valid upper bound for F, but at
t = tan(th/2) = 2/7 (c = 45/53, s = 28/53), y = 20/401, b = 399/802, h = 8937/42506 (region II):
  Phi_A = 88272091/5369145390 (about 0.01644) > 1/64,   F = 108417431/10738290780 (about 0.01010) < 1/64.
So any proof must use the two ends of the chord separately. This point is not a violation of F and not a
square counterexample (`capdef_exact_v2.py`, exact case checks included).

## 2. Two-ended bound in region II (PROVED)
(a) Up-left end at +h: if s - c/2 <= h (the upper condition h <= s + c/2 holds since h < u1), the line meets
y = 1 at x = (h - s)/c in [-1/2,1/2]; that point is in R and R is contained in {y <= 1}, so
t_+(h) = (1 - hs)/c exactly.
(b) Up-left end at -h: the disk B((-1/2,1/2),1/2) is contained in R; its signed distance to the line is -y, and
tau.k = u1, so for y <= 1/2 the disk chord gives t_+(-h) >= u1 + b (no arc-validity condition needed for
the inequality).
(c) A_Q = (u1 - h)^2/(2cs) = (s - y)^2/(2cs).
Hence, on region II with h >= s - c/2:
  F <= F_M := h (1/2 + y s - c b)/(2c) - y^2/(2cs)        (algebra: 2/c - w-bound = (1/2 + ys - cb)/c).
With y = sin(phi)/2, b = cos(phi)/2, S = sin phi, C = cos phi (phi in [0,pi/2]):
  8c F_M = G := (c - s + S)(1 - cC + sS) - S^2/s = (c-s+S)(1-cC) + (c-s)sS - c^2 S^2/s.
(Identities checked in exact arithmetic at the point of s.1; they are also direct algebra.)

## 3. Main case certificate (PROVED): region II, h >= s - c/2, y <= c/2
If y <= c/2 then S <= c, so C >= s, 1 - C = S^2/(1+C) <= S^2/(1+s), and S^3 <= c S^2. Then
  G <= a0 + a1 S + a2 S^2,  a0 = (c-s)(1-c),  a1 = (1-c) + (c-s)s,  a2 = -c(c - cs + s^2)/(s(1+s)) < 0,
so G <= a0 + a1^2/(4|a2|). G <= c/8 (i.e. F <= 1/64) follows from
  E := 4c(c - cs + s^2)(c/8 - a0) - a1^2 s(1+s) >= 0
(E >= 0 forces c/8 - a0 > 0 since a1 > 0 for th > 0). With t = tan(th/2), D^6 E is a polynomial of degree 12
in t (exact interpolation at 13 points, confirmed at 8 more); an exact Sturm count gives no root in [0,5/12]
(5/12 > sqrt2 - 1) and E(0) > 0, E(5/12) > 0 (`capdef_exact_v2b.py`).
Result: F < 1/64 on {0 < th < pi/4, u0 < h <= u1, h >= s - c/2, h - u0 <= c/2}.
(float, not a certificate: the bound a0 + a1^2/(4|a2|) stays below c/8 with margin about 0.03 near th = pi/4.)

## 4. Still PENDING (precise)
F(th,h) <= 1/64 on the remaining sets, 0 < th < pi/4:
 (P1) region II with h - u0 > c/2 (non-empty only if tan th > 1/2);
 (P2) region II with h < s - c/2 (non-empty only if tan th > 2/3; there t_+(h) is on the top-left arc);
 (P3) region III, u1 <= h < 1/sqrt2 (A_Q = 0; t_+(h) on the top edge or top-right arc).
In each, the s.2 method applies with the corresponding piece: (P1) use the same disk bound (b) but drop
S <= c (C >= 0 only, S < 2s); (P2) replace (a) by the top-left-disk chord at +h; (P3) replace (c) by A_Q = 0
and use the top-right disk / top edge. Not executed: deadline 05:58Z.
Proved so far: th = 0; th = pi/4; region I; the s.3 main case. No violating point of F is known.
