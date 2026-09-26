# dual_cert.py -- EXACT obstruction certificate (LP dual) for class-conditioned charging with a FIXED orbit set.
#
# Statement checked: given rational positions p (interval j, rational centre c in the envelope of j) with
# rational masses mu_p >= 0, sum mu = 17, sum_{p conditioned} mu_p >= n_cond, and
#   lambda := max_o  (sum_p mu_p F_o(p)) / M_o   (exact rationals; F_o(p) = orbit charge of core_j(c)),
# then for EVERY weight vector w >= 0 on these orbits:  n_cond*Gamma_cond + n_rest*Gamma_all <= lambda * M(w).
# Proof: sum_p mu_p F_w(p) = sum_o w_o sum_p mu_p F_o(p) <= lambda sum_o w_o M_o; and every F_w(p) >= Gamma of
# its class, Gamma_cond >= Gamma_all.  So lambda < 1 => no certificate with this orbit set exists.
import sys, os, json, time, math, argparse, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from fractions import Fraction as Fr
from design import *
from cp_lp import build_design


def exact_capture(des, row, cx, cy):
    """exact: indices of sites in the closed core of interval row centred at (cx, cy) (Fractions)."""
    t = row['t']
    p, q = t.numerator, t.denominator
    C, S, R = q * q - p * p, 2 * p * q, q * q + p * p     # cos = C/R, sin = S/R
    hB = row['B'] / 2
    lim = hB * R
    out = []
    for i, (x, y) in enumerate(des.sites):
        dx, dy = x - cx, y - cy
        u = C * dx + S * dy
        if abs(u) > lim:
            continue
        v = -S * dx + C * dy
        if abs(v) <= lim:
            out.append(i)
    return out


def orbit_values(des, cap):
    capset = set(cap)
    F = {}
    for k, lst in enumerate(des.orbit_images):
        tot = 0
        for ii in lst:
            o, sites, kind, coeff, kk, winsets = des.images[ii]
            X = [j for j, s in enumerate(sites) if s in capset]
            if not X:
                continue
            if kind == 'win':
                Xs = set(X)
                f = 1 if any(all(j in Xs for j in W) for W in winsets) else 0
            else:
                f = 1 if sum(coeff[j] for j in X) >= kk else 0
            tot += f
        if tot:
            F[k] = tot
    return F


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--T', required=True)
    ap.add_argument('--alpha', type=float, required=True)
    ap.add_argument('--mode', default='A')        # A: conditioned = small (n_cond 12); B: large (6); U: universal
    ap.add_argument('--dual', required=True)      # _last.npz with pos, kind, dual
    ap.add_argument('--ext', default=None)
    ap.add_argument('--out', required=True)
    ap.add_argument('--den', type=int, default=10 ** 7)
    ap.add_argument('--exactpos', default=None)
    ap.add_argument('--ncond', type=int, default=None)
    a = ap.parse_args()
    t0 = time.time()
    T = Fr(a.T)
    des, wK, nK = build_design('split', T, 0.0)
    if a.ext:
        ext = json.load(open(a.ext))
        for item in ext['added']:
            if item[0] == 'pt':
                des, _ = add_point_orbits(des, [(Fr(item[1][0]), Fr(item[1][1]))])
            else:
                _, pts, kind, coeff, k, winsets = item
                des, _ = add_rule_orbits(des, [([(Fr(x), Fr(y)) for (x, y) in pts], kind, tuple(coeff), k, tuple(tuple(W) for W in winsets))])
    rows = interval_chain(2048)
    z = np.load(a.dual)
    pos, kind, mu = z['pos'], z['kind'], np.abs(z['dual'])
    ncond = a.ncond if a.ncond is not None else {'A': 12, 'B': 6, 'U': 0}[a.mode]
    if a.mode == 'A':
        cond = lambda j: rows[j]['lo_deg'] <= a.alpha
    elif a.mode == 'B':
        cond = lambda j: rows[j]['hi_deg'] > a.alpha
    else:
        cond = lambda j: False
    sel = [i for i in range(len(mu)) if mu[i] > 1e-9]
    # rational masses
    m = {i: Fr(int(round(mu[i] * a.den)), a.den) for i in sel}
    m = {i: v for i, v in m.items() if v > 0}
    tot = sum(m.values())
    m = {i: v * 17 / tot for i, v in m.items()}
    cm = sum(v for i, v in m.items() if cond(int(pos[i][0])))
    if cm < ncond:   # move the deficit proportionally from the unconditioned part (keeps total 17)
        rest = sum(v for i, v in m.items() if not cond(int(pos[i][0])))
        need_ = ncond - cm
        assert rest > need_
        for i in m:
            if cond(int(pos[i][0])):
                m[i] = m[i] * ncond / cm
            else:
                m[i] = m[i] * (rest - need_) / rest
    assert sum(m.values()) == 17
    cm = sum(v for i, v in m.items() if cond(int(pos[i][0])))
    assert cm >= ncond
    exactpos = json.load(open(a.exactpos)) if a.exactpos else {}
    load = {}
    posrec = []
    for i, v in m.items():
        j = int(pos[i][0])
        r = rows[j]
        if str(i) in exactpos:
            cx, cy = Fr(exactpos[str(i)][0]), Fr(exactpos[str(i)][1])
        else:
            cx = Fr(float(pos[i][1])).limit_denominator(10 ** 9)
            cy = Fr(float(pos[i][2])).limit_denominator(10 ** 9)
        lo, hi = r['r'], des.Lc - r['r']
        assert lo <= cx <= hi and lo <= cy <= hi, 'position outside the envelope: %d' % i
        cap = exact_capture(des, r, cx, cy)
        F = orbit_values(des, cap)
        for k, val in F.items():
            load[k] = load.get(k, 0) + v * val
        posrec.append([j, str(cx), str(cy), str(v), bool(cond(j))])
    ratios = {k: load[k] / Fr(int(des.Mo[k])) for k in load if des.Mo[k] > 0}
    kmax = max(ratios, key=lambda k: ratios[k])
    lam = ratios[kmax]
    res = dict(T=a.T, alpha=a.alpha, mode=a.mode, n_cond=ncond, n_positions=len(posrec), mass_cond=str(cm),
               lam=str(lam), lam_float=float(lam), argmax_orbit=int(des.orbit_ids[kmax]), norb=des.norb,
               n_orbits_loaded=len(load), sec=round(time.time() - t0, 1))
    cert = dict(kind='g2-dual-obstruction-v1', T=a.T, alpha_deg=a.alpha, mode=a.mode, n_cond=ncond,
                design='Kleddamag v1.1.0 orbits, split transport' + (' + extension ' + a.ext if a.ext else ''),
                positions=posrec, lam=str(lam))
    raw = json.dumps(cert, separators=(',', ':')).encode()
    open(a.out, 'wb').write(raw)
    res['sha256'] = hashlib.sha256(raw).hexdigest()
    print(json.dumps(res))


if __name__ == '__main__':
    main()
