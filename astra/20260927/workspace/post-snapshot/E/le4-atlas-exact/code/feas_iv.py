"""INDEPENDENT CHECKER of the exact feasibility claims of polish.py (mpmath.iv, 70 digits; explicit vertices and the
separating-axis test on vertex projections, NOT the octagon rho-formula used by polish.py).
Claims re-checked: (a) every stored float representative with centres scaled by 1 + 1e-9 is a packing in
[0, (1+1e-9) L]^2; (b) every converged polished configuration (data/polished_0_235.jsonl) scaled by 1 + 1e-30 is a
packing in [0, (1+1e-30) L_pol]^2.  Negative control: the same data squeezed by 1 - 1e-6 must be rejected.
Output runs/feas_iv.json; exit 0 iff all claims re-verified and all controls rejected."""
import sys, json, math, time
from fractions import Fraction as Fr
from mpmath import iv
import mpmath as mp

iv.dps = 70
ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le4-atlas-exact'


def I(q):
    return iv.mpf(q.numerator) / q.denominator


def verts(z, th):
    c, s = iv.cos(th), iv.sin(th)
    out = []
    for e1, e2 in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        out.append((z[0] + (e1 * c - e2 * s) / 2, z[1] + (e1 * s + e2 * c) / 2))
    return out


def feasible(X, L, s):
    Ls = I(s * L)
    sq = [((I(s * x), I(s * y)), I(t)) for (x, y, t) in X]
    V = [verts(z, t) for (z, t) in sq]
    for vs in V:
        for (vx, vy) in vs:
            if not (vx.a > 0 and vy.a > 0 and (Ls - vx).a > 0 and (Ls - vy).a > 0):
                return False, 'wall'
    n = len(sq)
    for i in range(n):
        for j in range(i + 1, n):
            dx = sq[j][0][0] - sq[i][0][0]
            dy = sq[j][0][1] - sq[i][0][1]
            if (dx * dx + dy * dy - 2).a > 0:
                continue
            sep = False
            for (t) in (sq[i][1], sq[j][1]):
                for k in (0, 1):
                    a = t + k * iv.pi / 2
                    nx, ny = iv.cos(a), iv.sin(a)
                    pi_ = [nx * vx + ny * vy for (vx, vy) in V[i]]
                    pj_ = [nx * vx + ny * vy for (vx, vy) in V[j]]
                    # certified strict separation needs exact interval comparisons, not float rounding:
                    upi = max((p.b for p in pi_), key=lambda v: mp.mpf(v))
                    loj = min((p.a for p in pj_), key=lambda v: mp.mpf(v))
                    upj = max((p.b for p in pj_), key=lambda v: mp.mpf(v))
                    loi = min((p.a for p in pi_), key=lambda v: mp.mpf(v))
                    if mp.mpf(upi) < mp.mpf(loj) or mp.mpf(upj) < mp.mpf(loi):
                        sep = True
                        break
                if sep:
                    break
            if not sep:
                return False, 'pair %d-%d' % (i, j)
    return True, ''


if __name__ == '__main__':
    t0 = time.process_time()
    mp.mp.dps = 80
    pol = [json.loads(l) for l in open(ME + '/data/polished_0_235.jsonl')]
    flt = [json.loads(l) for l in open(ME + '/data/atlas_configs.jsonl')]
    rec = json.load(open(ME + '/runs/polish_0_235.json'))['records']
    out = []
    ok_all = True
    na = nb = nnc = 0
    for k, (p, f, r) in enumerate(zip(pol, flt, rec)):
        assert p['key'] == f['key'] == r['key']
        Xf = [(Fr(q[0]), Fr(q[1]), Fr(q[2])) for q in f['P']]
        a_ok, a_why = feasible(Xf, Fr(f['L']), Fr(1) + Fr(1, 10**9))
        na += a_ok
        b_ok = None
        if r['converged']:
            Xp = [tuple(Fr(s) for s in row) for row in p['X']]
            b_ok, b_why = feasible(Xp, Fr(p['L']), Fr(1) + Fr(1, 10**30))
            nb += b_ok
        nc_ok, _ = feasible(Xf, Fr(f['L']), Fr(1) - Fr(1, 10**6))
        nnc += (not nc_ok)
        good = a_ok and (b_ok in (True, None)) and (not nc_ok) and (b_ok is not None or not r['converged'])
        agree = (a_ok == r['feas_rep']) and ((b_ok is None) or (b_ok == r['feas_pol']))
        ok_all = ok_all and good and agree
        out.append(dict(idx=k, level=r['level'], rep_ok=a_ok, pol_ok=b_ok, squeezed_rejected=not nc_ok, agree_primary=agree))
        if k % 20 == 0 or not good:
            print(k, r['level'], a_ok, b_ok, not nc_ok, agree, flush=True)
    nconv = sum(r['converged'] for r in rec)
    json.dump(dict(records=out, n=len(out), rep_ok=na, pol_ok=nb, n_converged=nconv, squeezed_rejected=nnc, all_ok=ok_all,
                   cpu_s=time.process_time() - t0), open(ME + '/runs/feas_iv.json', 'w'), indent=0)
    print('rep feasible %d/%d, polished feasible %d/%d, squeezed rejected %d/%d, ALL %s, cpu %.1f' % (
        na, len(out), nb, nconv, nnc, len(out), 'VERIFIED' if ok_all else 'NOT VERIFIED', time.process_time() - t0))
    sys.exit(0 if ok_all else 1)
