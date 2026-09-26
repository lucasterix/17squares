# analyze.py -- g9: statistics of EXACT cell tables (from tables.py) for a library of bundles.
#  * per-cell value distribution relative to M/17 (all cells, per class and orientation-unknown)
#  * kill rates (FLOAT sampling): uniform random 17-subsets of the n*n cells, orientation unknown ('all') and
#    with uniformly random signed orientation class per square ('cls'); 6x6: g8 survivors (uniform samples)
#  * E1 control (exact integer sums; must never be killed at T_U), g8 reference patterns, KKT basins.
import sys, os, json, math, glob, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from fractions import Fraction as Fr
from stats import e1_poses, basins, pose_cells, random_patterns
from common import T_U, T_U2


def load_tables(files, n):
    out = []
    for f in files:
        d = json.load(open(f))
        t = d['n%d' % n]
        out.append(dict(file=os.path.basename(f), T=d['T'], M=int(d['M']), all=np.array(t['all'], object),
                        computed=t.get('classes_computed', [0, 1, 2, 3]),
                        cls=[np.array(c, object) for c in t['cls']], uns=[np.array(c, object) for c in t['uns']],
                        bundle_sha256=d['bundle_sha256']))
    return out


def rel(v, M):
    return float(Fr(17 * int(v), M))


def exact_sum(vals):
    return sum(int(v) for v in vals)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--tables', nargs='+', required=True)
    ap.add_argument('--n', type=int, required=True)
    ap.add_argument('--S', type=int, default=200000)
    ap.add_argument('--surv', default=None, help='npy of g8 survivor patterns (6x6)')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    n = a.n
    tabs = load_tables(a.tables, n)
    rng = np.random.default_rng(2026)
    res = dict(n=n, bundles=[])
    P = random_patterns(n * n, 17, a.S, rng)
    CL = rng.integers(0, 4, size=P.shape)
    SV = np.load(a.surv).astype(np.int64) if a.surv else None
    e1, Ue1 = e1_poses()
    bas = basins()
    lib_kill_all = np.zeros(a.S, bool)
    lib_kill_cls = np.zeros(a.S, bool)
    lib_kill_sv = np.zeros(len(SV), bool) if SV is not None else None
    for tb in tabs:
        M = tb['M']
        T = Fr(tb['T'])
        allv = np.array([int(v) for v in tb['all']], np.int64)
        clsv = np.array([[int(v) for v in c] for c in tb['cls']], np.int64)
        r = dict(file=tb['file'], T=tb['T'], M=M, bundle_sha256=tb['bundle_sha256'], classes_computed=tb['computed'])
        full = len(tb['computed']) == 4
        q = lambda x: [round(float(v), 4) for v in np.quantile(x, [0, 0.25, 0.5, 0.75, 1.0])]
        r['all_rel_q'] = q(17 * allv / M)
        r['cls_rel_q'] = [q(17 * c / M) if kap in tb['computed'] else None for kap, c in enumerate(clsv)]
        r['all_rel_grid'] = [[round(17 * int(allv[j * n + i]) / M, 3) for i in range(n)] for j in reversed(range(n))] if n <= 8 else None
        # kill rates (exact integer test per pattern; sampling FLOAT)
        s_all = allv[P].sum(1)
        k_all = s_all > M
        s_cls = clsv[CL, P].sum(1)
        k_cls = s_cls > M
        r['kill_uniform_all'] = float(k_all.mean())
        r['kill_uniform_randclass'] = float(k_cls.mean())
        r['mean_uniform_all_rel'] = float((s_all / M).mean())
        if full:
            lib_kill_all |= k_all
            lib_kill_cls |= k_cls
        for kap in range(4):
            r['kill_uniform_class%d' % kap] = float((clsv[kap][P].sum(1) > M).mean())
        if SV is not None:
            s_sv = allv[SV].sum(1)
            r['kill_g8_survivors_all'] = float((s_sv > M).mean())
            r['mean_g8_survivors_rel'] = float((s_sv / M).mean())
            if full:
                lib_kill_sv |= s_sv > M
        # E1 control (exact): only meaningful when E1 fits (T >= U)
        if T >= T_U:
            cc = pose_cells(e1, Ue1, T, n)
            s_signed = exact_sum(clsv[c][k] for k, c in cc)
            s_a = exact_sum(allv[k] for k, c in cc)
            r['E1'] = dict(sum_signed=s_signed, sum_all=s_a, M=M, ratio_signed=s_signed / M, ratio_all=s_a / M,
                           killed=bool(s_signed > M or s_a > M), cells=[k for k, c in cc], classes=[c for k, c in cc])
        # KKT basins mapped affinely into the T tiling (near-optimal patterns; not packings at T)
        bl = []
        for (Lb, sq) in bas:
            cc = pose_cells(sq, Lb, T, n)
            s_signed = exact_sum(clsv[c][k] for k, c in cc)
            s_a = exact_sum(allv[k] for k, c in cc)
            bl.append((Lb, s_signed / M, s_a / M))
        bl.sort()
        r['basins'] = dict(count=len(bl), killed_signed=sum(1 for b in bl if b[1] > 1), killed_all=sum(1 for b in bl if b[2] > 1),
                           lowest10=[[round(b[0], 6), round(b[1], 4), round(b[2], 4)] for b in bl[:10]],
                           killed_signed_below_4p69=sum(1 for b in bl if b[1] > 1 and b[0] < 4.69),
                           n_below_4p69=sum(1 for b in bl if b[0] < 4.69))
        res['bundles'].append(r)
        print(json.dumps(dict(file=r['file'], all_med=r['all_rel_q'][2], all_min=r['all_rel_q'][0],
                              cls_med=[None if c is None else c[2] for c in r['cls_rel_q']], kill_all=r['kill_uniform_all'],
                              kill_rc=r['kill_uniform_randclass'], kill_sv=r.get('kill_g8_survivors_all'),
                              E1=None if 'E1' not in r else [round(r['E1']['ratio_signed'], 4), round(r['E1']['ratio_all'], 4), r['E1']['killed']],
                              basins_killed=[r['basins']['killed_signed'], r['basins']['killed_all']])))
    res['library'] = dict(kill_uniform_all=float(lib_kill_all.mean()), kill_uniform_randclass=float(lib_kill_cls.mean()),
                          kill_g8_survivors_all=None if SV is None else float(lib_kill_sv.mean()), S=a.S,
                          n_surv=None if SV is None else int(len(SV)))
    print('library', json.dumps(res['library']))
    json.dump(res, open(a.out, 'w'), indent=1)


if __name__ == '__main__':
    main()
