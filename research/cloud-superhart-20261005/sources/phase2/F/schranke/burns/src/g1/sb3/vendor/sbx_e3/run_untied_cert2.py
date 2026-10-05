"""Untied explicit pattern: grid LP (2 deg) -> fine interval LP (1/6000, strided) -> exact cert.
Usage: KEEP=... python3 run_untied_cert2.py f corners sides [width] [D]"""
import sys, os, json, time, pickle
from fractions import Fraction as F
import numpy as np
from interval_lp import make_intervals
from untied_lp import untied_systems, UntiedClassLP
import run_untied_cert as ruc

T = F(4675530093604551, 10**15)
f = int(sys.argv[1]); corners = [c for c in sys.argv[2].split(',') if c and c != '-']
nB, nR, nT, nL = map(int, sys.argv[3].split(','))
width = F(sys.argv[4]) if len(sys.argv) > 4 else F(1, 6000)
D = F(sys.argv[5]) if len(sys.argv) > 5 else F(4, 5)
Ts = str(T); Ds = str(D); TDs = str(T - D)
CB = {'BL': ['0', Ds, '0', Ds], 'BR': [TDs, Ts, '0', Ds], 'TR': [TDs, Ts, TDs, Ts], 'TL': ['0', Ds, TDs, Ts]}
SB = {'B': [Ds, TDs, '0', Ds], 'R': [TDs, Ts, Ds, TDs], 'T': [Ds, TDs, TDs, Ts], 'L': ['0', Ds, Ds, TDs]}
classes = [dict(name='interior', n=17 - f, boxes=[[Ds, TDs, Ds, TDs]])]
for c in corners:
    classes.append(dict(name='corner_' + c, n=1, boxes=[CB[c]]))
for w, n in zip('BRTL', (nB, nR, nT, nL)):
    if n:
        classes.append(dict(name='side_' + w, n=n, boxes=[SB[w]]))
spec = dict(name=f'pattern f={f} corners={corners} sides(B,R,T,L)={(nB,nR,nT,nL)}',
            description='explicit frame pattern (D=%s at side T): corners occupied as listed, side counts per wall, rest interior' % Ds,
            classes=classes)
tag = f'u{f}_{"".join(corners) or "none"}_{nB}{nR}{nT}{nL}'
json.dump(spec, open(tag + '.json', 'w'))
keep = set(pickle.load(open(os.environ['KEEP'], 'rb'))) if os.environ.get('KEEP') else None
L = float(T)
t0 = time.time()
S, Sm, parent = untied_systems(L, keep)
fcl = ruc.float_classes(spec)
# grid phase
ths = np.radians(np.arange(0, 45 + 1e-9, 2.0))
givs = [dict(t=np.tan(t / 2), B=0.9998, r=(np.cos(t) + np.sin(t)) / 2) for t in ths]
glp = UntiedClassLP(S, Sm, L, fcl, givs)
rng = np.random.default_rng(0)
for ci, cl in enumerate(fcl):
    for box in cl['boxes']:
        for _ in range(150):
            th = rng.uniform(-np.pi / 4, np.pi / 4); r = (abs(np.cos(th)) + abs(np.sin(th))) / 2
            x0, x1, y0, y1 = max(r, box[0]), min(L - r, box[1]), max(r, box[2]), min(L - r, box[3])
            if x0 <= x1 and y0 <= y1:
                glp.add_row(ci, (rng.uniform(x0, x1), rng.uniform(y0, y1), th), 0.4999)
Mg = glp.loop(verbose=False)
need = classes[0]['n']
print(f'GRID {tag} max interior mass {Mg:.6f} need {need} margin {Mg-need:+.6f} time {time.time()-t0:.0f}', flush=True)
if Mg >= need:
    print('RESULT', tag, 'grid not excluded', flush=True); sys.exit(0)
ivs = make_intervals(0, ruc.THI, width)
lp = UntiedClassLP(S, Sm, L, fcl, ivs)
th = np.array([iv['theta'] for iv in lp.ivs])
for (ci, p, b) in glp.placements:
    x, y, t = p
    k = int(np.argmin(np.abs(th - abs(t)))); iv = lp.ivs[k]
    lp.add_row(ci, (x, y, np.sign(t) * iv['theta'] if t != 0 else iv['theta']), iv['b'])
M = lp.loop_strided()
print(f'FINE {tag} width {width} max interior mass {M:.6f} need {need} margin {M-need:+.6f} rows {lp.nrows} time {time.time()-t0:.0f}', flush=True)
pickle.dump({'w': lp.w, 'G': lp.G, 'M': M, 'gidx': S.gidx}, open(tag + '_ulp.pkl', 'wb'))
print('RESULT', tag, 'max interior mass %.6f need %d margin %+.6f' % (M, need, M - need), flush=True)
if M < need:
    out = ruc.export(spec, S, lp, width, 10**9, tag + '_ucert.json')
    import subprocess
    base = os.path.join(os.environ['KLEDDAMAG_SRC'], '..', 'certificate.json')
    r = subprocess.run([sys.executable, 'verify_untied.py', out, base], capture_output=True, text=True)
    open(tag + '_uverify.json', 'w').write(r.stdout + r.stderr[-2000:])
    try:
        st = json.loads(r.stdout)['status']; sp = json.loads(r.stdout)['surplus']
    except Exception:
        st = 'ERROR ' + r.stderr[-300:]; sp = None
    print('EXACT', tag, st, 'surplus', sp, 'time', round(time.time() - t0), flush=True)
