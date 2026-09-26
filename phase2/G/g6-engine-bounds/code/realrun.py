"""
Real (non-offline) complete DFS runs of G6 variants that change the tree (tightening / forcing), on the validated
S2.1 cases, with the negative control at s_prof + 1e-3 (must find a packing that passes verify_packing).
usage: python realrun.py --var=<name> <case> [<case> ...]     writes results/real_<var>_<case>.json
"""
import os, sys, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from engine6 import *            # noqa
import engine6 as E6
sys.path.insert(0, E6.BASE)
from engine import verify_packing
from estimator import build_children, exact_moments
from instrument import case_params

G = os.path.dirname(HERE)


def build(var, prof, ekw):
    """variants: base | f | g | fplus | fplus_g | ... (comma-free names).  returns engine."""
    parts = var.split('_')
    tight = []
    eng = Engine6T(prof, tighteners=[], lpbox=('B' in parts), **ekw)
    for p_ in parts:
        if p_ in ('base', 'B'):
            pass
        elif p_ == 'f':
            eng.closers.append(ChainClosure(prof, 'faces+diag'))
        elif p_ == 'fplus':
            tight.append(ChainTighten(prof, 'faces+diag'))
        elif p_ == 'fplusg':      # grid directions
            tight.append(ChainTighten(prof, 'faces+diag+grid'))
        elif p_ == 'g':
            eng.closers.append(SupportClosure(prof, eng))
        elif p_ == 'gplus':
            from support6 import SupportForce
            tight.append(SupportForce(prof, eng))
        elif p_ == 'p':
            from probe6 import Probe
            tight.append(Probe(prof))
        elif p_.startswith('pcsr'):
            from probe6 import ProbeSemi
            t_ = ProbeSemi(prof, maxcnt=8, thr=1e-6)
            t_.cmaxround = int(p_[4:])
            t_.name = p_
            tight.append(t_)
        elif p_.startswith('pcsn'):
            from probe6 import ProbeSemi
            t_ = ProbeSemi(prof, maxcnt=8, thr=1e-6)
            g_ = p_[4:]
            t_.gate = float(g_) / 100.0 if g_ else None
            t_.nsurv_branch = True
            t_.name = p_
            tight.append(t_)
        elif p_.startswith('pcsg'):
            from probe6 import ProbeSemi
            t_ = ProbeSemi(prof, maxcnt=8, thr=1e-6)
            t_.gate = float(p_[4:]) / 100.0
            t_.name = p_
            tight.append(t_)
        elif p_ == 'pcsij':
            from probe6 import ProbeSemi
            t_ = ProbeSemi(prof, maxcnt=8, thr=1e9)
            t_.name = p_
            tight.append(t_)
        elif p_ in ('pcsx', 'pcsy'):
            from probe6 import ProbeSemi
            tight.append(ProbeSemi(prof, maxcnt=8, thr=1e-2 if p_ == 'pcsx' else 5e-2))
        elif p_.startswith('pcs'):
            from probe6 import ProbeSemi
            tight.append(ProbeSemi(prof, maxcnt=int(p_[3:]) if len(p_) > 3 else 8))
        elif p_.startswith('pci'):
            from probe6 import ProbeInc
            tight.append(ProbeInc(prof, maxcnt=int(p_[3:]) if len(p_) > 3 else 8))
        elif p_ == 'pc':
            from probe6 import Probe
            tight.append(Probe(prof, chain=True))
        elif p_.startswith('hc'):
            eng.hull_rounds = int(p_[2:]) if len(p_) > 2 else 3
        elif p_ == 'h':
            from charge6 import ChargeClosure6
            eng.closers.append(ChargeClosure6(prof, k=64))
        else:
            raise KeyError(p_)
    eng.tighteners = tight
    return eng


def run(var, case, max_nodes=3_000_000, time_limit=2400, control=True):
    ang, L, ekw = case_params(case)
    r0 = json.load(open(os.path.join(G, 'base', 'results', case + '.json')))
    prof = Profile(ang, L, case)
    eng = build(var, prof, ekw)
    t0 = time.process_time()
    r = eng.dfs(stop_on_packing=True, store=True, max_nodes=max_nodes, time_limit=time_limit)
    cpu = time.process_time() - t0
    N = r['nodes']
    res = dict(case=case, var=var, n=prof.n, L=L, nodes=N, complete=r['complete'], packing=r['packing'] is not None,
               cpu_s=cpu, ms_per_node=1e3 * cpu / N, base_nodes=r0['nodes'], base_cpu_s=r0['cpu_s'],
               factor=r0['nodes'] / N, lp=r['lp'], counts=dict(zip(OUT_NAMES, r['counts'])))
    if r['packing'] is not None:
        ov, cont = verify_packing(prof, r['packing'])
        res['packing_verify'] = [float(ov), float(cont)]
    if r['complete'] and r['packing'] is None:
        deg, ptr, ch = build_children(r['parents'])
        m1, m2 = exact_moments(deg, ptr, ch)
        res['relvar'] = float(m2 / m1 ** 2 - 1)
    tstats = {}
    for t in eng.tighteners + eng.closers:
        tstats[t.name] = dict(cpu_s=t.cpu, calls=t.calls, closed=int(getattr(t, 'closed', 0)))
    if getattr(eng, 'hull_rounds', 0):
        tstats['hc'] = dict(rows=int(eng.hull_rows), closed=int(eng.hull_closed))
    res['test_stats'] = tstats
    if control and r0.get('s_prof'):
        Lc = r0['s_prof'] + 1e-3
        prc = Profile(ang, Lc, case + '_ctrl')
        ec = build(var, prc, ekw)
        t1 = time.process_time()
        rc = ec.dfs(stop_on_packing=True, max_nodes=max_nodes, time_limit=time_limit)
        ctrl = dict(L=Lc, nodes=rc['nodes'], found=rc['packing'] is not None, complete=rc['complete'],
                    cpu_s=time.process_time() - t1, base_nodes=r0.get('negative_control', {}).get('nodes'))
        if rc['packing'] is not None:
            ov, cont = verify_packing(prc, rc['packing'])
            ctrl.update(overlap=float(ov), container=float(cont), ok=bool(ov <= 1e-6 and cont <= 1e-6))
        res['negative_control'] = ctrl
    return res


if __name__ == '__main__':
    args = sys.argv[1:]
    var = 'base'
    if args and args[0].startswith('--var='):
        var = args[0].split('=')[1]
        args = args[1:]
    for case in args:
        out = os.path.join(G, 'results', 'real_%s_%s.json' % (var, case))
        if os.path.exists(out):
            print('skip', var, case, flush=True)
            continue
        res = run(var, case)
        json.dump(res, open(out, 'w'), indent=1, default=float)
        nc = res.get('negative_control', {})
        print('%s %s N=%d (base %d, x%.2f) complete=%s pk=%s cpu=%.1fs %.3f ms/node | ctrl found=%s ok=%s nodes=%s' % (
            var, case, res['nodes'], res['base_nodes'], res['factor'], res['complete'], res['packing'], res['cpu_s'],
            res['ms_per_node'], nc.get('found'), nc.get('ok'), nc.get('nodes')), flush=True)
