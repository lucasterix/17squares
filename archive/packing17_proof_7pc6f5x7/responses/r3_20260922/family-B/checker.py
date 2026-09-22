"""INDEPENDENT CHECKER for the same-cell certificates (imports nothing from exact_core; different vertex enumeration).
For each cell file cert_k{k}r{r}.jsonl:
 (T) the leaves tile [-UMAX,UMAX]^2 exactly (area identity + pairwise interior-disjointness), all statuses in {OK, F<=D, emptybox, R1empty, R2empty};
 (L) every leaf is re-verified with exact rationals:
     F<=D   : f_max(Theta1)+f_max(Theta2) <= D
     OK/...: for all 8 SAT branches, max_{R1out} n.z1 - min_{R2out} n.z2 + eps_n*Dg + (3/4)(eps1+eps2) < 1/2 + W(Delta_c)/2,
             where R_out = closed Box_out minus open shrunk octagons; the maximum is computed over region vertices enumerated
             as (box corners) u (octagon vertices) u (segment-segment intersections of octagon/box edges), filtered to uncovered points.
Prints done/total per cell; exits nonzero on any failure."""
import sys, json
from fractions import Fraction as Fr
from math import isqrt

V = Fr(11689, 2500); s = Fr(3937, 4000); d = V - 4*s; gam = V - 4; D = s + d
UMAX = Fr(41422, 100000); U45 = Fr(41421, 100000)
SQ2_LO = Fr(141421356, 100000000); SQ2_HI = Fr(141421357, 100000000)
assert SQ2_LO**2 < 2 < SQ2_HI**2
assert 2*UMAX/(1-UMAX**2) > 1 and 2*U45/(1-U45**2) < 1

def frame(u):
    den = 1 + u*u; return (1 - u*u)/den, 2*u/den
def wval(u):
    c, sn = frame(u); return abs(c) + abs(sn)
def fval(w): return w - gam*(w*w - 1)
def sqrt_up(q):
    p, r = q.numerator, q.denominator; return Fr(isqrt(p*r) + 1, r)

def interval_data(ulo, uhi):
    uc = (ulo + uhi)/2
    assert 1 + uhi*uc > 0 and 1 + uc*ulo > 0
    eps = max(2*(uhi - uc)/(1 + uhi*uc), 2*(uc - ulo)/(1 + uc*ulo))
    wmin = Fr(1) if ulo <= 0 <= uhi else min(wval(ulo), wval(uhi))
    if max(abs(ulo), abs(uhi)) >= U45:
        wmax = SQ2_HI; fmin = SQ2_LO - gam
    else:
        wmax = max(wval(ulo), wval(uhi)); fmin = fval(wmax)
    fmax = fval(wmin)
    return uc, eps, wmin, wmax, fmin, fmax

def rects(k, r):
    Cb = [(i*s + d, (i+1)*s) for i in range(4)]; Bb = [(i + gam, Fr(i+1)) for i in range(4)]
    out = []
    for i in range(4):
        for j in range(4):
            if i != k: out.append((Cb[i][0], Cb[i][1], Bb[j][0], Bb[j][1]))
            if j != r: out.append((Bb[i][0], Bb[i][1], Cb[j][0], Cb[j][1]))
    return out

def hp_octagon(rect, c, sn, rho):
    x1, x2, y1, y2 = rect; u = (c, sn); v = (-sn, c); hp = []
    for n in [(Fr(1), Fr(0)), (Fr(0), Fr(1)), (Fr(-1), Fr(0)), (Fr(0), Fr(-1)), u, v, (-u[0], -u[1]), (-v[0], -v[1])]:
        hr = max(n[0]*x1, n[0]*x2) + max(n[1]*y1, n[1]*y2)      # support of the rectangle
        hq = rho*(abs(n[0]*u[0] + n[1]*u[1]) + abs(n[0]*v[0] + n[1]*v[1]))/2
        hp.append((n, hr + hq))
    return hp

def isect(l1, l2):
    (a1, b1), c1 = l1; (a2, b2), c2 = l2; det = a1*b2 - a2*b1
    if det == 0: return None
    return ((c1*b2 - c2*b1)/det, (a1*c2 - a2*c1)/det)

def poly_vertices(hp):
    """vertices of the closed convex polygon {n.z <= b}: pairwise line intersections satisfying all constraints, ordered CCW."""
    pts = set()
    for i in range(len(hp)):
        for j in range(i+1, len(hp)):
            p = isect(hp[i], hp[j])
            if p is not None and all(n[0]*p[0] + n[1]*p[1] <= b for (n, b) in hp): pts.add(p)
    pts = list(pts)
    if len(pts) < 3: return pts
    cx = sum(p[0] for p in pts)/len(pts); cy = sum(p[1] for p in pts)/len(pts)
    def half(p):  # exact angular ordering about centroid
        x, y = p[0]-cx, p[1]-cy
        return 0 if (y > 0 or (y == 0 and x > 0)) else 1
    import functools
    def cmp(p, q):
        hp_, hq_ = half(p), half(q)
        if hp_ != hq_: return -1 if hp_ < hq_ else 1
        cr = (p[0]-cx)*(q[1]-cy) - (p[1]-cy)*(q[0]-cx)
        return -1 if cr > 0 else (1 if cr < 0 else 0)
    pts.sort(key=functools.cmp_to_key(cmp))
    return pts

def seg_isect(p1, p2, q1, q2):
    """intersection point of closed segments p1p2 and q1q2 if they cross at a single point (non-parallel), else None."""
    r = (p2[0]-p1[0], p2[1]-p1[1]); q = (q2[0]-q1[0], q2[1]-q1[1])
    den = r[0]*q[1] - r[1]*q[0]
    if den == 0: return None
    w = (q1[0]-p1[0], q1[1]-p1[1])
    t = (w[0]*q[1] - w[1]*q[0])/den; uu = (w[0]*r[1] - w[1]*r[0])/den
    if 0 <= t <= 1 and 0 <= uu <= 1: return (p1[0] + t*r[0], p1[1] + t*r[1])
    return None

class Region:
    def __init__(self, k, r, uc, rho, wmin, wmax, fmin):
        self.c, self.sn = frame(uc)
        lox = max(wmin/2, k*s + fmin/2); hix = min(V - wmin/2, (k+1)*s + d - fmin/2)
        loy = max(wmin/2, r*s + fmin/2); hiy = min(V - wmin/2, (r+1)*s + d - fmin/2)
        self.box = (lox, hix, loy, hiy); self.empty = lox > hix or loy > hiy
        self.octs = [hp_octagon(rc, self.c, self.sn, rho) for rc in rects(k, r)] if not self.empty else []
        self.quads = []
        if not self.empty and k in (1, 2) and r in (1, 2):
            # Lemma (no double poke, interior cells): forbidden open quadrants in centre space, inner for all theta since w>=wmin
            xl = k*s + wmin/2; xr = (k+1)*s + d - wmin/2; yb = r*s + wmin/2; yt = (r+1)*s + d - wmin/2
            self.quads = [(('gt', xr), ('gt', yt)), (('lt', xl), ('lt', yb)), (('lt', xl), ('gt', yt)), (('gt', xr), ('lt', yb))]
        self.cands = None
    def in_quad(self, p):
        for (cx, vx), (cy, vy) in self.quads:
            okx = p[0] > vx if cx == 'gt' else p[0] < vx
            oky = p[1] > vy if cy == 'gt' else p[1] < vy
            if okx and oky: return True
        return False
    def inbox(self, p):
        lox, hix, loy, hiy = self.box; return lox <= p[0] <= hix and loy <= p[1] <= hiy
    def covered(self, p):
        return any(all(n[0]*p[0] + n[1]*p[1] < b for (n, b) in o) for o in self.octs)
    def candidates(self):
        if self.cands is not None: return self.cands
        lox, hix, loy, hiy = self.box
        corners = [(lox, loy), (hix, loy), (hix, hiy), (lox, hiy)]
        segs = [(corners[i], corners[(i+1) % 4]) for i in range(4)]
        pts = set(corners)
        polys = []
        for o in self.octs:
            vs = poly_vertices(o)
            # skip octagons entirely outside the (slightly enlarged) box? keep all: correctness does not depend on it
            polys.append(vs)
            for p in vs: pts.add(p)
            m = len(vs)
            if m >= 2:
                for i in range(m): segs.append((vs[i], vs[(i+1) % m]))
        for i in range(len(segs)):
            for j in range(i+1, len(segs)):
                p = seg_isect(segs[i][0], segs[i][1], segs[j][0], segs[j][1])
                if p is not None: pts.add(p)
        # quadrant boundary lines also create region vertices: add intersections of the quadrant edges with all segments
        if self.quads:
            lox, hix, loy, hiy = self.box
            qlines = []
            for (cx, vx), (cy, vy) in self.quads:
                qlines.append(((vx, loy - 1), (vx, hiy + 1))); qlines.append(((lox - 1, vy), (hix + 1, vy)))
            extra = set()
            for (q1, q2) in qlines:
                for (p1, p2) in segs:
                    p = seg_isect(q1, q2, p1, p2)
                    if p is not None: extra.add(p)
                for (q3, q4) in qlines:
                    p = seg_isect(q1, q2, q3, q4)
                    if p is not None: extra.add(p)
            pts |= extra
        self.cands = [p for p in pts if self.inbox(p) and not self.covered(p) and not self.in_quad(p)]
        return self.cands
    def support(self, n):
        cs = self.candidates()
        if not cs: return None
        return max(n[0]*p[0] + n[1]*p[1] for p in cs)

def verify_leaf(k, r, u1, u2):
    (u1lo, u1hi), (u2lo, u2hi) = u1, u2
    uc1, e1, wmin1, wmax1, fmin1, fmax1 = interval_data(u1lo, u1hi)
    uc2, e2, wmin2, wmax2, fmin2, fmax2 = interval_data(u2lo, u2hi)
    if fmax1 + fmax2 <= D: return True, 'F<=D'
    R1 = Region(k, r, uc1, 1/(1+e1), wmin1, wmax1, fmin1); R2 = Region(k, r, uc2, 1/(1+e2), wmin2, wmax2, fmin2)
    if R1.empty or R2.empty: return True, 'emptybox'
    if not R1.candidates(): return True, 'R1empty'
    if not R2.candidates(): return True, 'R2empty'
    dx = max(R1.box[1]-R2.box[0], R2.box[1]-R1.box[0], 0); dy = max(R1.box[3]-R2.box[2], R2.box[3]-R1.box[2], 0)
    Dg = sqrt_up(dx*dx + dy*dy)
    c1, s1 = R1.c, R1.sn; c2, s2 = R2.c, R2.sn
    Wc = abs(c1*c2 + s1*s2) + abs(s1*c2 - c1*s2)
    cn = Fr(1, 2) + Wc/2 - Fr(3, 4)*(e1 + e2)
    worst = None
    for n, en in (((c1, s1), e1), ((-s1, c1), e1), ((c2, s2), e2), ((-s2, c2), e2)):
        for sg in (1, -1):
            nn = (sg*n[0], sg*n[1])
            lhs = R1.support(nn) + R2.support((-nn[0], -nn[1])) + en*Dg
            m = cn - lhs
            if worst is None or m < worst: worst = m
            if m <= 0: return False, 'FAIL'
    return True, 'OK'

def check_tiling(leaves):
    boxes = [(Fr(L['u1'][0]), Fr(L['u1'][1]), Fr(L['u2'][0]), Fr(L['u2'][1])) for L in leaves]
    area = sum((b-a)*(e-c) for (a, b, c, e) in boxes)
    if area != (2*UMAX)**2: return False, f"area {area} != {(2*UMAX)**2}"
    for (a, b, c, e) in boxes:
        if not (-UMAX <= a < b <= UMAX and -UMAX <= c < e <= UMAX): return False, "box outside domain"
    boxes.sort()
    for i in range(len(boxes)):
        a, b, c, e = boxes[i]
        for j in range(i+1, len(boxes)):
            a2, b2, c2, e2 = boxes[j]
            if a2 >= b: break
            if a2 < b and a < b2 and c2 < e and c < e2: return False, f"overlap {boxes[i]} {boxes[j]}"
    return True, "tiling OK (area identity + pairwise interior-disjoint)"

if __name__ == "__main__":
    import time
    files = sys.argv[1:]
    allok = True
    for fn in files:
        t0 = time.time()
        leaves = [json.loads(l) for l in open(fn)]
        k, r = leaves[0]['k'], leaves[0]['r']
        assert all(L['k'] == k and L['r'] == r for L in leaves)
        ok, msg = check_tiling(leaves)
        print(f"{fn}: {len(leaves)} leaves; tiling: {msg}", flush=True)
        allok &= ok
        bad = 0; done = 0; statuses = {}
        for L in leaves:
            if L['status'] == 'UNRESOLVED': bad += 1; continue
            u1 = (Fr(L['u1'][0]), Fr(L['u1'][1])); u2 = (Fr(L['u2'][0]), Fr(L['u2'][1]))
            okL, st = verify_leaf(k, r, u1, u2)
            statuses[st] = statuses.get(st, 0) + 1
            if not okL: bad += 1; print("  LEAF FAILED:", L)
            done += 1
        print(f"  verified {done}/{len(leaves)} leaves, failures {bad}, statuses {statuses}, {time.time()-t0:.1f}s", flush=True)
        allok &= (bad == 0 and done == len(leaves))
    print("ALL CHECKS PASSED" if allok else "CHECKS FAILED")
    sys.exit(0 if allok else 1)
