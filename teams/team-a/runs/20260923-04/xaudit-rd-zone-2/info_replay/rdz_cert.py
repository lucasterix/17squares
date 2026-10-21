"""rdz_cert.py -- exact branch-and-bound certificate: m_W(t) >= theta for all unsigned tilts t in a bin.

Own implementation (rd-zone-2) of the inner-rectangle method; the lemma is re-proved in RD_ZONE2.md
Section 4 (it is Lemma IR of RD_AREA.txt).  Statement certified for one line "a b theta" of a bins
file and one D4-symmetric weight file:
    for every unsigned tilt t in [a, b] degrees and every centre z in R^2:  I_W(Q_t(z)) >= theta,
where Q_t(z) is the closed unit square of orientation +t or -t centred at z.
Reduction (RD_ZONE2.md Section 4): W is invariant under s-translations, the reflection y -> 2o - y
(orientation -t -> +t) and the rotation by 90 deg about (o,o); so orientation +t and centres in
o + [0, s/2]^2 suffice.
Leaves: (tangent interval [m1, m2], centre box z0 + [-r, r]^2).  A rational direction phi with
tan phi = T0 in [m1, m2]; TD = max((T0-m1)/(1+m1 T0), (m2-T0)/(1+m2 T0)); lam = 1/(1+TD);
a = lam/2 - r (cos phi + sin phi).  If a > 0 the square K = z0 + R_phi [-a, a]^2 is contained in every
Q_t(z) of the leaf, so I_W(Q_t(z)) >= I_W(K), computed EXACTLY.  A leaf is accepted iff I_W(K) >= theta
(exact).  Floats only choose where to split.  The children of a split cover the parent.
Usage: python3 rdz_cert.py WEIGHT.json BINS.txt OUT.json
"""
import sys, json, time, hashlib, math
from fractions import Fraction as Fr
from rdz_kernel import S, D, H, O, tan_lo, tan_hi, band_integral, rot_from_u, u_near_tan

def load_weight(fn):
    J = json.load(open(fn))
    m = J['m']
    val = {tuple(k): Fr(v) for k, v in zip(J['keys'], J['orbit_values'])}
    X = [[None] * m for _ in range(m)]
    for a in range(m):
        for b in range(m):
            imgs = [(p, q) for (x, y) in ((a, b), (b, a))
                    for (p, q) in ((x, y), (m - 1 - x, y), (x, m - 1 - y), (m - 1 - x, m - 1 - y))]
            X[a][b] = val[min(imgs)]
    tot = sum(sum(r) for r in X)
    X = [[v * m * m / tot for v in r] for r in X]
    assert all(v >= 0 for r in X for v in r) and sum(sum(r) for r in X) == m * m
    for a in range(m):          # D4 invariance, checked explicitly
        for b in range(m):
            for (p, q) in ((b, a), (m - 1 - a, b), (a, m - 1 - b)):
                assert X[p][q] == X[a][b]
    return X, hashlib.sha256(open(fn, 'rb').read()).hexdigest()

def square_pts(z0, c, sn, a):
    x0, y0 = z0
    return [(x0 + a * c - a * sn, y0 + a * sn + a * c), (x0 - a * c - a * sn, y0 - a * sn + a * c),
            (x0 - a * c + a * sn, y0 - a * sn - a * c), (x0 + a * c + a * sn, y0 + a * sn - a * c)]

def direction(m1, m2):
    """rational direction with tangent in [m1, m2] (exactly verified), and lam."""
    for den in (10 ** 6, 10 ** 9, 10 ** 12):
        u = u_near_tan((m1 + m2) / 2, den)
        c, sn = rot_from_u(u)
        T0 = sn / c
        if m1 <= T0 <= m2:
            TD = max((T0 - m1) / (1 + m1 * T0), (m2 - T0) / (1 + m2 * T0))
            return c, sn, 1 / (1 + TD)
    raise RuntimeError('no rational direction found')

def fl_integral(pts, Xf):
    """float version of band_integral (split guidance only)."""
    from rdz_kernel import clip, area
    m = len(Xf); s, d, h = float(S), float(D), float(H)
    P = [(float(x), float(y)) for x, y in pts]
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    tot = 0.0
    for i in range(math.floor((min(xs) - d) / s) - 1, math.floor((max(xs) - d) / s) + 1):
        bx = d + i * s
        if bx + h <= min(xs) or bx >= max(xs): continue
        P1 = clip(clip(P, 0, bx, True), 0, bx + h, False)
        if len(P1) < 3: continue
        for j in range(math.floor((min(ys) - d) / s) - 1, math.floor((max(ys) - d) / s) + 1):
            by = d + j * s
            if by + h <= min(ys) or by >= max(ys): continue
            P2 = clip(clip(P1, 1, by, True), 1, by + h, False)
            if len(P2) < 3: continue
            for a in range(m):
                Pa = clip(clip(P2, 0, bx + a * h / m, True), 0, bx + (a + 1) * h / m, False)
                if len(Pa) < 3: continue
                for b in range(m):
                    Pab = clip(clip(Pa, 1, by + b * h / m, True), 1, by + (b + 1) * h / m, False)
                    if len(Pab) >= 3: tot += Xf[a][b] * area(Pab)
    return tot / (h * h)

def certify_bin(X, a_deg, b_deg, theta, n0=8, rmin=Fr(1, 10 ** 6), tmin=Fr(1, 10 ** 9), max_leaves=3 * 10 ** 6):
    Xf = [[float(v) for v in r] for r in X]
    m1 = tan_lo(a_deg) if a_deg > 0 else Fr(0)
    m2 = tan_hi(b_deg)
    cache = {}
    def tdata(i1, i2):
        if (i1, i2) not in cache:
            c, sn, lam = direction(i1, i2)
            cache[(i1, i2)] = (c, sn, lam, float(c), float(sn), float(lam))
        return cache[(i1, i2)]
    r0 = S / 2 / (2 * n0)
    stack = [(m1, m2, (O + r0 * (2 * i + 1), O + r0 * (2 * j + 1)), r0) for i in range(n0) for j in range(n0)]
    leaves = 0; worst = None; fails = []
    hsh = hashlib.sha256(); thf = float(theta)
    while stack:
        i1, i2, z0, r = stack.pop()
        c, sn, lam, cf, snf, lamf = tdata(i1, i2)
        ok = False
        af = lamf / 2 - float(r) * (cf + snf)
        if af > 0 and fl_integral(square_pts((float(z0[0]), float(z0[1])), cf, snf, af), Xf) >= thf - 1e-9:
            a = lam / 2 - r * (c + sn)
            if a > 0:
                ex = band_integral(square_pts(z0, c, sn, a), X)
                if ex >= theta:
                    ok = True; leaves += 1
                    hsh.update(f"{i1}|{i2}|{z0[0]}|{z0[1]}|{r};".encode())
                    if worst is None or ex < worst: worst = ex
        if ok:
            continue
        et = (1 - lamf) / 2; eb = float(r) * (cf + snf)
        if et > eb and (i2 - i1) > tmin:
            mid = (i1 + i2) / 2
            stack.append((i1, mid, z0, r)); stack.append((mid, i2, z0, r))
        elif r > rmin:
            r2 = r / 2
            for dx in (-1, 1):
                for dy in (-1, 1):
                    stack.append((i1, i2, (z0[0] + dx * r2, z0[1] + dy * r2), r2))
        elif (i2 - i1) > tmin:
            mid = (i1 + i2) / 2
            stack.append((i1, mid, z0, r)); stack.append((mid, i2, z0, r))
        else:
            fails.append([str(i1), str(i2), str(z0[0]), str(z0[1]), str(r)])
            if len(fails) > 10: break
        if leaves + len(stack) > max_leaves:
            fails.append(['too many leaves']); break
    return {'a': str(a_deg), 'b': str(b_deg), 'theta': str(theta), 'm1': str(m1), 'm2': str(m2),
            'leaves': leaves, 'worst_leaf': (str(worst) if worst is not None else None),
            'worst_leaf_float': (float(worst) if worst is not None else None),
            'leaf_hash': hsh.hexdigest(), 'status': 'PASS' if not fails else 'FAIL', 'fails': fails[:5]}

def main():
    wfn, bfn, ofn = sys.argv[1:4]
    X, wsha = load_weight(wfn)
    bins = []
    for line in open(bfn):
        line = line.split('#')[0].strip()
        if line:
            a, b, th = line.split(); bins.append((Fr(a), Fr(b), Fr(th)))
    res = {'weight_file': wfn, 'weight_sha256': wsha, 'bins_file': bfn,
           'bins_sha256': hashlib.sha256(open(bfn, 'rb').read()).hexdigest(), 'bins': []}
    allpass = True
    for (a, b, th) in bins:
        t0 = time.time()
        r = certify_bin(X, a, b, th)
        r['seconds'] = round(time.time() - t0, 1)
        res['bins'].append(r); allpass &= r['status'] == 'PASS'
        print(f"bin [{a},{b}] theta {th} ({float(th):.6f}): {r['status']} leaves {r['leaves']} worst {r['worst_leaf_float']} {r['seconds']}s", flush=True)
        json.dump(res, open(ofn, 'w'), indent=1)
    res['all_pass'] = allpass
    json.dump(res, open(ofn, 'w'), indent=1)
    print('ALL PASS' if allpass else 'SOME BIN FAILED')

if __name__ == '__main__':
    main()
