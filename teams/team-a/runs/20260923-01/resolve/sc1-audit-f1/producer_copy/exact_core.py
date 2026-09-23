"""EXACT (fractions.Fraction) machinery for the same-cell exclusion certificate.

Objects. Scale V=11689/2500, s=3937/4000, d=V-4s, gamma=V-4, D=s+d, C_k=(ks+d,(k+1)s) open, B_i=(i+gamma,i+1) open.
A remaining square of class (k,r): centre z, orientation theta (signed), w=|cos|+|sin|, f=w-gamma(w^2-1).
Individual necessary conditions used (all PROVED elsewhere or in REPORT.md):
  (I1) containment: z in [w/2, V-w/2]^2;
  (I2) fat-interval boxes: z_x in [ks+f/2,(k+1)s+d-f/2], z_y in [rs+f/2,(r+1)s+d-f/2];
  (I3) int Q avoids the 24 open rectangles C_k' x B_i (k'!=k), B_i x C_l (l!=r).
Centre-space form: z avoids the open octagon rect (+) int Q_theta  <=>  int(Q_z) cap rect = empty.

Angle boxes. u = tan(theta/2) rational; theta(u)=2 atan u. Box Theta=[theta(u_lo),theta(u_hi)], centre u_c=(u_lo+u_hi)/2 (Pythagorean frame),
eps >= max |theta - theta_c| via atan(x)<=x.  For theta in Theta:
  * w(theta) >= w_min, f(theta) >= f_min  (exact monotonicity in |theta| on [0,pi/4]); hence the box of (I1),(I2) is contained in Box_out;
  * rect (+) int(rho Q_{theta_c}) subset rect (+) int Q_theta with rho = 1/(1+eps) (since rho*w(eps) <= 1, w(eps)<=1+eps);
so R(theta) subset R_out := Box_out minus union(open shrunk octagons).  R_out is closed; max of a linear functional over it is attained at
an arrangement vertex not covered by any open octagon.
SAT. Disjoint interiors => exists edge normal n of Q1 or Q2 and sign sigma with sigma n.(z1-z2) >= c_n = 1/2 + W(theta1-theta2)/2,
W(x)=|cos x|+|sin x|.  With n_c the normal at the centre angle: n(theta).dz <= n_c.dz + eps_n |dz|_2 ;  W(Delta) >= W(Delta_c) - (3/2)(eps1+eps2).
Box excluded if for all 8 branches:  max_{R1out} sigma n_c.z - min_{R2out} sigma n_c.z + eps_n*Dg + (3/4)(eps1+eps2) < c_n^c,  Dg >= |dz|_2.
"""
from fractions import Fraction as Fr
from math import isqrt

V = Fr(11689, 2500); s = Fr(3937, 4000); d = V - 4*s; gam = V - 4; D = s + d
C = [(k*s + d, (k+1)*s) for k in range(4)]
Bw = [(i + gam, Fr(i+1)) for i in range(4)]
assert d == Fr(3693, 5000) and gam == Fr(1689, 2500) and D == Fr(34457, 20000)
# rational lower bound q2 < sqrt2 and upper bound q2u > sqrt2 (integer-certified)
q2 = Fr(141421356, 100000000); assert q2*q2 < 2
q2u = Fr(141421357, 100000000); assert q2u*q2u > 2
UMAX = Fr(41422, 100000)        # tan(pi/8)=0.414213..., so theta(UMAX) slightly > pi/4 (harmless: w symmetric about pi/4)
assert 2*UMAX/(1-UMAX*UMAX) > 1  # tan(theta(UMAX)) > 1  => theta(UMAX) > pi/4
_u45 = Fr(41421, 100000); assert 2*_u45/(1-_u45*_u45) < 1  # theta(_u45) < pi/4

def frame_of_u(u):
    u = Fr(u); den = 1 + u*u
    return (1 - u*u)/den, 2*u/den          # (cos theta, sin theta), theta = 2 atan u

def w_of_u(u):
    c, sn = frame_of_u(u); return abs(c) + abs(sn)

def f_of_w(w):
    return w - gam*(w*w - 1)

def sqrt_upper(q):
    """rational upper bound for sqrt(q), q>=0 rational"""
    q = Fr(q); p, r = q.numerator, q.denominator
    return Fr(isqrt(p*r) + 1, r)

def angle_halfwidth(u_lo, u_hi):
    """rational eps >= max(theta(u_hi)-theta(u_c), theta(u_c)-theta(u_lo)), u_c midpoint. Uses atan x <= x (x>=0),
    atan b - atan a = atan((b-a)/(1+ab)) for ab > -1."""
    u_c = (u_lo + u_hi)/2
    e1 = 2*(u_hi - u_c)/(1 + u_hi*u_c); e2 = 2*(u_c - u_lo)/(1 + u_c*u_lo)
    assert 1 + u_hi*u_c > 0 and 1 + u_c*u_lo > 0
    return u_c, max(e1, e2)

def w_bounds(u_lo, u_hi):
    """(w_min, w_max_or_None, f_min, f_max) valid for all theta in [theta(u_lo), theta(u_hi)] subset [-pi/4-tiny, pi/4+tiny].
    w(theta)=cos|theta|+sin|theta| is increasing in |theta| on [0,pi/4], symmetric about pi/4 (w(pi/4+x)=w(pi/4-x)),
    so on the interval the min of w is at the point of smallest |theta| (0 if the interval contains 0) provided
    |theta| <= pi/2 - min|theta| which holds here since |theta| <= pi/4 + 0.0006 and ... (checked: max |theta| <= theta(UMAX) < pi/2 - theta(UMAX)).
    w_max: if the interval contains +-pi/4 (|u| passes _u45) then w_max = sqrt2 (use q2u), else max at the endpoint of largest |u|.
    f = w - gam(w^2-1) is decreasing in w on [1,sqrt2] (f' = 1-2 gam w < 0)."""
    assert -UMAX <= u_lo < u_hi <= UMAX
    if u_lo <= 0 <= u_hi:
        w_min = Fr(1)
    else:
        w_min = min(w_of_u(u_lo), w_of_u(u_hi))
    amax = max(abs(u_lo), abs(u_hi)); amin = min(abs(u_lo), abs(u_hi)) if not (u_lo <= 0 <= u_hi) else Fr(0)
    contains45 = (amax >= _u45)
    if contains45:
        w_max_upper = q2u            # w <= sqrt2 < q2u; f_min = f(sqrt2) = sqrt2 - gam > q2 - gam
        f_min = q2 - gam
    else:
        w_max_upper = max(w_of_u(u_lo), w_of_u(u_hi))
        f_min = f_of_w(w_max_upper)
    f_max = f_of_w(w_min)
    return w_min, w_max_upper, f_min, f_max

# ---------------- planar exact geometry ----------------
def class_rects(k, r):
    rects = []
    for i in range(4):
        if i == k: continue
        for j in range(4): rects.append((C[i][0], C[i][1], Bw[j][0], Bw[j][1]))
    for i in range(4):
        for j in range(4):
            if j == r: continue
            rects.append((Bw[i][0], Bw[i][1], C[j][0], C[j][1]))
    assert len(rects) == 24
    return rects

def octagon_hp(rect, c, sn, rho):
    """open octagon rect (+) int(rho*Q) as half-planes n.z < b (8 normals: axes and square normals u=(c,sn), v=(-sn,c))."""
    (x1, x2, y1, y2) = rect; cx = (x1+x2)/2; cy = (y1+y2)/2; hx = (x2-x1)/2; hy = (y2-y1)/2
    u = (c, sn); v = (-sn, c); hp = []
    for n in ((Fr(1), Fr(0)), (Fr(-1), Fr(0)), (Fr(0), Fr(1)), (Fr(0), Fr(-1)), u, (-u[0], -u[1]), v, (-v[0], -v[1])):
        hR = abs(n[0])*hx + abs(n[1])*hy
        hQ = rho*(abs(n[0]*u[0] + n[1]*u[1]) + abs(n[0]*v[0] + n[1]*v[1]))/2
        hp.append((n, n[0]*cx + n[1]*cy + hR + hQ))
    return hp

def line_inter(l1, l2):
    (a1, b1), c1 = l1; (a2, b2), c2 = l2
    det = a1*b2 - a2*b1
    if det == 0: return None
    return ((c1*b2 - c2*b1)/det, (a1*c2 - a2*c1)/det)

class RegionOut:
    """R_out = Box_out \\ union(open octagons); supports exact max of linear functionals."""
    def __init__(self, k, r, u_c, rho, w_min, w_max_upper, f_min):
        self.k, self.r = k, r
        c, sn = frame_of_u(u_c); self.c, self.sn = c, sn
        lo_x = max(w_min/2, k*s + f_min/2); hi_x = min(V - w_min/2, (k+1)*s + d - f_min/2)
        lo_y = max(w_min/2, r*s + f_min/2); hi_y = min(V - w_min/2, (r+1)*s + d - f_min/2)
        self.box = (lo_x, hi_x, lo_y, hi_y)
        self.empty = (lo_x > hi_x) or (lo_y > hi_y)
        self.W = [((Fr(1), Fr(0)), hi_x), ((Fr(-1), Fr(0)), -lo_x), ((Fr(0), Fr(1)), hi_y), ((Fr(0), Fr(-1)), -lo_y)]
        self.octs = []
        reach = w_max_upper/2
        # No-double-poke lemma (SAME_CELL.tex, Lemma 2): for k,r in {1,2} a remaining square cannot poke into two adjacent
        # pinned bands at a corner. In centre space this forbids the four open quadrants below (w >= w_min makes them inner sets).
        if not self.empty and k in (1, 2) and r in (1, 2):
            xl = k*s + w_min/2; xr = (k+1)*s + d - w_min/2; yb = r*s + w_min/2; yt = (r+1)*s + d - w_min/2
            one, zero = Fr(1), Fr(0)
            self.octs.append([((Fr(-1), zero), -xr), ((zero, Fr(-1)), -yt)])                                          # x > xr, y > yt
            self.octs.append([((one, zero), xl), ((zero, one), yb)])                                                  # x < xl, y < yb
            self.octs.append([((one, zero), xl), ((zero, Fr(-1)), -yt)])                                              # x < xl, y > yt
            self.octs.append([((Fr(-1), zero), -xr), ((zero, one), yb)])                                              # x > xr, y < yb
        if not self.empty:
            for rect in class_rects(k, r):
                (x1, x2, y1, y2) = rect
                if x2 <= lo_x - reach or x1 >= hi_x + reach or y2 <= lo_y - reach or y1 >= hi_y + reach:
                    continue      # cannot meet any square with centre in the box (open rect vs closed square): safe to drop (only weakens R_out)
                self.octs.append(octagon_hp(rect, c, sn, rho))
        self.verts = None
    def in_closed_box(self, p):
        return all(n[0]*p[0] + n[1]*p[1] <= b for (n, b) in self.W)
    def covered(self, p):
        for o in self.octs:
            if all(n[0]*p[0] + n[1]*p[1] < b for (n, b) in o): return True
        return False
    def compute_vertices(self):
        lines = list(self.W)
        for o in self.octs: lines.extend(o)
        pts = set()
        m = len(lines)
        for i in range(m):
            for j in range(i+1, m):
                p = line_inter(lines[i], lines[j])
                if p is not None and self.in_closed_box(p): pts.add(p)
        self.cands = list(pts)
        self.nlines = m
    def support(self, n):
        """max over R_out of n.z, or None if R_out empty (no uncovered candidate). Exact."""
        if self.empty: return None
        if self.verts is None:
            self.compute_vertices(); self.verts = {}
        vals = sorted(((n[0]*p[0] + n[1]*p[1]), p) for p in self.cands)
        for val, p in reversed(vals):
            if p in self.verts:
                unc = self.verts[p]
            else:
                unc = not self.covered(p); self.verts[p] = unc
            if unc: return val
        return None

def robust_test(k, r, u1lo, u1hi, u2lo, u2hi, verbose=False):
    """Exact robust exclusion test on the angle box. Returns (excluded: bool, info dict)."""
    u1c, e1 = angle_halfwidth(u1lo, u1hi); u2c, e2 = angle_halfwidth(u2lo, u2hi)
    wmin1, wmax1, fmin1, fmax1 = w_bounds(u1lo, u1hi); wmin2, wmax2, fmin2, fmax2 = w_bounds(u2lo, u2hi)
    info = {'u1': (u1lo, u1hi), 'u2': (u2lo, u2hi), 'eps': (e1, e2)}
    if fmax1 + fmax2 <= D:
        info['status'] = 'F<=D'; return True, info
    rho1 = 1/(1 + e1); rho2 = 1/(1 + e2)
    R1 = RegionOut(k, r, u1c, rho1, wmin1, wmax1, fmin1); R2 = RegionOut(k, r, u2c, rho2, wmin2, wmax2, fmin2)
    if R1.empty or R2.empty:
        info['status'] = 'emptybox'; return True, info
    # Dg >= |z1 - z2|_2 over the two boxes
    dx = max(R1.box[1] - R2.box[0], R2.box[1] - R1.box[0]); dy = max(R1.box[3] - R2.box[2], R2.box[3] - R1.box[2])
    dx = max(dx, 0); dy = max(dy, 0)
    Dg = sqrt_upper(dx*dx + dy*dy)
    c1, s1 = R1.c, R1.sn; c2, s2 = R2.c, R2.sn
    cosD = c1*c2 + s1*s2; sinD = s1*c2 - c1*s2
    Wc = abs(cosD) + abs(sinD)
    cn = Fr(1, 2) + Wc/2 - Fr(3, 4)*(e1 + e2)
    normals = [('u1', (c1, s1), e1), ('v1', (-s1, c1), e1), ('u2', (c2, s2), e2), ('v2', (-s2, c2), e2)]
    worst = None
    for name, n, en in normals:
        for sg in (1, -1):
            nn = (sg*n[0], sg*n[1])
            m1 = R1.support(nn)
            if m1 is None: info['status'] = 'R1empty'; return True, info
            m2 = R2.support((-nn[0], -nn[1]))
            if m2 is None: info['status'] = 'R2empty'; return True, info
            lhs = m1 + m2 + en*Dg          # max n.z1 - min n.z2 = max n.z1 + max (-n).z2
            margin = cn - lhs
            if worst is None or margin < worst[0]: worst = (margin, name, sg)
            if margin <= 0:
                info['status'] = 'FAIL'; info['worst'] = worst; return False, info
    info['status'] = 'OK'; info['worst'] = worst
    return True, info

if __name__ == "__main__":
    import time, sys
    t0 = time.time()
    # smoke test: a small box around (t1=1 deg, t2=44 deg) in cell (0,1)
    import math
    u1 = Fr(math.tan(math.radians(1.0)/2)).limit_denominator(10**6); u2 = Fr(math.tan(math.radians(44.0)/2)).limit_denominator(10**6)
    h = Fr(1, 4000)
    ok, info = robust_test(0, 1, u1-h, u1+h, -u2-h, -u2+h)
    print(ok, {kk: (str(v) if not isinstance(v, tuple) else [str(x) for x in v]) for kk, v in info.items()})
    print("float worst margin", float(info['worst'][0]) if 'worst' in info else None, "eps", [float(e) for e in info['eps']])
    print("time", time.time()-t0)
