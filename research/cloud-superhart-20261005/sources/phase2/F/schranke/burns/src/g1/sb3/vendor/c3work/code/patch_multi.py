src=open('sweep.py').read()
i=src.index('def legal_lines')
multi='''@nb.njit(cache=True)
def sweep_multi(u0, u1, v0, v1, w, vcoords, cu_lo, cu_hi, lo_a, lo_b, hi_a, hi_b, nlegal, thr, K, mindist):
    nbx = u0.shape[0]
    V = vcoords.shape[0]
    nvalid = V - 1
    n = 1
    h = 0
    while n < nvalid:
        n *= 2
        h += 1
    t = np.zeros(2 * n)
    d = np.zeros(n)
    for i in range(nvalid, n):
        t[n + i] = 1e300
    for p in range(n - 1, 0, -1):
        a = t[2 * p]; b = t[2 * p + 1]
        t[p] = a if a < b else b
    ev = np.empty(2 * nbx)
    typ = np.empty(2 * nbx, dtype=np.int64)
    idx = np.empty(2 * nbx, dtype=np.int64)
    for i in range(nbx):
        ev[2 * i] = u0[i]; typ[2 * i] = 0; idx[2 * i] = i
        ev[2 * i + 1] = u1[i]; typ[2 * i + 1] = 1; idx[2 * i + 1] = i
    order = np.argsort(ev, kind='mergesort')
    vl = np.searchsorted(vcoords, v0)
    vr = np.searchsorted(vcoords, v1)
    vals = np.full(K, 1e300); cus = np.zeros(K); cvs = np.zeros(K)
    k = 0
    n_ev = 2 * nbx
    pts3 = np.empty(4)
    while k < n_ev:
        e = ev[order[k]]
        j = k
        while j < n_ev and ev[order[j]] == e:
            tt = order[j]
            b = idx[tt]
            if vr[b] > vl[b]:
                if typ[tt] == 0:
                    _inc(t, d, n, vl[b], vr[b], w[b])
                else:
                    _inc(t, d, n, vl[b], vr[b], -w[b])
            j += 1
        k = j
        if k >= n_ev:
            break
        enext = ev[order[k]]
        if enext <= cu_lo or e >= cu_hi:
            continue
        sa = e if e > cu_lo else cu_lo
        sb = enext if enext < cu_hi else cu_hi
        pts3[0] = sa; pts3[1] = sb; npt = 2
        if nlegal == 2:
            if lo_a[0] != lo_a[1]:
                kc = (lo_b[1] - lo_b[0]) / (lo_a[0] - lo_a[1])
                if kc > sa and kc < sb:
                    pts3[npt] = kc; npt += 1
            if hi_a[0] != hi_a[1]:
                kc = (hi_b[1] - hi_b[0]) / (hi_a[0] - hi_a[1])
                if kc > sa and kc < sb:
                    pts3[npt] = kc; npt += 1
        lo = 1e300; hi = -1e300
        for pi in range(npt):
            cu = pts3[pi]
            l_ = -1e300; h_ = 1e300
            for q in range(nlegal):
                vlo = lo_a[q] * cu + lo_b[q]
                if vlo > l_:
                    l_ = vlo
                vhi = hi_a[q] * cu + hi_b[q]
                if vhi < h_:
                    h_ = vhi
            if l_ < lo:
                lo = l_
            if h_ > hi:
                hi = h_
        if lo > hi:
            continue
        li = np.searchsorted(vcoords, lo) - 1
        ri = np.searchsorted(vcoords, hi)
        if li < 0:
            li = 0
        if ri > nvalid - 1:
            ri = nvalid - 1
        if ri < li:
            continue
        val, node = _query(t, d, n, h, li, ri + 1)
        wi = 0
        for q in range(K):
            if vals[q] > vals[wi]:
                wi = q
        if val < thr or val < vals[wi]:
            cu_m = 0.5 * (sa + sb)
            near = -1
            for q in range(K):
                if vals[q] < 1e299 and abs(cus[q] - cu_m) < mindist:
                    near = q
                    break
            if near >= 0:
                if val >= vals[near]:
                    continue
                slot = near
            else:
                if val >= vals[wi]:
                    continue
                slot = wi
            bl = 1e300; bestleaf = li
            for leaf in range(li, ri + 1):
                s_ = _leafval(t, d, n, h, leaf)
                if s_ < bl:
                    bl = s_; bestleaf = leaf
            cvl = vcoords[bestleaf]; cvr = vcoords[bestleaf + 1]
            m1 = cvl if cvl > lo else lo
            m2_ = cvr if cvr < hi else hi
            vals[slot] = val; cus[slot] = cu_m; cvs[slot] = 0.5 * (m1 + m2_)
    return vals, cus, cvs

'''
src=src[:i]+multi+src[i:]
src+='''

def multi_charge(fs, weights, L, th, b, r, thr=1.0, K=8, mindist=0.05):
    u0, u1, v0, v1, w = fs.boxes(th, b, weights)
    lo_a, lo_b, hi_a, hi_b, culo, cuhi = legal_lines(L, th, r)
    if len(u0) == 0:
        return []
    vc = np.unique(np.concatenate([v0, v1, [-1e9, 1e9]]))
    vals, cus, cvs = sweep_multi(u0, u1, v0, v1, w, vc, culo, cuhi, lo_a, lo_b, hi_a, hi_b, len(lo_a), thr, K, mindist)
    c, s = np.cos(th), np.sin(th)
    out = []
    for val, bu, bv in zip(vals, cus, cvs):
        if val < 1e299:
            out.append((val, (c * bu - s * bv, s * bu + c * bv, th)))
    out.sort(key=lambda t: t[0])
    return out
'''
open('sweep.py','w').write(src)
c=open('copt.py').read()
c=c.replace("from sweep import FeatureSystem, min_charge","from sweep import FeatureSystem, min_charge, multi_charge")
c=c.replace("""    def sweep_all(self, thetas):
        wd = {o: float(self.w[o]) for o in range(len(self.orbits))}
        res = []
        for th in thetas:
            r = 0.5 * (np.cos(th) + np.sin(th))
            val, p = min_charge(self.fs, wd, self.L, th, self.b, r)
            res.append((val, p))
        return res""","""    def sweep_all(self, thetas, K=6):
        wd = {o: float(self.w[o]) for o in range(len(self.orbits))}
        res = []
        for th in thetas:
            r = 0.5 * (np.cos(th) + np.sin(th))
            res.extend(multi_charge(self.fs, wd, self.L, th, self.b, r, thr=1.0 - 1e-7, K=K))
        return res""")
c=c.replace("""        h = highspy.Highs(); h.setOptionValue('output_flag', False)
        inf = highspy.kHighsInf
        cost = np.array([len(ims) * rule.budget() for ims, rule in self.orbits], float)""","""        h = highspy.Highs(); h.setOptionValue('output_flag', False)
        h.setOptionValue('solver', 'ipm'); h.setOptionValue('run_crossover', 'off')
        inf = highspy.kHighsInf
        cost = np.array([len(ims) * rule.budget() for ims, rule in self.orbits], float)""")
open('copt.py','w').write(c)
print('patched')
