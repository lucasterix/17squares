"""e3-burns-rim: FLOAT upper bound for the minimal side L of tied tbnb nodes (the delta-family locator).

For each node: seed with the shadow (fa-nearpack seed_from_config: Hungarian slot/D4-image assignment, projected into
the pieces), find a feasible L (ladder), descend in L (nearpack.solve_at2), a few basin-hopping perturbations, then
exact_verify (Fraction arithmetic, tolerance 0) of the best configuration.  Every reported L with exact_ok=True is an
exact UPPER bound for the node's minimal L (VERIFIZIERT-EXAKT as an upper bound); "nothing below" is FLOAT only.
Also reports the configuration (actual coordinates at side T, i.e. centres scaled by T/L) matched to the shadow's
squares (Hungarian on position/angle distance) and the per-square deviation from the shadow.
Usage: e3_minL.py NODES_JSON(id->classes) IDS(comma|@file|all) SHADOW BUDGET_S OUT_JSONL [seed]"""
import sys, os, json, time, math, resource
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'vendor', 'np')); sys.path.insert(1, HERE)
import nearpack as npk
from scipy.optimize import linear_sum_assignment
from common import load_shadow

LADDER = (4.69, 4.70, 4.72, 4.76, 4.82, 4.90, 5.0, 5.15)


def angdiff(a, b):
    d = (a - b + 45.0) % 90.0 - 45.0
    return d


def match(conf_T, sqs):
    """conf_T: list of (x, y, th_deg) at side T; sqs: shadow at side T -> perm[s] = index in conf_T"""
    n = len(sqs); C = np.zeros((n, n))
    for s, (x, y, th) in enumerate(sqs):
        for j, (u, v, t) in enumerate(conf_T):
            C[s, j] = (x - u) ** 2 + (y - v) ** 2 + (math.radians(angdiff(t, th))) ** 2
    r, c = linear_sum_assignment(C)
    return {int(s): int(j) for s, j in zip(r, c)}


def run_node(classes, sqs, budget, rng, L0s=LADDER):
    nd = npk.Node(classes, 'e3')
    t0 = time.time(); dl = t0 + budget
    sqT = [(x, y, math.radians(th)) for x, y, th in sqs]
    z, imgs, cst = npk.seed_from_config(nd, sqT)
    ok = False; L = None
    for L in L0s:
        z1, im1, ok = npk.solve_at2(z.copy(), imgs.copy(), L, nd, rng, 6)
        if ok:
            z, imgs = z1, im1
            break
        if time.time() > dl:
            break
    if not ok:
        return dict(best_L=None, seed_cost=float(cst), note='no feasible start <= %.2f' % L0s[-1], secs=round(time.time() - t0, 2))
    Lf, zf, imf = L, z, imgs
    step = 0.01; step_min = 2e-5
    while step >= step_min and time.time() < dl:
        Lt = Lf - step
        zt, imt, ok = npk.solve_at2(zf, imf, Lt, nd, rng, 2 if step > 1e-3 else 0)
        if ok:
            Lf, zf, imf = Lt, zt, imt; step = min(step * 1.5, 0.01)
        else:
            step *= 0.35
    nmbh = 0
    while time.time() < dl and nmbh < 12:
        zp, ip = npk.perturb(zf, imf, nd, rng)
        Lt = Lf - 0.001
        zt, it, ok = npk.solve_at2(zp, ip, Lt, nd, rng, 3); nmbh += 1
        if ok:
            Lf, zf, imf = Lt, zt, it
            step = 0.002
            while step >= step_min and time.time() < dl:
                Lt = Lf - step
                zt, imt, ok = npk.solve_at2(zf, imf, Lt, nd, rng, 0)
                if ok:
                    Lf, zf, imf = Lt, zt, imt; step = min(step * 1.5, 0.002)
                else:
                    step *= 0.35
    exact_ok = False; Lx = Lf
    for f in (0, 1e-10, 1e-9, 1e-8, 1e-7, 1e-6):
        okv, ms, info = npk.exact_verify(nd, zf, imf, Lf * (1 + f))
        if okv:
            exact_ok = True; Lx = Lf * (1 + f); break
    conf = npk.actual_config(nd, zf, imf, Lf)
    sc = npk.T / Lf
    confT = [(c['x'] * sc, c['y'] * sc, c['theta_deg']) for c in conf]
    perm = match(confT, sqs)
    dev = {}
    for s, j in perm.items():
        x, y, th = sqs[s]; u, v, t = confT[j]
        dev[s] = (round(u - x, 4), round(v - y, 4), round(angdiff(t, th), 3))
    big = sorted(dev.items(), key=lambda kv: -max(abs(kv[1][0]), abs(kv[1][1]), abs(kv[1][2]) / 20.0))[:4]
    return dict(best_L=Lx, L_minus_T=Lx - npk.T, exact_ok=exact_ok, seed_cost=float(cst), nmbh=nmbh,
                secs=round(time.time() - t0, 2), top_dev=[[s] + list(v) for s, v in big],
                conf_T=[[round(c[0], 6), round(c[1], 6), round(c[2], 4)] for c in (confT[perm[s]] for s in range(17))],
                z=[float(v) for v in zf], imgs=[int(v) for v in imf])


if __name__ == '__main__':
    nodes_f, ids_a, shadow, budget, outf = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), sys.argv[5]
    seed = int(sys.argv[6]) if len(sys.argv) > 6 else 11
    nodes = json.load(open(nodes_f))
    if ids_a == 'all':
        ids = list(nodes)
    elif ids_a.startswith('@'):
        ids = [l.strip() for l in open(ids_a[1:]) if l.strip()]
    else:
        ids = ids_a.split(',')
    _, sqs = load_shadow(shadow)
    done = set()
    if os.path.exists(outf):
        for line in open(outf):
            try:
                done.add(json.loads(line)['id'])
            except ValueError:
                pass
    out = open(outf, 'a')
    rng = np.random.default_rng(seed)
    for nid in ids:
        if nid in done:
            continue
        c0 = resource.getrusage(resource.RUSAGE_SELF).ru_utime
        cls = nodes[nid]['classes'] if isinstance(nodes[nid], dict) else nodes[nid]
        r = run_node(cls, sqs, budget, rng)
        r['id'] = nid; r['cpu'] = round(resource.getrusage(resource.RUSAGE_SELF).ru_utime - c0, 2)
        out.write(json.dumps(r) + '\n'); out.flush()


def conf_from_record(classes, rec, sqs):
    """unrounded configuration of an e3_minL record at side T (centres * T/L), ordered like the shadow `sqs`"""
    nd = npk.Node(classes, 'e3')
    z = np.array(rec['z']); imgs = np.array(rec['imgs'], dtype=np.int64); Lf = float(rec['best_L'])
    conf = npk.actual_config(nd, z, imgs, Lf)
    sc = npk.T / Lf
    confT = [(c['x'] * sc, c['y'] * sc, c['theta_deg']) for c in conf]
    perm = match(confT, sqs)
    return [confT[perm[s]] for s in range(len(sqs))]
