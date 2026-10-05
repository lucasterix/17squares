s=open('sweep.py').read()
old_start=s.index('def legal_point_in_cell(')
old_end=s.index("    return None\n", old_start)+len("    return None\n")
new='''def legal_point_in_cell(cell, th, L, r, box=None, forbid=None, b=None, n=7, conservative=True):
    """Return a placement representing the open arrangement cell `cell`=(sa,sb,vl,vr)
    (rotated coords) that intersects the closed legal centre region.  Prefers a legal
    interior point; if the legal part of the cell has no interior sample, returns a point
    of the open cell next to the legal region (possibly illegal by ~1e-12), which is the
    conservative choice for certificate construction.  None if the cell misses the region."""
    c, s = np.cos(th), np.sin(th)
    sa, sb, vl, vr = cell
    xl, xh, yl, yh = r, L - r, r, L - r
    if box is not None:
        xl = max(xl, box[0]); xh = min(xh, box[1]); yl = max(yl, box[2]); yh = min(yh, box[3])
    fr = np.linspace(0.02, 0.98, n)
    def ok_forbid(cu, cv):
        if forbid is None or not len(forbid):
            return True
        fu = c * forbid[:, 0] + s * forbid[:, 1] - cu; fv = -s * forbid[:, 0] + c * forbid[:, 1] - cv
        return not np.any((np.abs(fu) < 0.5) & (np.abs(fv) < 0.5))
    for a in fr:
        for bb in fr:
            cu = sa + a * (sb - sa); cv = vl + bb * (vr - vl)
            x = c * cu - s * cv; y = s * cu + c * cv
            if xl <= x <= xh and yl <= y <= yh and ok_forbid(cu, cv):
                return (x, y, th)
    if not conservative:
        return None
    # clip the cell rectangle by the legal square (world constraints) in rotated coords
    poly = [(sa, vl), (sb, vl), (sb, vr), (sa, vr)]
    def clip(poly, f):
        out = []
        for i in range(len(poly)):
            P = poly[i]; Q = poly[(i + 1) % len(poly)]
            fp = f(*P); fq = f(*Q)
            if fp >= 0:
                out.append(P)
            if (fp >= 0) != (fq >= 0):
                tt = fp / (fp - fq)
                out.append((P[0] + tt * (Q[0] - P[0]), P[1] + tt * (Q[1] - P[1])))
        return out
    eps = 1e-12
    for f in [lambda u, v: (c * u - s * v) - xl + eps, lambda u, v: xh - (c * u - s * v) + eps,
              lambda u, v: (s * u + c * v) - yl + eps, lambda u, v: yh - (s * u + c * v) + eps]:
        poly = clip(poly, f)
        if not poly:
            return None
    cu = sum(p[0] for p in poly) / len(poly); cv = sum(p[1] for p in poly) / len(poly)
    # nudge strictly into the open cell
    mcu = 0.5 * (sa + sb); mcv = 0.5 * (vl + vr)
    cu = cu + 1e-9 * (mcu - cu); cv = cv + 1e-9 * (mcv - cv)
    if not (sa < cu < sb and vl < cv < vr):
        cu = min(max(cu, sa + 1e-15 * max(1, abs(sa))), sb - 1e-15 * max(1, abs(sb)))
        cv = min(max(cv, vl + 1e-15 * max(1, abs(vl))), vr - 1e-15 * max(1, abs(vr)))
    if not ok_forbid(cu, cv):
        return None
    return (c * cu - s * cv, s * cu + c * cv, th)
'''
s=s[:old_start]+new+s[old_end:]
open('sweep.py','w').write(s)
print('patched')
