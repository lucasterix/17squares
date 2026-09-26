"""exact ceiling witnesses for restricted frame classes on E1's word type (generator; Fractions).
For an E1-type configuration P (E1 spec, frame axis, block at rational t=tan(th/2), square 7 at rational w):
  1. build P exactly (rational angles, LP positions rationalised, dilated, translated) and verify it is a genuine
     packing (every pair separated by a face normal, exact) of side L_P;
  2. for a class of directions D (subset of the three orientation frames), collect ALL relations of P along D with
     exact gap >= 0 (tau = 0);
  3. solve the LP  min L  over families with the same angles satisfying these relations, rationalise + dilate the
     solution into an exact witness family P' (disjointness NOT required) in [0,L']^2 with L' < U.
Any certificate of the universal lemma that uses only relations of P along D (tau=0) is then valid for P' too,
hence its value is <= L' < U.  usage: python witness.py OUTDIR"""
import sys, json, math, hashlib
from fractions import Fraction as Fr
import numpy as np
from g11core import lp_bound
from typefam import type_spec, rels_from_spec
from data import load_e1, BASE

E1 = json.load(open(BASE + '/phase1/shared/e1_exact.json'))
U_LO = Fr(E1['U_isolating_interval'][0]); U_HI = Fr(E1['U_isolating_interval'][1])


def cs_of(t):
    return ((1 - t * t) / (1 + t * t), 2 * t / (1 + t * t))


def frame(c, s):
    return [(c, s), (-s, c), (-c, -s), (s, -c)]


def om(ci, si, n):
    return abs(n[0] * ci + n[1] * si) + abs(-n[0] * si + n[1] * ci)


def gap(P, CS, i, j, n):
    return n[0] * (P[j][0] - P[i][0]) + n[1] * (P[j][1] - P[i][1]) - (om(*CS[i], n) + om(*CS[j], n)) / 2


def exact_config(dth_deg, dph_deg):
    P0, _ = load_e1()
    spec = type_spec(P0)
    ang0 = P0[:, 2].copy(); blk = [0, 3, 4, 5, 8, 13]
    th = ang0[3] + math.radians(dth_deg); ph = ang0[7] + math.radians(dph_deg)
    t = Fr(math.tan(th / 2)).limit_denominator(10**6); w = Fr(math.tan(ph / 2)).limit_denominator(10**6)
    CS = []
    for i in range(17):
        if i in blk:
            CS.append(cs_of(t))
        elif i == 7:
            CS.append(cs_of(w))
        else:
            CS.append((Fr(1), Fr(0)))
    angf = np.array([math.atan2(float(s), float(c)) for c, s in CS])
    rels = rels_from_spec(angf, spec)
    wax = np.abs(np.cos(angf)) + np.abs(np.sin(angf))
    Lf, z = lp_bound(wax, rels, return_z=True)
    for eps_e in (7, 6, 5):
        eps = Fr(1, 10**eps_e)
        P = [[Fr(z[i]).limit_denominator(10**12) * (1 + eps), Fr(z[17 + i]).limit_denominator(10**12) * (1 + eps)]
             for i in range(17)]
        # translate so that the bounding box starts at 0
        mx = min(P[i][0] - om(*CS[i], (Fr(1), Fr(0))) / 2 for i in range(17))
        my = min(P[i][1] - om(*CS[i], (Fr(0), Fr(1))) / 2 for i in range(17))
        P = [[p[0] - mx, p[1] - my] for p in P]
        LP_ = max(max(P[i][0] + om(*CS[i], (Fr(1), Fr(0))) / 2, P[i][1] + om(*CS[i], (Fr(0), Fr(1))) / 2)
                  for i in range(17))
        ok = True
        for i in range(17):
            for j in range(i + 1, 17):
                if not any(gap(P, CS, i, j, n) >= 0 for k in (i, j) for n in frame(*CS[k])):
                    ok = False
        if ok:
            return dict(t=t, w=w, CS=CS, P=P, L=LP_, Lfloat=Lf, eps=eps, spec=[(i, j, k, m) for (i, j, k, m, g) in spec])
    raise RuntimeError('could not make an exact genuine packing')


def class_dirs(name, t, w):
    cb, sb = cs_of(t); c7, s7 = cs_of(w)
    F0 = frame(Fr(1), Fr(0)); Fb = frame(cb, sb); F7 = frame(c7, s7)
    return {'F0+Fb': F0 + Fb, 'F0+F7': F0 + F7, 'Fb+F7': Fb + F7,
            'F0+Fb+e1': F0 + Fb + [F7[0], F7[2]], 'F0+Fb+e2': F0 + Fb + [F7[1], F7[3]],
            'F0+Fb+F7': F0 + Fb + F7}[name]


def witness(cfg, name):
    CS, P = cfg['CS'], cfg['P']
    D = class_dirs(name, cfg['t'], cfg['w'])
    R = []
    for i in range(17):
        for j in range(i + 1, 17):
            for d, n in enumerate(D):
                if gap(P, CS, i, j, n) >= 0:
                    R.append((i, j, d))
    rels = [(i, j, float(D[d][0]), float(D[d][1]), float((om(*CS[i], D[d]) + om(*CS[j], D[d])) / 2), 0.0)
            for (i, j, d) in R]
    wax = np.array([float(om(c, s, (Fr(1), Fr(0)))) for c, s in CS])
    Lw, z = lp_bound(wax, rels, return_z=True)
    for eps_e in (8, 7, 6, 5):
        eps = Fr(1, 10**eps_e)
        W = [[Fr(z[i]).limit_denominator(10**12) * (1 + eps), Fr(z[17 + i]).limit_denominator(10**12) * (1 + eps)]
             for i in range(17)]
        mx = min(W[i][0] - om(*CS[i], (Fr(1), Fr(0))) / 2 for i in range(17))
        my = min(W[i][1] - om(*CS[i], (Fr(0), Fr(1))) / 2 for i in range(17))
        W = [[p[0] - mx, p[1] - my] for p in W]
        Lp = max(max(W[i][0] + om(*CS[i], (Fr(1), Fr(0))) / 2, W[i][1] + om(*CS[i], (Fr(0), Fr(1))) / 2)
                 for i in range(17))
        if all(D[d][0] * (W[j][0] - W[i][0]) + D[d][1] * (W[j][1] - W[i][1]) >= (om(*CS[i], D[d]) + om(*CS[j], D[d])) / 2
               for (i, j, d) in R):
            return dict(name=name, D=D, R=R, W=W, Lw=Lp, Lw_float=Lw, eps=eps)
    raise RuntimeError('witness not exact')


def S(x):
    return str(x)


if __name__ == '__main__':
    outdir = sys.argv[1]
    jobs = [((-0.5, 0.0), ['F0+Fb', 'F0+F7', 'Fb+F7', 'F0+Fb+e2']), ((-0.02, -1.0), ['F0+Fb+e1', 'F0+Fb'])]
    for (dth, dph), names in jobs:
        cfg = exact_config(dth, dph)
        print(f'config dth={dth} dph={dph}: L_P={float(cfg["L"]):.12f}  L_P-U_hi={float(cfg["L"]-U_HI):.3e}  eps={cfg["eps"]}')
        for name in names:
            wt = witness(cfg, name)
            margin = U_LO - wt['Lw']
            print(f'   class {name}: #relations={len(wt["R"])}  L\'={float(wt["Lw"]):.12f}  U_lo-L\'={float(margin):.3e}  '
                  f'(float LP {wt["Lw_float"]:.12f})  {"CEILING" if margin > 0 else "no ceiling"}')
            cert = {'description': 'exact ceiling witness (g11-chain2d witness.py)', 'dth_deg': dth, 'dph_deg': dph,
                    't': S(cfg['t']), 'w': S(cfg['w']), 'block': [0, 3, 4, 5, 8, 13], 'pocket': 7,
                    'CS': [[S(c), S(s)] for c, s in cfg['CS']], 'P': [[S(x), S(y)] for x, y in cfg['P']], 'L_P': S(cfg['L']),
                    'class': name, 'D': [[S(a), S(b)] for a, b in wt['D']], 'R': wt['R'],
                    'W': [[S(x), S(y)] for x, y in wt['W']], 'L_witness': S(wt['Lw']),
                    'U_lo': S(U_LO), 'U_hi': S(U_HI), 'spec_E1': cfg['spec']}
            fn = f'{outdir}/witness_{name.replace("+", "_")}_{dth}_{dph}.json'
            s = json.dumps(cert, indent=0)
            open(fn, 'w').write(s)
            print('      wrote', fn, hashlib.sha256(s.encode()).hexdigest()[:16])
