"""
Final estimator validation table (recomputed on ALL stored complete trees with the FINAL estimator code).
For every complete tree without packing (results/<case>.json: complete=True, packing_found=False):
  - tree file sha256 must match the value recorded when the tree was built (integrity)
  - exact single-dive moments by bottom-up recursion: E[X] must equal the node count (integer check),
    relvar = E[X^2]/T^2 - 1 (the N-dive estimate has relative s.d. sqrt(relvar/N))
  - Knuth: R=40 repeats of N-dive estimates, N in NS; ratio = estimate / exact
  - SS (Chen, types = (depth, min(#children,3))) at EQUAL node-expansion budget: probes = N*E[path]/cost(probe)
writes results/validation_table.json and results/validation_table.md
"""
import sys, os, json, glob, hashlib, time, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from estimator import build_children, knuth_estimates, knuth_estimates_diag, ss_estimates, ss_cost, exact_moments, ratio_stats

NS = [100, 300, 1000, 3000, 10000]
R = 40


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def main():
    t0 = time.process_time()
    rows = []
    files = sorted(glob.glob(os.path.join(HERE, 'results', 'n*.json')))
    for f in files:
        r = json.load(open(f))
        if not r.get('complete') or r.get('packing_found') or 'tree_file' not in r:
            continue
        tp = os.path.join(HERE, r['tree_file'])
        ok_sha = sha(tp) == r['tree_sha256']
        z = np.load(tp)
        par = z['parents']
        deg, ptr, ch = build_children(par)
        T = len(par)
        m1, m2 = exact_moments(deg, ptr, ch)
        depth = np.zeros(T, dtype=np.int64)
        for v in range(1, T):
            depth[v] = depth[par[v]] + 1
        # expected path length (nodes on a dive) = sum over nodes of P(dive visits v)
        pv = np.zeros(T); pv[0] = 1.0
        for v in range(1, T):
            pv[v] = pv[par[v]] / deg[par[v]]
        epath = float(pv.sum())
        typ = (np.minimum(depth, 60) * 4 + np.minimum(deg, 3)).astype(np.int64)
        cost = ss_cost(deg, ptr, ch, typ)
        row = dict(case=r['case'], branch=('failfirst_viol' if r['case'].endswith('_v') else 'failfirst'),
                   n=len(r['angles']), angles=r['angles'], L=r['L'], s_prof=r.get('s_prof'), nodes=T,
                   nodes_json=r['nodes'], sha_ok=ok_sha, exact_mean_ok=bool(abs(m1 - T) <= 1e-9 * T),
                   relvar=float(m2 / (m1 * m1) - 1.0), maxdepth=int(depth.max()), epath=epath,
                   counts=r['counts'], control=r.get('negative_control'), replay_mismatch=r.get('replay_mismatch'),
                   ss_cost_per_probe=cost, knuth={}, ss={})
        for N in NS:
            est, srv, share = knuth_estimates_diag(deg, ptr, ch, N, R, seed=900000 + N + T)
            row['knuth'][str(N)] = ratio_stats(est, T)
            relv = max(row['relvar'], 1e-300)
            row['knuth'][str(N)].update(sample_relvar_over_exact_median=float(np.median(srv) / relv) if row['relvar'] > 0 else None,
                                        sample_relvar_median=float(np.median(srv)),
                                        max_dive_share_median=float(np.median(share)),
                                        frac_ge_2T=float(np.mean(est >= 2 * T)))
            probes = max(1, int(round(N * epath / cost)))
            est2 = ss_estimates(deg, ptr, ch, typ, probes, R, seed=700000 + N + T)
            row['ss'][str(N)] = ratio_stats(est2, T)
            row['ss'][str(N)]['probes'] = probes
        rows.append(row)
        k = row['knuth']['10000']; s_ = row['ss']['10000']
        print('%-26s T=%8d relvar=%9.3g Epath=%5.1f | Knuth N=1e4 med %.3f q10 %.3f q90 %.3f min %.3f max %.3f | SS med %.3f q10 %.3f q90 %.3f | sha %s mean %s' % (
            row['case'], T, row['relvar'], epath, k['median'], k['q10'], k['q90'], k['min'], k['max'],
            s_['median'], s_['q10'], s_['q90'], ok_sha, row['exact_mean_ok']), flush=True)
    # trend of the exact single-dive relative variance with tree size (FLOAT observation)
    trend = {}
    for rule in ('failfirst', 'failfirst_viol'):
        pts = [(math.log10(w['nodes']), math.log10(w['relvar'])) for w in rows if w['branch'] == rule and w['nodes'] >= 1000 and w['relvar'] > 0]
        if len(pts) >= 3:
            a = np.array(pts)
            slope, icpt = np.polyfit(a[:, 0], a[:, 1], 1)
            trend[rule] = dict(npts=len(pts), slope=float(slope), intercept=float(icpt))
            print('relvar trend %s: log10 relvar = %.3f log10 T %+.3f (%d trees with T>=1e3)' % (rule, slope, icpt, len(pts)))
    # calibration curve: ratio distribution as a function of x = relvar / N (pooled over trees and N)
    bins = [(0, 0.03), (0.03, 0.1), (0.1, 0.3), (0.3, 1), (1, 3), (3, 10), (10, 30), (30, 1e9)]
    curve = []
    for lo_, hi_ in bins:
        for est_name in ('knuth', 'ss'):
            pts = [(w[est_name][str(N)]['median'], w[est_name][str(N)]['q10'], w[est_name][str(N)]['q90'], w['case'], N)
                   for w in rows for N in NS if lo_ <= w['relvar'] / N < hi_ and w['nodes'] >= 100]
            if not pts:
                continue
            med = [p[0] for p in pts]; q10 = [p[1] for p in pts]; q90 = [p[2] for p in pts]
            curve.append(dict(x_lo=lo_, x_hi=hi_, estimator=est_name, npts=len(pts), median_of_medians=float(np.median(med)),
                              min_median=float(min(med)), max_median=float(max(med)), min_q10=float(min(q10)), max_q90=float(max(q90))))
            print('relvar/N in [%g,%g) %-5s pts %3d  median ratio: median %.3f range [%.3f, %.3f]  worst q10 %.3f worst q90 %.3f' % (
                lo_, hi_, est_name, len(pts), np.median(med), min(med), max(med), min(q10), max(q90)))
    json.dump(dict(R=R, NS=NS, rows=rows, trend=trend, curve=curve, cpu_s=time.process_time() - t0),
              open(os.path.join(HERE, 'results', 'validation_table.json'), 'w'), indent=1, default=float)
    # markdown
    L = ['| case | rule | n | nodes | relvar | E[path] | Knuth N=1e4 median | q10 | q90 | min | max | Knuth N=1e3 median | SS N=1e4 median | SS q10 | SS q90 | sample relvar / exact (median, N=1e4) |',
         '|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for w in sorted(rows, key=lambda w: w['nodes']):
        k = w['knuth']['10000']; k3 = w['knuth']['1000']; s_ = w['ss']['10000']
        L.append('| %s | %s | %d | %d | %.3g | %.1f | %.3f | %.3f | %.3f | %.3f | %.3f | %.3f | %.3f | %.3f | %.3f | %s |' % (
            w['case'], 'viol' if w['branch'] == 'failfirst_viol' else 'ff', w['n'], w['nodes'], w['relvar'], w['epath'],
            k['median'], k['q10'], k['q90'], k['min'], k['max'], k3['median'], s_['median'], s_['q10'], s_['q90'],
            ('%.2f' % k['sample_relvar_over_exact_median']) if k.get('sample_relvar_over_exact_median') is not None else '-'))
    open(os.path.join(HERE, 'results', 'validation_table.md'), 'w').write('\n'.join(L) + '\n')
    print('rows', len(rows), 'cpu %.1f' % (time.process_time() - t0))


if __name__ == '__main__':
    main()
