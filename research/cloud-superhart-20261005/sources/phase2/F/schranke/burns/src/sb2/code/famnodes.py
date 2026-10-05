"""Interface study (FLOAT sampling, EXACT verdict per node): for each sb1 family member (L-T < Lcut) build the grid node
that contains its STRETCHED configuration (xi = z*T/L; position cells of width W aligned to the grid W*Z, angle cells of
width A deg aligned to A*Z), convert with the CENTRED placement (L in [L_min, T]) and run the exact handover test
(sb_handover.py) against the certified layers.  usage: famnodes.py W A Lcut spec1 [spec2 ...]"""
import sys, os, json, math, subprocess
from fractions import Fraction as Q
H = os.path.dirname(os.path.abspath(__file__)); PY = sys.executable
T = Q(4675530093604551, 10**15); LMIN = Q(466001, 100000)
W = Q(sys.argv[1]); A = float(sys.argv[2]); Lcut = float(sys.argv[3]); specs = [a for a in sys.argv[4:] if not a.startswith('off=')]
OFF = float(next((a[4:] for a in sys.argv[4:] if a.startswith('off=')), '0'))
fam = json.load(open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F2/sb1-chart/data/family.json'))
out = os.path.join(H, '..', 'runs', 'famnodes'); os.makedirs(out, exist_ok=True)
e = lambda xi: xi * LMIN / T + (T - LMIN) / 2
DEN = 10 ** 12
res = {'n': 0, 'pass': 0, 'by_layer': {}}
for k, m in enumerate(fam):
    if m['L'] - float(T) >= Lcut:
        continue
    sq = []
    for (x, y, th) in m['P']:
        xi, yi = x * float(T) / m['L'], y * float(T) / m['L']
        cx = Q(math.floor(xi / float(W))) * W; cy = Q(math.floor(yi / float(W))) * W
        x0, x1, y0, y1 = cx, cx + W, cy, cy + W
        X0, X1 = min(x0, e(x0)), max(x1, e(x1)); Y0, Y1 = min(y0, e(y0)), max(y1, e(y1))
        d = math.degrees(th); c0 = math.floor((d - OFF) / A) * A + OFF
        t0 = Q(math.floor(math.radians(c0) * DEN) - 1, DEN); t1 = Q(math.ceil(math.radians(c0 + A) * DEN) + 1, DEN)
        sq.append(dict(x=[str(X0), str(X1)], y=[str(Y0), str(Y1)], th=[str(t0), str(t1)]))
    fn = os.path.join(out, 'n%03d.json' % k)
    json.dump(dict(L=[str((T + LMIN) / 2), str(T)], sq=sq), open(fn, 'w'))
    res['n'] += 1
    for sp in specs:
        r = subprocess.run([PY, os.path.join(H, 'sb_handover.py'), sp, fn], capture_output=True, text=True)
        if r.returncode == 0:
            res['pass'] += 1; nm = sp.split('/')[-1]; res['by_layer'][nm] = res['by_layer'].get(nm, 0) + 1
            break
res.update(W=str(W), A_deg=A, Lcut=Lcut, angle_grid_offset_deg=OFF)
print(json.dumps(res))
