# make_gmin_tamper.py -- g9 negative control for verify_globalmin.py: copy a table and lower by 1 the entry that
# realises the minimum over intervals meeting the given classes (same bundle sha).  verify_globalmin on the copy must
# exit 3 ('path B quadrant minimum != path A ...').
# usage: make_gmin_tamper.py TABLE N OUT [CLASSES e.g. 2 or 3 or '']
import sys, json, math
from fractions import Fraction as Fr
tab, n, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
cls = sys.argv[4] if len(sys.argv) > 4 and sys.argv[4] else None
d = json.load(open(tab))
bun = json.load(open(d['bundle'] if d['bundle'].startswith('/') else 'out/lp/' + d['bundle'].split('/')[-1]))
ent = bun['entries']
CL = [(0.0, 5.0), (5.0, 20.0), (20.0, 34.0), (34.0, 45.0)]
if cls is None:
    Is = list(range(len(ent)))
else:
    degs = [(math.degrees(2 * math.atan(float(Fr(e[0])))), math.degrees(2 * math.atan(float(Fr(e[1]))))) for e in ent]
    ks = [int(v) for v in cls.split(',')]
    Is = sorted({I for k in ks for I, (d0, d1) in enumerate(degs) if d1 >= CL[k][0] and d0 <= CL[k][1]})
per = d['n%d' % n]['per_interval']
best = None
for I in Is:
    row = per[str(I)]
    for q, v in enumerate(row):
        if v is not None and (best is None or int(v) < best[0]):
            best = (int(v), I, q)
v, I, q = best
per[str(I)][q] = v - 1
json.dump(d, open(out, 'w'))
print(json.dumps(dict(tampered=out, interval=I, cell=q, old=v, new=v - 1)))
