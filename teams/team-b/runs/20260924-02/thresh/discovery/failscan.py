#!/usr/bin/env python3
"""DISCOVERY ONLY (not a verifier): run the exact kernel of ../thr_verify.py over all top-level
boxes with a per-task failure cap and node budget, and dump failing boxes (charge lower bound
< W0 on a box of width < minw) as extra placements for mdisc.js --extra.  A clean run here is
NOT an acceptance; only ../thr_verify.py decides.

usage: python failscan.py CERT OUT.json [--procs 3] [--minw 1e-3] [--cap 20] [--budget 300000]
"""
import sys, os, json, time, argparse
from fractions import Fraction
import concurrent.futures as cf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import thr_verify as tv  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cert'); ap.add_argument('out')
    ap.add_argument('--procs', type=int, default=3)
    ap.add_argument('--minw', default='1e-3')
    ap.add_argument('--cap', type=int, default=20)
    ap.add_argument('--budget', type=int, default=300000)
    ap.add_argument('--grid', type=int, default=16)
    ap.add_argument('--tgrid', type=int, default=8)
    a = ap.parse_args()
    t0 = time.time()
    raw = open(a.cert, 'rb').read()
    K, Lint, Hint, W0, sites, feats = tv.parse_cert_bytes(raw)
    bad, tot, parts = tv.exact_checks(K, Lint, Hint, W0, sites, feats, 17)
    print('exact checks:', 'PASS' if not bad else bad[:3], 'budget/W0 = %.6f' % (tot / W0), flush=True)
    boxes, half, TMs = tv.build_tasks(K, Lint, a.grid, a.tgrid)
    S, T = K + tv.EXTRA, tv.TMD_LOG + tv.EXTRA
    mw = Fraction(a.minw)
    minw_s = max(2, (mw.numerator << S) // mw.denominator)
    minw_t = max(2, (mw.numerator << T) // mw.denominator)
    fails = []
    nodes = ntask_fail = nbudget = 0
    with cf.ProcessPoolExecutor(max_workers=a.procs, initializer=tv.worker_init,
                                initargs=(sites, feats, K, Lint, Hint, W0, a.cap)) as ex:
        futs = [ex.submit(tv.solve_task, (tid, box, minw_s, minw_t, a.cap, a.budget))
                for tid, box in enumerate(boxes)]
        for fu in cf.as_completed(futs):
            r = fu.result()
            nodes += r['nodes']
            if r['nfails']:
                ntask_fail += 1
            if r['status'] == 'budget-exhausted':
                nbudget += 1
            fails.extend(r['fails'])
    fails.sort(key=lambda fb: fb[6])
    out = [[(x0 + x1) / 2 ** (S + 1), (y0 + y1) / 2 ** (S + 1), (t0 + t1) / 2 ** (T + 1), tw / W0]
           for (x0, x1, y0, y1, t0, t1, tw) in fails]
    with open(a.out, 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'cert': a.cert, 'fails': out}, f)
    print(f'nodes {nodes}, tasks with failures {ntask_fail}/{len(boxes)}, budget-stopped tasks {nbudget}, '
          f'fail boxes {len(out)}, min charge lb {out[0][3] if out else None}, time {time.time() - t0:.1f}s')


if __name__ == '__main__':
    main()
