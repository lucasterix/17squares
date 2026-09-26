"""
S2.1 validation driver: exact trees (complete DFS, stored), negative controls, live-vs-stored
dive replay, Knuth / SS estimator ratio distributions.
usage: python validate.py <case_name> [<case_name> ...]   (cases defined in cases.py)
writes trees/<case>.npz, results/<case>.json
"""
import sys, os, json, time, hashlib, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from engine import Profile, Engine, verify_packing, profile_optimum, OUT_NAMES, OUT_BRANCH, UNDEC, DECIDED
from estimator import build_children, knuth_estimates, ss_estimates, ratio_stats
from cases import CASES, ORDER

NS = [100, 300, 1000, 3000, 10000]
R = 20


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def live_replay(E, deg, ptr, ch, ndives=30, seed=4242):
    """live engine dives with random child choice; replay the same choices on the stored tree;
    returns number of mismatching dives (d_k sequence or leaf position)."""
    rng = np.random.default_rng(seed)
    bad = 0
    for t in range(ndives):
        E.reset()
        lo = E.lo0.copy(); hi = E.hi0.copy()
        out, kids, lo, hi = E.eval_node(lo, hi, first=True)
        v = 0
        ok = True
        while True:
            dlive = len(kids) if out == OUT_BRANCH else 0
            if dlive != deg[v]:
                ok = False
                break
            if dlive == 0:
                break
            k = int(rng.integers(dlive))
            f = kids[k]
            q = E.branch_pair
            E.add_face_row(f)
            E.status[q] = DECIDED
            out, kids, lo, hi = E.eval_node(lo.copy(), hi.copy())
            v = ch[ptr[v] + k]
        E.reset()
        if not ok:
            bad += 1
    return bad


def run_case(name):
    c = CASES[name]
    if c['s_prof'] is None:
        t0 = time.process_time()
        s, xp, log = profile_optimum(c['angles'], 4.5, name, max_nodes=500000, time_limit=300, verbose=False)
        c['s_prof'] = s
        c['L'] = s - c['eps']
        c['note'] = 'float optimum computed on the fly (DFS+LP polish), log=%s, cpu=%.1fs' % (
            [(float(a) if not isinstance(a, str) else a, b) for (a, b, *_r) in log], time.process_time() - t0)
        print(name, 'profile optimum', s, flush=True)
    ang, L, eps_ctrl = c['angles'], c['L'], c.get('ctrl_eps', None)
    os.makedirs(os.path.join(HERE, 'trees'), exist_ok=True)
    os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
    res = dict(case=name, angles=ang, L=L, s_prof=c.get('s_prof'), note=c.get('note', ''))
    pr = Profile(ang, L, name)
    E = Engine(pr, **c.get('engine', {}))
    t0 = time.process_time()
    r = E.dfs(stop_on_packing=True, store=True, max_nodes=c.get('max_nodes', 2_000_000),
              time_limit=c.get('time_limit', 600))
    cpu = time.process_time() - t0
    res.update(nodes=r['nodes'], complete=r['complete'], counts=dict(zip(OUT_NAMES, r['counts'])),
               maxdepth=r['maxdepth'], lp_solves=r['lp'], cpu_s=cpu, ms_per_node=1e3 * cpu / r['nodes'],
               packing_found=r['packing'] is not None)
    print(name, 'nodes', r['nodes'], 'complete', r['complete'], res['counts'], 'cpu %.1f' % cpu, flush=True)
    if r['packing'] is not None:
        ov, cont = verify_packing(pr, r['packing'])
        res['packing_verify'] = dict(overlap=float(ov), container=float(cont))
        print('  !! packing found below/at L: verify', ov, cont, flush=True)
    tp = os.path.join(HERE, 'trees', name + '.npz')
    np.savez_compressed(tp, parents=r['parents'], outs=r['outs'])
    res['tree_file'] = 'trees/%s.npz' % name
    res['tree_sha256'] = sha(tp)
    deg, ptr, ch = build_children(r['parents'])
    depth = np.zeros(len(deg), dtype=np.int64)
    par = r['parents']
    for v in range(1, len(par)):
        depth[v] = depth[par[v]] + 1
    res['leaves'] = int((deg == 0).sum())
    res['depth_hist'] = np.bincount(depth).tolist()
    res['deg_hist'] = np.bincount(deg).tolist()
    # replay check (determinism: live dive == stored-tree dive)
    if r['complete'] and not r['packing'] is not None:
        E2 = Engine(Profile(ang, L, name), **c.get('engine', {}))
        res['replay_mismatch'] = live_replay(E2, deg, ptr, ch, ndives=c.get('replay', 30))
        res['replay_dives'] = c.get('replay', 30)
        print('  replay mismatches', res['replay_mismatch'], flush=True)
        # estimators
        exact = r['nodes']
        res['knuth'] = {}
        res['ss'] = {}
        # SS type: (depth, #children capped at 8)
        typ = (np.minimum(depth, 60) * 4 + np.minimum(deg, 3)).astype(np.int64)
        for N in NS:
            est = knuth_estimates(deg, ptr, ch, N, R, seed=1000 + N)
            res['knuth'][str(N)] = ratio_stats(est, exact)
            mean_depth = float(depth[deg == 0].mean()) if exact > 1 else 1.0
            probes = max(1, int(round(N / max(1.0, mean_depth))))
            est2 = ss_estimates(deg, ptr, ch, typ, probes, R, seed=5000 + N)
            res['ss'][str(N)] = ratio_stats(est2, exact)
            res['ss'][str(N)]['probes'] = probes
        k = res['knuth']
        print('  knuth median ratio by N:', {N: round(k[N]['median'], 3) for N in k}, flush=True)
        print('  knuth q10/q90 N=1000:', round(k['1000']['q10'], 3), round(k['1000']['q90'], 3), flush=True)
    # negative control
    if eps_ctrl is not None and c.get('s_prof') is not None:
        Lc = c['s_prof'] + eps_ctrl
        prc = Profile(ang, Lc, name + '_ctrl')
        Ec = Engine(prc, **c.get('engine', {}))
        t1 = time.process_time()
        rc = Ec.dfs(stop_on_packing=True, max_nodes=c.get('ctrl_max_nodes', c.get('max_nodes', 2_000_000)),
                    time_limit=c.get('ctrl_time_limit', c.get('time_limit', 600)))
        if rc['packing'] is None and c.get('ctrl_eps2') is not None:
            # fallback control further above the optimum (the first one hit its cap)
            print('  control at s+%.0e not completed (%d nodes); fallback s+%.0e' % (eps_ctrl, rc['nodes'], c['ctrl_eps2']), flush=True)
            Lc = c['s_prof'] + c['ctrl_eps2']
            prc = Profile(ang, Lc, name + '_ctrl2')
            Ec = Engine(prc, **c.get('engine', {}))
            rc = Ec.dfs(stop_on_packing=True, max_nodes=c.get('ctrl_max_nodes', c.get('max_nodes', 2_000_000)),
                        time_limit=c.get('ctrl_time_limit', c.get('time_limit', 600)))
        ctrl = dict(L=Lc, nodes=rc['nodes'], found=rc['packing'] is not None, cpu_s=time.process_time() - t1)
        if rc['packing'] is not None:
            ov, cont = verify_packing(prc, rc['packing'])
            ctrl.update(overlap=float(ov), container=float(cont), ok=bool(ov <= 1e-6 and cont <= 1e-6))
        res['negative_control'] = ctrl
        print('  control at s+%.0e:' % eps_ctrl, ctrl, flush=True)
    out = os.path.join(HERE, 'results', name + '.json')
    json.dump(res, open(out, 'w'), indent=1, default=float)
    return res


if __name__ == '__main__':
    names = ORDER if sys.argv[1:] == ['all'] else sys.argv[1:]
    for nm in names:
        if os.path.exists(os.path.join(HERE, 'results', nm + '.json')):
            print('skip (done)', nm, flush=True)
            continue
        try:
            run_case(nm)
        except Exception as ex:
            import traceback; traceback.print_exc()
            print('FAILED', nm, ex, flush=True)
