"""
Offline measurement of pure closure tests on the S2.1 validated complete trees.
For a case: re-run the complete DFS with Engine6 (identical tree; checked against the stored S2.1 tree: parents and
outcomes arrays equal) while a Recorder evaluates every test at every node that reaches the closure point.
Then, for every subset of tests, the pruned tree size is exact: a node whose test fires becomes a leaf.
usage: python instrument.py <case> [<case> ...]   (writes results/instr_<case>.json and masks/<case>.npz)
"""
import os, sys, json, time, hashlib, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from engine6 import *            # noqa
import engine6 as E6
sys.path.insert(0, E6.BASE)
from estimator import build_children, exact_moments

G = os.path.dirname(HERE)


def load_stored(case):
    z = np.load(os.path.join(G, 'base', 'trees', case + '.npz'))
    return z['parents'], z['outs']


def case_params(case):
    """angles, L and engine options of a validated S2.1 case, from the stored S2.1 result json (the '_v' suffix
    means branch='failfirst_viol', as in S2.1 cases.py / batch3.py)."""
    r0 = json.load(open(os.path.join(G, 'base', 'results', case + '.json')))
    ekw = dict(branch='failfirst_viol') if case.endswith('_v') else {}
    return r0['angles'], r0['L'], ekw


def make_tests(prof, eng, which, charge_k=None):
    tests = []
    names = []
    for w in which:
        if w == 'f':
            tests.append(ChainClosure(prof, 'faces+diag')); names.append('f')
        elif w == 'f0':
            tests.append(ChainClosure(prof, 'faces')); names.append('f0')
        elif w == 'fg':
            tests.append(ChainClosure(prof, 'faces+diag+grid')); names.append('fg')
        elif w == 'g':
            tests.append(SupportClosure(prof, eng)); names.append('g')
        elif w == 'h':
            from charge6 import ChargeClosure6
            tests.append(ChargeClosure6(prof, k=charge_k or 64)); names.append('h')
        else:
            raise KeyError(w)
    return tests, names


def run(case, which=('f', 'g'), charge_k=64, max_nodes=2_000_000, time_limit=3000):
    ang, L, ekw = case_params(case)
    prof = Profile(ang, L, case)
    eng = Engine6(prof, **ekw)
    tests, names = make_tests(prof, eng, which, charge_k)
    rec = Recorder(tests)
    eng.recorder = rec
    t0 = time.process_time()
    r = eng.dfs(stop_on_packing=True, store=True, max_nodes=max_nodes, time_limit=time_limit)
    cpu = time.process_time() - t0
    par, outs = r['parents'], r['outs']
    sp, so = load_stored(case)
    same = (len(par) == len(sp)) and bool(np.array_equal(par, sp)) and bool(np.array_equal(outs, so))
    N = len(par)
    mask = rec.mask[:N].copy()
    res = dict(case=case, n=prof.n, L=L, angles=ang, nodes=N, complete=r['complete'], identical_to_stored=same,
               packing=r['packing'] is not None, cpu_s=cpu, evals=rec.evals, tests=names,
               test_cpu_s={nm: t.cpu for nm, t in zip(names, tests)},
               test_calls={nm: t.calls for nm, t in zip(names, tests)},
               fires={nm: int(((mask >> k) & 1).sum()) for k, nm in enumerate(names)})
    for nm, t in zip(names, tests):
        if hasattr(t, 'hist'):
            res['dir_hist_' + nm] = dict(zip([str(d) for d in t.dirs_deg], t.hist.tolist()))
        if hasattr(t, 'fires_sq'):
            res['fires_sq_' + nm] = t.fires_sq.tolist()
    # base engine cost without tests (per node) is estimated as (cpu - sum test cpu)/N
    res['base_ms_per_node'] = 1e3 * (cpu - sum(t.cpu for t in tests)) / N
    res['test_ms_per_eval'] = {nm: 1e3 * t.cpu / max(1, t.calls) for nm, t in zip(names, tests)}
    deg, ptr, ch = build_children(par)
    m1, m2 = exact_moments(deg, ptr, ch)
    res['relvar'] = float(m2 / m1 ** 2 - 1)
    combos = {}
    for kk in range(1, len(names) + 1):
        for sub in itertools.combinations(range(len(names)), kk):
            bits = sum(1 << k for k in sub)
            fire = (mask & bits) != 0
            size, alive = pruned_size(par, fire)
            # exact relvar of the pruned tree
            keep = np.nonzero(alive)[0]
            newid = -np.ones(N, dtype=np.int64); newid[keep] = np.arange(len(keep))
            ppar = np.where(par[keep] >= 0, newid[np.maximum(par[keep], 0)], -1)
            d2, p2, c2 = build_children(ppar)
            a1, a2 = exact_moments(d2, p2, c2)
            combos['+'.join(names[k] for k in sub)] = dict(size=size, factor=N / size, relvar=float(a2 / a1 ** 2 - 1),
                                                          closed_leaves=int((fire & alive).sum()))
    res['combos'] = combos
    os.makedirs(os.path.join(G, 'masks'), exist_ok=True)
    np.savez_compressed(os.path.join(G, 'masks', case + '_' + '-'.join(names) + '.npz'), mask=mask)
    return res


if __name__ == '__main__':
    args = sys.argv[1:]
    which = ('f', 'g')
    if args and args[0].startswith('--tests='):
        which = tuple(args[0].split('=')[1].split(','))
        args = args[1:]
    os.makedirs(os.path.join(G, 'results'), exist_ok=True)
    for case in args:
        tag = '-'.join(which)
        out = os.path.join(G, 'results', 'instr_%s_%s.json' % (case, tag))
        if os.path.exists(out):
            print('skip', case, flush=True)
            continue
        res = run(case, which)
        json.dump(res, open(out, 'w'), indent=1, default=float)
        cb = res['combos']
        print('%s N=%d same=%s cpu=%.1fs base %.3f ms/node | %s | %s' % (
            case, res['nodes'], res['identical_to_stored'], res['cpu_s'], res['base_ms_per_node'],
            ' '.join('%s:%.2fx' % (k, v['factor']) for k, v in cb.items()),
            ' '.join('%s:%.3fms' % (k, v) for k, v in res['test_ms_per_eval'].items())), flush=True)
