"""batch 3 (restart 2, 15:20): larger exact validation trees with KNOWN optima.
 - timing of the violated-restricted fail-first rule at n=11/n=17 (per-node cost only)
 - n10: 8 axis + 2 at 45 deg, s = 3 + 1/sqrt2 (Stromquist: s10 = 3+1/sqrt2, and the optimal packing has
   exactly this profile) -> no packing of this profile below s.
 - n8 profiles 4x0+4x45 and 5x0+3x20: corrected float optima (profile_optimum with the viol engine,
   final DFS at s-1e-6 must be complete), then exact trees at s-1e-2, s-1e-3.
 Pre-probe: 300 live Knuth dives (internal skip heuristic only, n<=10) -> skip if rough > 4e6 nodes."""
import sys, os, json, time, math, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
import cases
from cases import CASES
import validate
from engine import Profile, Engine, profile_optimum

VI = dict(branch='failfirst_viol')
LOG = []

def rough(ang, L, eng, nd=300, seed=99):
    E = Engine(Profile(ang, L), **eng)
    rng = np.random.default_rng(seed)
    xs = []
    for t in range(nd):
        ds, pn, cpu, lp, o = E.dive(rng)
        x = 1.0; prod = 1.0
        for d in ds[:-1]:
            prod *= d; x += prod
        xs.append(x)
    return float(np.mean(xs))

def case(name, ang, s, eps, eng, note, cap=2_000_000, tl=420):
    L = s - eps
    rr = rough(ang, L, eng)
    print('PRE', name, 'L', L, 'rough(internal)', '%.3g' % rr, flush=True)
    if rr > 4e6:
        print('SKIP', name, flush=True)
        return None
    if os.path.exists(os.path.join(HERE, 'results', name + '.json')):
        print('skip (done)', name, flush=True); return None
    CASES[name] = dict(angles=ang, eps=eps, s_prof=s, L=L, ctrl_eps=1e-3, ctrl_eps2=1e-2, note=note,
                       engine=eng, time_limit=tl, max_nodes=cap, ctrl_time_limit=150, ctrl_max_nodes=600000)
    return validate.run_case(name)

def optfix(tag, ang, Lstart):
    t0 = time.process_time()
    s, xp, log = profile_optimum(ang, Lstart, tag, eps=1e-6, max_nodes=1_500_000, time_limit=240,
                                 verbose=True, engine_kw=VI)
    last = log[-1]
    complete = not (isinstance(last[0], str) and last[0] == 'incomplete')
    rec = dict(profile=tag, angles=ang, s=s, final_dfs_complete=complete,
               log=[[str(v) for v in l] for l in log], cpu_s=time.process_time() - t0,
               packing=None if xp is None else [float(v) for v in xp])
    json.dump(rec, open(os.path.join(HERE, 'results', 'opt_%s.json' % tag), 'w'), indent=1)
    print('OPT', tag, s, 'final DFS complete', complete, 'cpu %.1f' % rec['cpu_s'], flush=True)
    return s, complete

what = sys.argv[1:]
if 'timing' in what:
    subprocess.run([sys.executable, os.path.join(HERE, 'timing.py'), '300', 'failfirst_viol'], check=False)
if 'n10' in what:
    s10 = 3 + 1 / math.sqrt(2)
    case('n10_8x0_2x45_e2_v', [0] * 8 + [45, 45], s10, 1e-2, VI, 'exact optimum s10 = 3+1/sqrt2 (Stromquist)')
if 'n8a' in what:
    ang = [0, 0, 0, 0, 45, 45, 45, 45]
    s, comp = optfix('n8_4x0_4x45', ang, 3.464873734152917)
    note = 'float optimum (profile_optimum viol engine; final DFS at s-1e-6 %s)' % ('complete' if comp else 'INCOMPLETE: s is an upper bound')
    case('n8_4x0_4x45fix_e2_v', ang, s, 1e-2, VI, note)
    case('n8_4x0_4x45fix_e3_v', ang, s, 1e-3, VI, note)
if 'n8b' in what:
    ang = [0, 0, 0, 0, 0, 20, 20, 20]
    s, comp = optfix('n8_5x0_3x20', ang, 3.2717127641115775)
    note = 'float optimum (profile_optimum viol engine; final DFS at s-1e-6 %s)' % ('complete' if comp else 'INCOMPLETE: s is an upper bound')
    case('n8_5x0_3x20fix_e2_v', ang, s, 1e-2, VI, note)
    case('n8_5x0_3x20fix_e3_v', ang, s, 1e-3, VI, note)
if 'n10b' in what:
    s10 = 3 + 1 / math.sqrt(2)
    case('n10_8x0_2x45_e3_v', [0] * 8 + [45, 45], s10, 1e-3, VI, 'exact optimum s10 = 3+1/sqrt2 (Stromquist)')
if 'ffbig' in what:
    # default fail-first rule on the corrected n8 profiles (bigger, differently shaped trees)
    for tag, ang in (('n8_5x0_3x20', [0, 0, 0, 0, 0, 20, 20, 20]), ('n8_4x0_4x45', [0, 0, 0, 0, 45, 45, 45, 45])):
        f = os.path.join(HERE, 'results', 'opt_%s.json' % tag)
        if not os.path.exists(f):
            continue
        o = json.load(open(f))
        case('%sfix_e2' % tag, ang, o['s'], 1e-2, {}, 'default fail-first; optimum from opt_%s.json' % tag)
