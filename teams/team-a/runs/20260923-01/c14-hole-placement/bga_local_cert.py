"""COMPUTED_RIGOROUS certificates for the local lemmas HOME and LINE (see PLACEMENT.txt).

mode home: for all tilts in the bin and all centres: if the set S(T) of band boxes met by T
  (positive area) is contained in one box or in a diagonal/anti-diagonal pair of boxes, then
  some single box B has area(T cap B) >= theta.
mode line: if S(T) is contained in one row or one column of boxes, then area(T cap G) >= theta.
Cell resolution (K = eroded inner rectangle, K subset T for every (t,z) of the cell, so
S(K) subset S(T) and area(K cap B) <= area(T cap B)):
  home: S(K) not in a diagonal pair  [then S(T) is not either]  or  max_B area(K cap B) >= theta;
  line: S(K) not in a line           [then S(T) is not either]  or  area(K cap G) >= theta.
Both properties are invariant under the symmetries used by bga_cert.py (translations by s,
rotation by 90 degrees about (d/2,d/2), mirror x -> d-x), so the same fundamental domain is used.
usage: python3 bga_local_cert.py MODE BINFILE OUTJSON [time_limit_per_bin]"""
from fractions import Fraction as Fr
import math, sys, json, time
import bga_kernel as K
from bga_cert import tilt_data, flt_rect

def resolved_exact(mode, Kr, theta):
    ba = K.box_areas(Kr)
    S_ = set(ba)
    if mode == 'home':
        if not K.in_diag_pair(S_):
            return True, max(ba.values()) if ba else Fr(0)
        m = max(ba.values()) if ba else Fr(0)
        return m >= theta, m
    else:
        tot = sum(ba.values(), Fr(0))
        if not K.in_line(S_):
            return True, tot
        return tot >= theta, tot

def flt_promising(mode, P, theta_f):
    ba = K.flt_box_areas(P)
    S_ = {b for b, a in ba.items() if a > 1e-9}
    if mode == 'home':
        if not K.in_diag_pair(S_):
            return True
        return (max(ba.values()) if ba else 0.0) > theta_f + 1e-12
    if not K.in_line(S_):
        return True
    return sum(ba.values()) > theta_f + 1e-12

def certify_bin(mode, m1, m2, theta, n_t0=4, n_z0=8, rmin=Fr(1, 2 ** 14), tdmin=1e-6, time_limit=1500):
    t_start = time.time()
    o = K.D_ / 2; side = K.S / 2; step = side / n_z0
    tcuts = [m1 + (m2 - m1) * Fr(i, n_t0) for i in range(n_t0 + 1)]
    stack = [(tcuts[it], tcuts[it + 1], o + step * (i + Fr(1, 2)), o + step * (j + Fr(1, 2)), step / 2)
             for it in range(n_t0) for i in range(n_z0) for j in range(n_z0)]
    leaves = 0; unresolved = []; theta_f = float(theta); minval = None
    while stack:
        if time.time() - t_start > time_limit:
            unresolved.append(('TIMEOUT', len(stack))); break
        a, b, cx, cy, r = stack.pop()
        c, sn, lam, fc, fsn, flam = tilt_data(a, b)
        P = flt_rect(float(cx), float(cy), float(r), fc, fsn, flam)
        if P is not None and flt_promising(mode, P, theta_f):
            Kr = K.inner_rect(cx, cy, r, r, c, sn, lam)
            if Kr is not None:
                ok, val = resolved_exact(mode, Kr, theta)
                if ok:
                    leaves += 1
                    continue
        tl = (1 - flam) / 2; bl = float(r) * (abs(fc) + abs(fsn))
        can_t = float(b - a) > tdmin; can_z = r > rmin
        if not can_t and not can_z:
            unresolved.append((float(a), float(b), float(cx), float(cy), float(r)))
            if len(unresolved) > 50: break
            continue
        if can_t and (tl >= bl or not can_z):
            mid = (a + b) / 2
            stack.append((a, mid, cx, cy, r)); stack.append((mid, b, cx, cy, r))
        else:
            r2 = r / 2
            for dx in (-r2, r2):
                for dy in (-r2, r2):
                    stack.append((a, b, cx + dx, cy + dy, r2))
    return dict(leaves=leaves, unresolved=unresolved[:5], n_unresolved=len(unresolved), secs=round(time.time() - t_start, 1))

if __name__ == '__main__':
    mode, binfile, out = sys.argv[1], sys.argv[2], sys.argv[3]
    tl = float(sys.argv[4]) if len(sys.argv) > 4 else 1500
    assert mode in ('home', 'line')
    try:
        results = json.load(open(out))['bins']
    except Exception:
        results = []
    done = {(r['a_deg'], r['b_deg'], r['theta']) for r in results if r['status'] == 'PASS'}
    for line in open(binfile):
        line = line.split('#')[0].strip()
        if not line: continue
        a_s, b_s, th_s = line.split()
        if (a_s, b_s, th_s) in done: continue
        a, b, th = Fr(a_s), Fr(b_s), Fr(th_s)
        m1 = K.tan_lo_deg(a) if a > 0 else Fr(0); m2 = K.tan_hi_deg(b)
        m1 = Fr(math.floor(m1 * 10 ** 12), 10 ** 12); m2 = Fr(math.ceil(m2 * 10 ** 12), 10 ** 12)
        res = certify_bin(mode, m1, m2, th, time_limit=tl)
        res.update(dict(mode=mode, a_deg=a_s, b_deg=b_s, theta=th_s, tan_lo=str(m1), tan_hi=str(m2),
                        status=('PASS' if res['n_unresolved'] == 0 else 'FAIL')))
        results = [r for r in results if not (r['a_deg'] == a_s and r['b_deg'] == b_s and r['theta'] == th_s)]
        results.append(res)
        json.dump(dict(description='local lemma certificate, mode ' + mode, bins=results), open(out, 'w'), indent=0)
        print(mode, a_s, b_s, th_s, res['status'], 'leaves', res['leaves'], 'secs', res['secs'], res['unresolved'][:2], flush=True)
