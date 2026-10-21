"""Auditor's independent exact replay of the producer's BGA-CURVE, HOME and LINE certificates.
Own kernel xa_kernel.py (octagon inner body, Euler-pi, Lagrange-remainder trig, dyadic outward
rounding); the producer's code is NOT imported.  Floats only steer subdivision; every accepted
leaf is accepted on an exact Fraction computation.

Claim checked per bin line "a b theta" (degrees, rational):
  mode all : for every t with tan t in [m1,m2] (m1 <= tan a, m2 >= tan b) and every centre z in
             o+[0,s/2]^2 (o=(d/2,d/2); p4 fundamental domain), area(T(t,z) cap G_per) >= theta.
  mode home: if S(T) (boxes met with positive area) lies in one box or a (anti-)diagonal pair,
             then max_B area(T cap B) >= theta.
  mode line: if S(T) lies in one row or one column of boxes, area(T cap G_per) >= theta.
usage: python3 xa_cert.py MODE BINFILE OUT.json [NPROC]
"""
import sys, json, time, math
from fractions import Fraction as Fr
from multiprocessing import Pool
import xa_kernel as K

RMIN = K.S / 2 / (8 * 2 ** 12)       # smallest centre half-width
TMIN = Fr(1, 10 ** 8)                # smallest tan width

def exact_ok(mode, P, theta):
    B = K.box_areas(P)
    if mode == 'all':
        return sum(B.values(), Fr(0)) >= theta
    if mode == 'home':
        if not K.in_one_or_diag(B): return True          # hypothesis fails for K, hence for T
        return bool(B) and max(B.values()) >= theta
    if not K.in_one_line(B): return True
    return sum(B.values(), Fr(0)) >= theta

def flt_ok(mode, P, th):
    B = K.flt_box_areas(P)
    if mode == 'all': return sum(B.values()) > th * (1 + 1e-9)
    if mode == 'home':
        if not K.in_one_or_diag(B): return True
        return bool(B) and max(B.values()) > th * (1 + 1e-9)
    if not K.in_one_line(B): return True
    return sum(B.values()) > th * (1 + 1e-9)

def run_bin(args):
    mode, a_s, b_s, th_s = args
    t0 = time.time()
    a, b, theta = Fr(a_s), Fr(b_s), Fr(th_s)
    m1, m2 = K.tan_range_deg(a, b)
    o = K.D / 2; n0 = 8; step = K.S / 2 / n0; nt = 4
    tc = [m1 + (m2 - m1) * Fr(i, nt) for i in range(nt + 1)]
    stack = [(tc[i], tc[i + 1], o + step * (p + Fr(1, 2)), o + step * (q + Fr(1, 2)), step / 2)
             for i in range(nt) for p in range(n0) for q in range(n0)]
    cache = {}
    leaves = 0; exact = 0; bad = []
    th = float(theta)
    while stack:
        ma, mb, cx, cy, r = stack.pop()
        key = (ma, mb)
        if key not in cache:
            T, TD, R = K.cell_data(ma, mb)
            cache[key] = (T, TD, R, K.octagon_normals(T, TD), float(T), float(TD))
        T, TD, R, nor, fT, fTD = cache[key]
        Pf = K.flt_inner_body(float(cx), float(cy), float(r), T, TD, R)
        if len(Pf) >= 3 and flt_ok(mode, Pf, th):
            P = K.inner_body(cx, cy, r, T, TD, R, nor)
            exact += 1
            if len(P) >= 3 and exact_ok(mode, P, theta):
                leaves += 1
                continue
        can_t = (mb - ma) > TMIN; can_z = r > RMIN
        if not can_t and not can_z:
            bad.append([float(ma), float(mb), float(cx), float(cy), float(r)])
            if len(bad) > 20: break
            continue
        rot = math.sqrt(1 + fT * fT)
        if can_t and (fTD / 2 >= float(r) * (1 + fT) / rot or not can_z):
            mid = (ma + mb) / 2
            stack.append((ma, mid, cx, cy, r)); stack.append((mid, mb, cx, cy, r))
        else:
            r2 = r / 2
            for dx in (-r2, r2):
                for dy in (-r2, r2):
                    stack.append((ma, mb, cx + dx, cy + dy, r2))
    return dict(mode=mode, a_deg=a_s, b_deg=b_s, theta=th_s, m1=str(m1), m2=str(m2),
                leaves=leaves, exact_evals=exact, n_unresolved=len(bad), unresolved=bad[:3],
                status='PASS' if not bad else 'FAIL', secs=round(time.time() - t0, 1))

if __name__ == '__main__':
    mode, binfile, out = sys.argv[1], sys.argv[2], sys.argv[3]
    nproc = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    assert mode in ('all', 'home', 'line')
    jobs = []
    for line in open(binfile):
        line = line.split('#')[0].strip()
        if line:
            a_s, b_s, th_s = line.split()
            jobs.append((mode, a_s, b_s, th_s))
    try:
        prev = json.load(open(out))['bins']
    except Exception:
        prev = []
    done = {(r['a_deg'], r['b_deg'], r['theta']) for r in prev if r['status'] == 'PASS'}
    todo = [j for j in jobs if (j[1], j[2], j[3]) not in done]
    res = [r for r in prev if (r['a_deg'], r['b_deg'], r['theta']) in done]
    with Pool(nproc) as pool:
        for r in pool.imap_unordered(run_bin, todo):
            res.append(r)
            json.dump(dict(mode=mode, binfile=binfile, bins=res), open(out, 'w'), indent=0)
            print(r['mode'], r['a_deg'], r['b_deg'], r['theta'], r['status'], 'leaves', r['leaves'],
                  'exact', r['exact_evals'], 'secs', r['secs'], flush=True)
    order = {(j[1], j[2], j[3]): i for i, j in enumerate(jobs)}
    res.sort(key=lambda r: order.get((r['a_deg'], r['b_deg'], r['theta']), 10 ** 6))
    json.dump(dict(mode=mode, binfile=binfile, bins=res), open(out, 'w'), indent=0)
    npass = sum(r['status'] == 'PASS' for r in res)
    print('XA_CERT', mode, npass, 'of', len(jobs), 'PASS', 'leaves', sum(r['leaves'] for r in res))
