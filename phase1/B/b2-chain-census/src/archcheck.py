"""Completeness cross-check (FLOAT): re-polish every arch-structural census row with L < 4.70 whose L does not match a
basins_all level (1e-6) with probe-structure's SLSQP polish, test KKT (full stress LP feasible), and match the result
against basins_all.  New KKT levels are analysed with the census pipeline.  Rule 8: any feasible L < U is reported.
Usage: python archcheck.py <out.jsonl> <worker> <nworkers>"""
import sys, os, json, time
sys.dont_write_bytecode = True
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ARCH = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/work/arch-structural'
PS = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/work/probe-structure'
from cclib import normalize, contact_rows, build_A, e_vec, lp_feasible, pair_sep
U = 4.675530093604550951634


def main():
    outp, wid, nw = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    sys.path.insert(1, ARCH)
    from pk import load
    sys.path.insert(1, PS)
    from polish import polish_robust
    C = json.load(open(os.path.join(ARCH, 'census.json')))
    B = json.load(open(os.path.join(os.path.dirname(HERE), 'data', 'basins_all_copy.json')))
    Ls = np.array(sorted(r['L'] for r in B))
    rows = [(L, p) for L, p, f in C if L < 4.70 and np.abs(Ls - L).min() >= 1e-6]
    with open(outp, 'a') as fo:
        for q, (L0, p) in enumerate(rows):
            if q % nw != wid:
                continue
            t0 = time.time()
            r = load(os.path.join(ARCH, p))
            rec = dict(q=q, L0=L0, path=p)
            if r is None:
                rec['err'] = 'load'
            else:
                L, S = r
                try:
                    out = polish_robust(np.array(S, float), pair_cut=1.7, maxiter=400)
                    P, Lp, w, h = normalize(out['P'])
                    rec.update(L=Lp, maxover=out['maxover'])
                    rows_ = contact_rows(P, Lp, 1e-7)
                    nonvv = np.array([k for k in range(len(rows_)) if not rows_[k]['vv']], int)
                    A = build_A(rows_, 17, 'full'); e = e_vec(17, 'full')
                    ok, _ = lp_feasible(A, e, nonvv)
                    if not ok:
                        ok, _ = lp_feasible(A, e, np.arange(len(rows_)))
                        rec['disj'] = True
                    rec['kkt'] = bool(ok)
                    dmin = float(np.abs(Ls - Lp).min())
                    rec['dist_to_catalogue'] = dmin
                    rec['sq'] = P.tolist()
                    if Lp < U - 1e-9 and out['maxover'] < 1e-9:
                        rec['ALERT_BELOW_U'] = True
                except Exception as ex:
                    rec['err'] = repr(ex)
            rec['time'] = time.time() - t0
            fo.write(json.dumps(rec) + '\n'); fo.flush()
            print(q, '%.7f' % L0, '->', '%.7f' % rec.get('L', -1), 'kkt', rec.get('kkt'), 'dist %.1e' % rec.get('dist_to_catalogue', -1),
                  '%.1fs' % rec['time'], flush=True)


if __name__ == '__main__':
    main()
