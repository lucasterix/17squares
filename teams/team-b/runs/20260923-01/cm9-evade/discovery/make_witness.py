"""DISCOVERY -> exact data.  Rationalise a float configuration into a witness JSON
(rational half-angle tangents and centres).  The exact checker
(../check_witness.py) decides everything; this script only proposes data.

usage: python make_witness.py KIND SRC OUT NAME
  KIND = grid (grid_cont json list, picks record with L=LSEL env), 1d (p1d/continuation json),
         r4 (r4_anneal json)
"""
import sys, os, json, math
from fractions import Fraction as F
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from cm9x_core import W, Sq

DEN = int(os.environ.get('DEN', 10**6))


def rat(x, den=DEN):
    return F(round(x*den), den)


def tau_narrow(t):
    tau = F(math.floor(math.tan(t/2)*DEN), DEN)
    while Sq(tau, 0, 0).w > W:
        tau -= F(1, DEN)
    if tau <= 0:
        tau = F(1, DEN)
    return tau


def tau_wide(t):
    if abs(t - math.pi/4) < 1e-3:
        return F(12, 29)
    tau = F(math.ceil(math.tan(t/2)*DEN), DEN)
    assert Sq(tau, 0, 0).w > W
    return tau


def squares_from(X, Y, T, nnarrow):
    out = []
    for i, (x, y, t) in enumerate(zip(X, Y, T)):
        tau = tau_narrow(t) if i < nnarrow else tau_wide(t)
        out.append({'tau': str(tau), 'cx': str(rat(x)), 'cy': str(rat(y))})
    return out


if __name__ == '__main__':
    kind, src, out, name = sys.argv[1:5]
    d = json.load(open(src))
    if kind == 'grid':
        Lsel = float(os.environ['LSEL'])
        rec = [r for r in d if abs(r['L'] - Lsel) < 1e-12][0]
        t, X, tw, xw = rec['t'], rec['X'], rec['tw'], rec['xw']
        XX, YY, TT = [], [], []
        for i in range(4):
            for j in range(4):
                XX.append(X[i][j]); YY.append(X[j][i]); TT.append(t[min(i, j)][max(i, j)])
        XX.append(xw); YY.append(xw); TT.append(tw)
        sq = squares_from(XX, YY, TT, 16)
        chain = [0, 4, 16, 8, 12]   # (0,0),(1,0),wide,(2,0),(3,0)
        L = rec['L']
        rel = 'R4'
    elif kind == '1d':
        rec = d[-1] if isinstance(d, list) else d
        X, T = rec['P'], rec['T']
        nn = rec['nnarrow']
        # narrow squares first in the discovery indexing; wide = index >= nn
        sq = squares_from(X, X, T, nn)
        chain = rec['chain']; L = rec['L']
        rel = 'R3diag'
    elif kind == 'r4':
        X, Y, T = d['X'], d['Y'], d['T']
        sq = squares_from(X, Y, T, d['nnarrow'])
        chain = d['chain']; L = d['L']
        rel = 'R4'
    Lr = F(11689, 2500) if abs(L - 4.6756) < 1e-12 else rat(L, 10**4)
    json.dump({'name': name, 'relaxation': rel, 'L': str(Lr), 'chain_x': chain, 'squares': sq,
               'provenance': 'rationalised from float discovery file ' + os.path.basename(src)},
              open(out, 'w', newline='\n'), indent=1)
    print('wrote', out, 'L', Lr)
