"""Own exact (fractions.Fraction) point kernel for the SC1 individual-condition relaxation at FIXED exact orientations.
Written for resolver sc1-audit-f1; imports nothing from the producer (family-B) or from the sc1-audit worker.

Relaxation (SAME_CELL.tex, Sec. 1), cell (k,r), square j with Pythagorean frame (c_j,s_j) = ((1-u^2)/(1+u^2), 2u/(1+u^2)):
  w = |c|+|s|, f = w - gamma (w^2-1);
  (I1) containment      z in [w/2, V-w/2]^2                       (closed)
  (I2) eq:box           x in [ks+f/2,(k+1)s+d-f/2], y in [rs+f/2,(r+1)s+d-f/2]   (closed)
  (I3) 24 rectangles    z notin R (+) int Q_theta for R = C_k' x B_i (k'!=k), B_i x C_l (l!=r)   (open octagons removed)
  (I4) Lemma 2 (k,r in {1,2}): z notin the four open quadrants {x>(k+1)s+d-w/2, y>(r+1)s+d-w/2}, {x<ks+w/2, y<rs+w/2},
       {x<ks+w/2, y>(r+1)s+d-w/2}, {x>(k+1)s+d-w/2, y<rs+w/2}   (exact w, no enclosure).
Region = closed box minus finitely many open convex polygons. Every relatively open face of the arrangement of all
boundary lines lies entirely inside or outside each closed/open half-plane, so the region is a union of faces, all inside
the (bounded) box; the max of a linear functional over it is attained at an arrangement vertex lying in the region.
Hence support(n) = max over region vertices (exact). Branch (n,sigma), n a unit edge normal of Q1 or Q2:
  margin = c_n - (max_{R1} sigma n.z1 - min_{R2} sigma n.z2),  c_n = 1/2 + W/2,  W = |cos D|+|sin D|, D = theta1-theta2.
All margins > 0  <=>  no pair (z1,z2) in R1 x R2 with interior-disjoint squares (SAT: disjoint interiors of two convex
polygons <=> some edge normal separates, i.e. sigma n.(z1-z2) >= h_Q1(n)+h_Q2(n) = c_n).
Some margin <= 0 => the maximising/minimising vertices form an explicit separated pair (checked independently below).
No floating point enters any decision; floats are printed for the eye only.
"""
from fractions import Fraction as Fr

V = Fr(11689, 2500); s = Fr(3937, 4000); d = V - 4 * s; gam = V - 4; D = s + d
C = [(k * s + d, (k + 1) * s) for k in range(4)]
B = [(i + gam, Fr(i + 1)) for i in range(4)]
assert d == Fr(3693, 5000) and gam == Fr(1689, 2500) and D == Fr(34457, 20000)
ONE, ZERO = Fr(1), Fr(0)


def frame(u):
    u = Fr(u); den = 1 + u * u
    c, sn = (1 - u * u) / den, 2 * u / den
    assert c * c + sn * sn == 1
    return c, sn


def wf(c, sn):
    w = abs(c) + abs(sn)
    return w, w - gam * (w * w - 1)


def rects(k, r):
    out = []
    for kk in range(4):
        if kk != k:
            for i in range(4):
                out.append(((C[kk][0], C[kk][1], B[i][0], B[i][1]), 'C%d x B%d' % (kk, i)))
    for l in range(4):
        if l != r:
            for i in range(4):
                out.append(((B[i][0], B[i][1], C[l][0], C[l][1]), 'B%d x C%d' % (i, l)))
    assert len(out) == 24
    return out


def octagon(rect, c, sn):
    """open octagon rect (+) int Q_theta as strict half-planes m.z < b (edge normals of both summands)."""
    x1, x2, y1, y2 = rect
    corners = ((x1, y1), (x1, y2), (x2, y1), (x2, y2))
    a1 = (c, sn); a2 = (-sn, c)
    hps = []
    for m in ((ONE, ZERO), (-ONE, ZERO), (ZERO, ONE), (ZERO, -ONE), a1, (-a1[0], -a1[1]), a2, (-a2[0], -a2[1])):
        hR = max(m[0] * p[0] + m[1] * p[1] for p in corners)
        hQ = (abs(m[0] * a1[0] + m[1] * a1[1]) + abs(m[0] * a2[0] + m[1] * a2[1])) / 2
        hps.append((m, hR + hQ))
    return hps


class Region:
    def __init__(self, k, r, u, use_rects=True, use_l2=True):
        self.k, self.r = k, r
        self.c, self.sn = frame(u)
        self.w, self.f = wf(self.c, self.sn)
        w, f = self.w, self.f
        lox = max(w / 2, k * s + f / 2); hix = min(V - w / 2, (k + 1) * s + d - f / 2)
        loy = max(w / 2, r * s + f / 2); hiy = min(V - w / 2, (r + 1) * s + d - f / 2)
        self.box = (lox, hix, loy, hiy)
        self.empty = lox > hix or loy > hiy
        self.closed = [((ONE, ZERO), hix), ((-ONE, ZERO), -lox), ((ZERO, ONE), hiy), ((ZERO, -ONE), -loy)]
        self.opens = []          # (label, [strict half-planes])
        if use_l2 and k in (1, 2) and r in (1, 2):
            xl = k * s + w / 2; xr = (k + 1) * s + d - w / 2; yb = r * s + w / 2; yt = (r + 1) * s + d - w / 2
            self.opens.append(('L2 upper-right', [((-ONE, ZERO), -xr), ((ZERO, -ONE), -yt)]))
            self.opens.append(('L2 lower-left', [((ONE, ZERO), xl), ((ZERO, ONE), yb)]))
            self.opens.append(('L2 upper-left', [((ONE, ZERO), xl), ((ZERO, -ONE), -yt)]))
            self.opens.append(('L2 lower-right', [((-ONE, ZERO), -xr), ((ZERO, ONE), yb)]))
        if use_rects:
            for rect, lab in rects(k, r):
                self.opens.append((lab, octagon(rect, self.c, self.sn)))   # all 24 kept (no dropping)
        self._verts = None

    def in_box(self, p):
        return all(m[0] * p[0] + m[1] * p[1] <= b for m, b in self.closed)

    def covering(self, p):
        return [lab for lab, hps in self.opens if all(m[0] * p[0] + m[1] * p[1] < b for m, b in hps)]

    def vertices(self):
        if self._verts is None:
            lines = list(self.closed)
            for _, hps in self.opens:
                lines.extend(hps)
            # drop duplicate lines (same normal and offset) to save time; harmless
            uniq = list(dict.fromkeys(lines))
            pts = set()
            for i in range(len(uniq)):
                (a1, b1), c1 = uniq[i]
                for j in range(i + 1, len(uniq)):
                    (a2, b2), c2 = uniq[j]
                    det = a1 * b2 - a2 * b1
                    if det == 0:
                        continue
                    p = ((c1 * b2 - c2 * b1) / det, (a1 * c2 - a2 * c1) / det)
                    if self.in_box(p):
                        pts.add(p)
            self._verts = [p for p in pts if not self.covering(p)] if not self.empty else []
        return self._verts

    def argmax(self, n):
        vs = self.vertices()
        if not vs:
            return None, None
        best = max(vs, key=lambda p: n[0] * p[0] + n[1] * p[1])
        return n[0] * best[0] + n[1] * best[1], best


def branch_margins(k, r, u1, u2, use_rects=True, use_l2=True):
    R1 = Region(k, r, u1, use_rects, use_l2); R2 = Region(k, r, u2, use_rects, use_l2)
    c1, s1, c2, s2 = R1.c, R1.sn, R2.c, R2.sn
    cosD = c1 * c2 + s1 * s2; sinD = s1 * c2 - c1 * s2
    cn = Fr(1, 2) + (abs(cosD) + abs(sinD)) / 2
    F = R1.f + R2.f
    res = []
    for name, n in (('n1', (c1, s1)), ('m1', (-s1, c1)), ('n2', (c2, s2)), ('m2', (-s2, c2))):
        for sg in (1, -1):
            nn = (sg * n[0], sg * n[1])
            M1, z1 = R1.argmax(nn)
            M2, z2 = R2.argmax((-nn[0], -nn[1]))
            if M1 is None or M2 is None:
                res.append((None, name, sg, None, None)); continue
            res.append((cn - (M1 + M2), name, sg, z1, z2))   # max nn.z1 - min nn.z2 = M1 + M2
    return {'R1': R1, 'R2': R2, 'cn': cn, 'F': F, 'regime': F > D, 'branches': res,
            'min_margin': min((b[0] for b in res if b[0] is not None), default=None)}


# ---------------- independent verification of an explicit pair (no use of Region) ----------------
def sq_vertices(z, c, sn):
    a1 = (c / 2, sn / 2); a2 = (-sn / 2, c / 2)
    return [(z[0] + e1 * a1[0] + e2 * a2[0], z[1] + e1 * a1[1] + e2 * a2[1]) for e1, e2 in ((1, 1), (-1, 1), (-1, -1), (1, -1))]


def area(poly):
    n = len(poly)
    if n < 3:
        return Fr(0)
    return abs(sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))) / 2


def clip(poly, clipper):
    """Sutherland-Hodgman: poly intersected with the convex polygon clipper (both counter-clockwise or both clockwise-safe)."""
    # orient clipper counter-clockwise
    sa = sum(clipper[i][0] * clipper[(i + 1) % len(clipper)][1] - clipper[(i + 1) % len(clipper)][0] * clipper[i][1]
             for i in range(len(clipper)))
    if sa < 0:
        clipper = clipper[::-1]
    out = list(poly)
    for i in range(len(clipper)):
        A = clipper[i]; Bp = clipper[(i + 1) % len(clipper)]
        inside = lambda P: (Bp[0] - A[0]) * (P[1] - A[1]) - (Bp[1] - A[1]) * (P[0] - A[0]) >= 0
        def inter(P, Q):
            a1 = Bp[1] - A[1]; b1 = A[0] - Bp[0]; c1 = a1 * A[0] + b1 * A[1]
            a2 = Q[1] - P[1]; b2 = P[0] - Q[0]; c2 = a2 * P[0] + b2 * P[1]
            det = a1 * b2 - a2 * b1
            return ((c1 * b2 - c2 * b1) / det, (a1 * c2 - a2 * c1) / det)
        inp = out; out = []
        if not inp:
            break
        for j in range(len(inp)):
            P = inp[j]; Q = inp[(j + 1) % len(inp)]
            if inside(Q):
                if not inside(P):
                    out.append(inter(P, Q))
                out.append(Q)
            elif inside(P):
                out.append(inter(P, Q))
    return out


def verify_pair(k, r, u1, u2, z1, z2, need_rects, need_l2):
    """Independent exact check of an explicit pair. Returns dict of facts."""
    out = {}
    sq = []
    for u, z in ((u1, z1), (u2, z2)):
        c, sn = frame(u); w, f = wf(c, sn); P = sq_vertices(z, c, sn)
        facts = {}
        facts['contained'] = all(0 <= p[0] <= V and 0 <= p[1] <= V for p in P)
        facts['eq_box'] = (k * s <= z[0] - f / 2 and z[0] + f / 2 <= (k + 1) * s + d and
                           r * s <= z[1] - f / 2 and z[1] + f / 2 <= (r + 1) * s + d)
        hit = []
        for rect, lab in rects(k, r):
            x1, x2, y1, y2 = rect
            if area(clip(P, [(x1, y1), (x2, y1), (x2, y2), (x1, y2)])) > 0:
                hit.append(lab)
        facts['rects_hit'] = hit
        if k in (1, 2) and r in (1, 2):
            x, y = z
            pokes = [(x + w / 2 > (k + 1) * s + d and y + w / 2 > (r + 1) * s + d),
                     (x - w / 2 < k * s and y - w / 2 < r * s),
                     (x - w / 2 < k * s and y + w / 2 > (r + 1) * s + d),
                     (x + w / 2 > (k + 1) * s + d and y - w / 2 < r * s)]
            facts['double_poke'] = any(pokes)
        sq.append(P); out['Q%d' % (len(sq))] = facts
    out['overlap_area'] = area(clip(sq[0], sq[1]))
    out['interiors_disjoint'] = out['overlap_area'] == 0
    c1, s1 = frame(u1); c2, s2 = frame(u2)
    out['F_minus_D'] = wf(c1, s1)[1] + wf(c2, s2)[1] - D
    return out
