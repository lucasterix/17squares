"""Untied explicit frame pattern: capped fine interval LP (1/6000) with early true checks -> export -> exact pool.

Warm start rows: env ROWLIB (comma separated pickles with 'placements' and 'names'), default the
E1-pattern fine probe.  Converged rows are saved in <tag>_rows.pkl for later warm starts.
Usage: KEEP=... python3 run_untied_cert6.py f corners sides [width] [D]"""
import sys, os, json, time, pickle, subprocess
from fractions import Fraction as F
import numpy as np
from interval_lp import make_intervals
from untied_lp import untied_systems, UntiedClassLP
import run_untied_cert as ruc
from untied_warm import load_library, add_library, save_rows
from capped_lp import CappedLP, run_capped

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
names = [c['name'] for c in classes]
keep = set(pickle.load(open(os.environ['KEEP'], 'rb'))) if os.environ.get('KEEP') else None
L = float(T)
t0 = time.time()
S, Sm, parent = untied_systems(L, keep)
fcl = ruc.float_classes(spec)
need = classes[0]['n']
ivs = make_intervals(0, ruc.THI, width)
lp = CappedLP(S, Sm, L, fcl, ivs, cap=float(os.environ.get('CAP', '120')), wmax=float(os.environ.get('WMAX', '2')))
lp.age = []
libs = [x for x in os.environ.get('ROWLIB', '').split(',') if x]
lib = load_library(libs, active_only=os.environ.get('ROWACTIVE') == '1') if libs else []
if os.environ.get('ROWD4') == '1':
    from untied_warm import d4_rows
    lib = d4_rows(lib, L)
    rs = np.random.default_rng(1)
    if len(lib) > int(os.environ.get('ROWMAX', '8000')):
        lib = [lib[i] for i in rs.permutation(len(lib))[:int(os.environ.get('ROWMAX', '8000'))]]
nlib = add_library(lp, names, lib) if lib else 0
rng = np.random.default_rng(0)
for ci, cl in enumerate(fcl):
    for box in cl['boxes']:
        for _ in range(150):
            iv = lp.ivs[rng.integers(len(lp.ivs))]; r = iv['rf']; sg = 1 if rng.random() < 0.5 else -1
            x0, x1, y0, y1 = max(r, box[0]), min(L - r, box[1]), max(r, box[2]), min(L - r, box[3])
            if x0 <= x1 and y0 <= y1:
                lp.add_row(ci, (rng.uniform(x0, x1), rng.uniform(y0, y1), sg * iv['theta']), iv['b']); lp.age.append(0)
print(f'warm rows {nlib} from {libs}, total {lp.nrows}', flush=True)
status, M, info = run_capped(lp, need)
print('STATUS', status, {k: (v if not isinstance(v, (list, np.ndarray)) else [round(float(x), 4) for x in v]) for k, v in info.items()}, flush=True)
excluded = status == 'excluded'
print(f'FINE {tag} width {width} max interior mass {M:.6f} need {need} margin {M-need:+.6f} rows {lp.nrows} time {time.time()-t0:.0f}', flush=True)
save_rows(lp, names, tag + '_rows.pkl', dict(M=M, status=status))
print('RESULT', tag, status, 'LP value %.6f need %d' % (M, need), flush=True)
if excluded:
    out = ruc.export(spec, S, lp, width, 10**9, tag + '_ucert.json')
    r = subprocess.run([sys.executable, 'exact_pool.py', out], capture_output=True, text=True)
    open(tag + '_poollog.txt', 'w').write(r.stdout + r.stderr[-2000:])
    try:
        d = json.load(open(out.replace('.json', '_pool.json')))
        from frame_patterns import canonical, WALLS
        me = canonical(frozenset(corners), dict(zip(WALLS, (nB, nR, nT, nL))))
        mine = [c for c in d['coverage'] if (tuple(c['pattern'][0]), tuple(c['pattern'][1])) == me][0]
        st = 'PASS' if mine['excluded'] else 'FAIL'; sp = mine['surplus']
        ncov = sum(1 for c in d['coverage'] if c['excluded'])
    except Exception as e:
        st = 'ERROR ' + repr(e)[:200]; sp = None; ncov = None
    print('EXACT', tag, st, 'surplus', sp, 'patterns_covered', ncov, 'time', round(time.time() - t0), flush=True)
