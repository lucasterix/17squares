"""Group certificate search: one untied weight system for a group of frame patterns
(numerical search), then export and exact verification with exact_pool.py.

Patterns of the group are given explicitly (corner set, side counts (B,R,T,L)) in the orientation
used for the LP; the exact pool afterwards tests every pattern with all its D4 images.
If the group LP cannot exclude the whole group, the patterns with the largest excess under the
current LP solution are deactivated (listed as HARD) and the LP continues on the rest.

Usage: KEEP=... python3 run_group_cert.py TAG group.json
group.json: {"patterns": [[["BL"], [1, 2, 0, 3]], ...]}
Output: TAG_rows.pkl, TAG_ucert.json (+ _pool.json from exact_pool.py) if some subgroup is
excluded numerically, TAG_group_result.json with ACTIVE / HARD lists and the exact outcome.
"""
if not __debug__:
    raise SystemExit('Run without -O')
import sys, os, json, time, pickle, subprocess
from fractions import Fraction as F
import numpy as np
from interval_lp import make_intervals
from untied_lp import untied_systems
import run_untied_cert as ruc
from untied_warm import load_library, add_library, save_rows, d4_rows, STD
from group_lp import GroupCappedLP
from capped_lp import run_capped
from frame_patterns import canonical, WALLS

T = F(4675530093604551, 10**15); D = F(4, 5)
tag = sys.argv[1]
grp = json.load(open(sys.argv[2]))
pats = [(tuple(p[0]), tuple(p[1])) for p in grp['patterns']]
Ts, Ds, TDs = str(T), str(D), str(T - D)
BOX = {'interior': [Ds, TDs, Ds, TDs],
       'corner_BL': ['0', Ds, '0', Ds], 'corner_BR': [TDs, Ts, '0', Ds],
       'corner_TR': [TDs, Ts, TDs, Ts], 'corner_TL': ['0', Ds, TDs, Ts],
       'side_B': [Ds, TDs, '0', Ds], 'side_R': [TDs, Ts, Ds, TDs],
       'side_T': [Ds, TDs, TDs, Ts], 'side_L': ['0', Ds, Ds, TDs]}


def counts(p):
    cs, sd = p
    f = len(cs) + sum(sd)
    c = {'interior': 17 - f}
    for k in cs:
        c['corner_' + k] = c.get('corner_' + k, 0) + 1
    for w, n in zip(WALLS, sd):
        if n:
            c['side_' + w] = n
    return c


cnts = [counts(p) for p in pats]
names = [n for n in STD if any(c.get(n, 0) for c in cnts)]
assert names[0] == 'interior'
N = [[c.get(n, 0) for n in names] for c in cnts]
spec = dict(name='group ' + tag, description='group of %d frame patterns (D=%s at side T), one untied weight system' % (len(pats), Ds),
            classes=[dict(name=n, n=max(r[i] for r in N), boxes=[BOX[n]]) for i, n in enumerate(names)],
            patterns=[[list(p[0]), list(p[1])] for p in pats])
json.dump(spec, open(tag + '.json', 'w'))
keep = set(pickle.load(open(os.environ['KEEP'], 'rb'))) if os.environ.get('KEEP') else None
L = float(T); width = F(1, 6000)
t0 = time.time()
S, Sm, parent = untied_systems(L, keep)
fcl = ruc.float_classes(spec)
ivs = make_intervals(0, ruc.THI, width)
lp = GroupCappedLP(S, Sm, L, fcl, ivs, N, cap=float(os.environ.get('CAP', '120')), wmax=float(os.environ.get('WMAX', '2')))
lp.age = []
libs = [x for x in os.environ.get('ROWLIB', '').split(',') if x]
lib = load_library(libs, active_only=os.environ.get('ROWACTIVE', '1') == '1') if libs else []
if lib and os.environ.get('ROWD4', '1') == '1':
    lib = d4_rows(lib, L)
    rs = np.random.default_rng(1)
    if len(lib) > int(os.environ.get('ROWMAX', '10000')):
        lib = [lib[i] for i in rs.permutation(len(lib))[:int(os.environ.get('ROWMAX', '10000'))]]
nlib = add_library(lp, names, lib) if lib else 0
rng = np.random.default_rng(0)
for ci, cl in enumerate(fcl):
    for box in cl['boxes']:
        for _ in range(150):
            iv = lp.ivs[rng.integers(len(lp.ivs))]; r = iv['rf']; sg = 1 if rng.random() < 0.5 else -1
            x0, x1, y0, y1 = max(r, box[0]), min(L - r, box[1]), max(r, box[2]), min(L - r, box[3])
            if x0 <= x1 and y0 <= y1:
                lp.add_row(ci, (rng.uniform(x0, x1), rng.uniform(y0, y1), sg * iv['theta']), iv['b']); lp.age.append(0)
print(f'group {tag}: {len(pats)} patterns, classes {names}, warm rows {nlib}, total {lp.nrows}', flush=True)

active = list(range(len(pats))); hard = []
inf = float('inf')
status = None; M = None; info = {}
rounds = 0
while active:
    rounds += 1
    lp.Nfull = getattr(lp, 'Nfull', lp.N.copy())
    lp.N = lp.Nfull[active]
    status, M, info = run_capped(lp, 0, eps_split=-float(os.environ.get('SPLIT_EPS', '0.005')),
                                 t_budget=float(os.environ.get('T_BUDGET', '36000')))
    print(f'ROUND {rounds} active {len(active)} status {status} z {M:+.5f} time {time.time()-t0:.0f}', flush=True)
    if status == 'excluded' or status == 'budget':
        break
    # excess of every active pattern under the LP solution; deactivate the maximal ones
    Mw = float(S.cost @ lp.w)
    G = np.array([1.0] + list(lp.G[1:]))
    exc = Mw - lp.N @ G
    zmax = float(exc.max())
    tol = max(1e-5, 1e-4 * abs(zmax))
    drop = [active[i] for i in range(len(active)) if exc[i] >= zmax - tol]
    for i in range(len(active)):
        print(f'   {pats[active[i]]} excess {exc[i]:+.5f}' + ('  -> HARD' if active[i] in drop else ''), flush=True)
    hard += drop
    for j in drop:
        lp.h.changeRowBounds(1 + j, -1e30, 1e30)       # pattern row j is inactive from now on
    active = [i for i in active if i not in drop]
save_rows(lp, names, tag + '_rows.pkl', dict(M=M, status=status))
res = dict(tag=tag, status=status, z=M, active=[[list(pats[i][0]), list(pats[i][1])] for i in active],
           hard=[[list(pats[i][0]), list(pats[i][1])] for i in hard], rounds=rounds, seconds=time.time() - t0)
print('RESULT', tag, status, 'active', len(active), 'hard', len(hard), 'z %.6f' % M, flush=True)
if status == 'excluded':
    out = ruc.export(spec, S, lp, width, 10**9, tag + '_ucert.json')
    r = subprocess.run([sys.executable, 'exact_pool.py', out], capture_output=True, text=True)
    open(tag + '_poollog.txt', 'w').write(r.stdout + r.stderr[-2000:])
    try:
        d = json.load(open(out.replace('.json', '_pool.json')))
        exc_set = {(tuple(c['pattern'][0]), tuple(c['pattern'][1])) for c in d['coverage'] if c['excluded']}
        mine = [canonical(frozenset(pats[i][0]), dict(zip(WALLS, pats[i][1]))) for i in active]
        npass = sum(1 for m in mine if m in exc_set)
        res.update(exact_active_pass=npass, exact_active=len(active), exact_total_covered=len(exc_set))
        print('EXACT', tag, 'active patterns excluded exactly', npass, 'of', len(active), 'total covered', len(exc_set),
              'time', round(time.time() - t0), flush=True)
    except Exception as e:
        res.update(exact_error=repr(e)[:300])
        print('EXACT', tag, 'ERROR', repr(e)[:300], flush=True)
json.dump(res, open(tag + '_group_result.json', 'w'), indent=1)
