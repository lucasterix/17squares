s=open('sweep.py').read()
# make sweep_multi also return cell bounds
old="""    vals = np.full(K, 1e300); cus = np.zeros(K); cvs = np.zeros(K)
    k = 0"""
new="""    vals = np.full(K, 1e300); cus = np.zeros(K); cvs = np.zeros(K)
    cb = np.zeros((K, 4))
    k = 0"""
assert s.count(old)==1; s=s.replace(old,new)
old="""            vals[slot] = val; cus[slot] = cu_m; cvs[slot] = 0.5 * (m1 + m2_)
    return vals, cus, cvs"""
new="""            vals[slot] = val; cus[slot] = cu_m; cvs[slot] = 0.5 * (m1 + m2_)
            cb[slot, 0] = sa; cb[slot, 1] = sb; cb[slot, 2] = cvl; cb[slot, 3] = cvr
    return vals, cus, cvs, cb"""
assert s.count(old)==1; s=s.replace(old,new)
# python helper to find legal point inside a cell
s+='''

def legal_point_in_cell(cell, th, L, r, box=None, forbid=None, b=None, n=7):
    """cell=(sa,sb,vl,vr) in rotated coords; return a world placement inside the cell that is
    legal (centre within [max(r,x0),min(L-r,x1)] etc.) and whose core avoids forbidden points."""
    c, s = np.cos(th), np.sin(th)
    sa, sb, vl, vr = cell
    xl, xh, yl, yh = r, L - r, r, L - r
    if box is not None:
        xl = max(xl, box[0]); xh = min(xh, box[1]); yl = max(yl, box[2]); yh = min(yh, box[3])
    fr = np.linspace(0.02, 0.98, n)
    best = None
    for a in fr:
        for bb in fr:
            cu = sa + a * (sb - sa); cv = vl + bb * (vr - vl)
            x = c * cu - s * cv; y = s * cu + c * cv
            if not (xl <= x <= xh and yl <= y <= yh):
                continue
            if forbid is not None and len(forbid):
                fu = c * forbid[:, 0] + s * forbid[:, 1] - cu; fv = -s * forbid[:, 0] + c * forbid[:, 1] - cv
                if np.any((np.abs(fu) < 0.5) & (np.abs(fv) < 0.5)):
                    continue
            return (x, y, th)
    return None
'''
s=s.replace("""    vals, cus, cvs = sweep_multi(u0, u1, v0, v1, w, vc, culo, cuhi, lo_a, lo_b, hi_a, hi_b, len(lo_a), thr, K, mindist)
    c, s = np.cos(th), np.sin(th)
    out = []
    for val, bu, bv in zip(vals, cus, cvs):
        if val < 1e299:
            out.append((val, (c * bu - s * bv, s * bu + c * bv, th)))
    out.sort(key=lambda t: t[0])
    return out""","""    vals, cus, cvs, cb = sweep_multi(u0, u1, v0, v1, w, vc, culo, cuhi, lo_a, lo_b, hi_a, hi_b, len(lo_a), thr, K, mindist)
    out = []
    for val, cell in zip(vals, cb):
        if val < 1e299:
            p = legal_point_in_cell(cell, th, L, r)
            if p is not None:
                out.append((val, p))
    out.sort(key=lambda t: t[0])
    return out""")
open('sweep.py','w').write(s)

a=open('anchor_lp.py').read()
old="""    vals, cus, cvs = sweep_multi(u0, u1, v0, v1, w, vc, culo, cuhi, lo_a, lo_b, hi_a, hi_b, len(lo_a), thr, K, 0.05)
    c, s = np.cos(th), np.sin(th)
    return [(val, (c * bu - s * bv, s * bu + c * bv, th)) for val, bu, bv in zip(vals, cus, cvs) if val < 1e299]"""
new="""    vals, cus, cvs, cb = sweep_multi(u0, u1, v0, v1, w, vc, culo, cuhi, lo_a, lo_b, hi_a, hi_b, len(lo_a), thr, K, 0.05)
    from sweep import legal_point_in_cell
    out = []
    for val, cell in zip(vals, cb):
        if val < 1e299:
            p = legal_point_in_cell(cell, th, L, r, box=box, forbid=forbid)
            if p is not None:
                out.append((val, p))
    return out"""
assert a.count(old)==1; a=a.replace(old,new)
open('anchor_lp.py','w').write(a)

k=open('kopt.py').read()
old="""    vals, cus, cvs = sweep_multi(u0, u1, v0, v1, w, vc, culo, cuhi, lo_a, lo_b, hi_a, hi_b, len(lo_a), thr, K, 0.05)
    c, s = np.cos(th), np.sin(th)
    out = []
    for val, bu, bv in zip(vals, cus, cvs):
        if val < 1e299:
            out.append((val, (c * bu - s * bv, s * bu + c * bv, th)))
    return out"""
new="""    vals, cus, cvs, cb = sweep_multi(u0, u1, v0, v1, w, vc, culo, cuhi, lo_a, lo_b, hi_a, hi_b, len(lo_a), thr, K, 0.05)
    from sweep import legal_point_in_cell
    fb = np.array([(e[0] + e[1]) / 2 for e in []]) if False else None
    out = []
    for val, cell in zip(vals, cb):
        if val < 1e299:
            p = legal_point_in_cell(cell, th, L, r)
            if p is not None:
                out.append((val, p))
    return out"""
assert k.count(old)==1; k=k.replace(old,new)
open('kopt.py','w').write(k)
print('ok')
