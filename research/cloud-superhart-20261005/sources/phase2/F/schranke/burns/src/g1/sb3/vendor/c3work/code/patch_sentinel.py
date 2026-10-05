s=open('sweep.py').read()
old="""    order = np.argsort(ev, kind='mergesort')
    vl = np.searchsorted(vcoords, v0)
    vr = np.searchsorted(vcoords, v1)"""
print(s.count(old))
open('sweep.py','w').write(s)
# add sentinel handling in python wrappers: prepend a zero-weight global box
s=open('sweep.py').read()
s=s.replace("""def multi_charge(fs, weights, L, th, b, r, thr=1.0, K=8, mindist=0.05):
    u0, u1, v0, v1, w = fs.boxes(th, b, weights)
    lo_a, lo_b, hi_a, hi_b, culo, cuhi = legal_lines(L, th, r)
    if len(u0) == 0:
        return []""","""def add_sentinel(u0, u1, v0, v1, w, culo, cuhi):
    return (np.concatenate([u0, [culo - 1.0]]), np.concatenate([u1, [cuhi + 1.0]]),
            np.concatenate([v0, [-1e8]]), np.concatenate([v1, [1e8]]), np.concatenate([w, [0.0]]))

def multi_charge(fs, weights, L, th, b, r, thr=1.0, K=8, mindist=0.05):
    u0, u1, v0, v1, w = fs.boxes(th, b, weights)
    lo_a, lo_b, hi_a, hi_b, culo, cuhi = legal_lines(L, th, r)
    u0, u1, v0, v1, w = add_sentinel(u0, u1, v0, v1, w, culo, cuhi)""")
s=s.replace("""def min_charge(fs, weights, L, th, b, r):
    u0, u1, v0, v1, w = fs.boxes(th, b, weights)
    lo_a, lo_b, hi_a, hi_b, culo, cuhi = legal_lines(L, th, r)
    if len(u0) == 0:
        return 0.0, None""","""def min_charge(fs, weights, L, th, b, r):
    u0, u1, v0, v1, w = fs.boxes(th, b, weights)
    lo_a, lo_b, hi_a, hi_b, culo, cuhi = legal_lines(L, th, r)
    u0, u1, v0, v1, w = add_sentinel(u0, u1, v0, v1, w, culo, cuhi)""")
open('sweep.py','w').write(s)
a=open('anchor_lp.py').read()
a=a.replace("""    lo_a, lo_b, hi_a, hi_b, culo, cuhi = ll
    vc = np.unique""","""    lo_a, lo_b, hi_a, hi_b, culo, cuhi = ll
    from sweep import add_sentinel
    u0, u1, v0, v1, w = add_sentinel(u0, u1, v0, v1, w, culo, cuhi)
    vc = np.unique""")
open('anchor_lp.py','w').write(a)
k=open('kopt.py').read()
k=k.replace("""    lo_a, lo_b, hi_a, hi_b, culo, cuhi = legal_lines(L, th, r)
    vc = np.unique(np.concatenate([v0, v1, [-1e9, 1e9]]))
    vals, cus, cvs = sweep_multi(u0, u1, v0, v1, w, vc, culo, cuhi, lo_a, lo_b, hi_a, hi_b, len(lo_a), thr, K, 0.05)""","""    lo_a, lo_b, hi_a, hi_b, culo, cuhi = legal_lines(L, th, r)
    from sweep import add_sentinel
    u0, u1, v0, v1, w = add_sentinel(u0, u1, v0, v1, w, culo, cuhi)
    vc = np.unique(np.concatenate([v0, v1, [-1e9, 1e9]]))
    vals, cus, cvs = sweep_multi(u0, u1, v0, v1, w, vc, culo, cuhi, lo_a, lo_b, hi_a, hi_b, len(lo_a), thr, K, 0.05)""")
open('kopt.py','w').write(k)
print('patched')
