"""Create a B&B run directory for one frame pattern (D = 4/5 at side T).
Usage: python3 make_pattern_root.py 'corners' 'B,R,T,L' RUNDIR [rows.pkl] [res_pos] [res_deg]
corners: comma list of BL,BR,TR,TL or '-'."""
import sys, os, json, pickle
from fractions import Fraction as F

T = F(4675530093604551, 10**15); D = F(4, 5)
Ts, Ds, TDs = str(T), str(D), str(T - D)
CB = {'BL': ['0', Ds, '0', Ds], 'BR': [TDs, Ts, '0', Ds], 'TR': [TDs, Ts, TDs, Ts], 'TL': ['0', Ds, TDs, Ts]}
SB = {'B': [Ds, TDs, '0', Ds], 'R': [TDs, Ts, Ds, TDs], 'T': [Ds, TDs, TDs, Ts], 'L': ['0', Ds, Ds, TDs]}
corners = [c for c in sys.argv[1].split(',') if c and c != '-']
sides = list(map(int, sys.argv[2].split(',')))
rundir = sys.argv[3]
f = len(corners) + sum(sides)


def C(name, n, box):
    return dict(name=name, n=n, box=list(box), k0=0, k1=2486, signs=[1, -1])


cls = []
if 17 - f:
    cls.append(C('int', 17 - f, [Ds, TDs, Ds, TDs]))
for c in corners:
    cls.append(C('c' + c, 1, CB[c]))
for w, n in zip('BRTL', sides):
    if n:
        cls.append(C('s' + w, n, SB[w]))
os.makedirs(rundir, exist_ok=True)
root = dict(classes=cls, res_pos=float(sys.argv[5]) if len(sys.argv) > 5 else 0.05,
            res_deg=float(sys.argv[6]) if len(sys.argv) > 6 else 2.0,
            description='frame pattern corners=%s sides(B,R,T,L)=%s, D=4/5 at side T' % (corners, sides))
if len(sys.argv) > 4 and os.path.exists(sys.argv[4]):
    d = pickle.load(open(sys.argv[4], 'rb'))
    rows = [(tuple(float(v) for v in p), float(b)) for (ci, p, b) in d['placements']]
    pickle.dump(rows, open(os.path.join(rundir, 'warm.pkl'), 'wb'))
    root['warm_rows'] = os.path.join(rundir, 'warm.pkl')
json.dump(root, open(os.path.join(rundir, 'root.json'), 'w'), indent=1)
print('root', rundir, 'classes', [(c['name'], c['n']) for c in cls])
