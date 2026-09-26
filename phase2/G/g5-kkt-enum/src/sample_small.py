"""Multistart KKT sampling for small n (FLOAT).

run: random start (C engine modes uniform/axis/bimodal) -> penalty squeeze (numba L-BFGS) -> SLSQP polish ->
contact rows (tol 1e-7) -> KKT stress LP -> framework invariants (D4-canonical WL hashes G0/G1/G2).
Usage: python sample_small.py n seed0 nruns outfile [cpu_limit_seconds]
"""
import sys, json, time, math
import numpy as np
import c_engine as ce
import c_polish as cp
import frame

S_REF = {1: 1.0, 2: 2.0, 3: 2.0, 4: 2.0, 5: 2 + 0.5 ** 0.5, 6: 3.0, 7: 3.0, 8: 3.0, 9: 3.0,
         10: 3 + 0.5 ** 0.5, 11: 3.8771, 12: 4.0, 13: 4.0, 14: 4.0, 15: 4.0, 16: 4.0, 17: 4.6755}
MODES = ('uniform', 'axis', 'bimodal')


def one_run(n, seed):
    rng = np.random.default_rng(seed)
    mode = MODES[seed % 3]
    L0 = 1.15 * S_REF[n] + 0.4
    t0 = time.process_time()
    X, L = ce.start_config(n, rng, mode, L0)
    pol = cp.polish_robust(X, n)
    rec = dict(seed=int(seed), n=n, mode=mode, Lsq=float(L))
    if pol is None or pol['maxover'] >= 1e-11:
        rec['ok'] = False
        rec['cpu'] = time.process_time() - t0
        return rec
    Xp, Lp = pol['X'], pol['L']
    P = np.stack([Xp[:n], Xp[n:2 * n], Xp[2 * n:3 * n]], 1)
    rec['ok'] = True
    rec['L'] = float(Lp)
    a = frame.analyse(P, Lp, tol=1e-7, want_hash=False)
    keep = ('kkt', 'kkt_all_selections', 'n_vv_pairs', 'n_stressed', 'n_rattler', 'm_support', 'rank_support',
            'dim_stress', 'dim_flex1', 'vertex_m', 'vertex_s', 'vertex_indep', 'Fx', 'Fy', 'contact_types',
            'n_contacts', 'max_deg', 'sq_two_contacts', 'sq_all_lines_concurrent', 'n_components',
            'component_wall_pairing_ok', 'square_cut_vertices', 'virtual_work_err')
    for k in keep:
        if k in a:
            rec[k] = a[k]
    if a.get('kkt'):
        rec['canon'] = frame.canonical_hashes(P, Lp, tol=1e-7)
    rec['X'] = [round(float(v), 13) for v in Xp]
    rec['cpu'] = time.process_time() - t0
    return rec


def main():
    n = int(sys.argv[1]); seed0 = int(sys.argv[2]); nruns = int(sys.argv[3]); outf = sys.argv[4]
    cpu_lim = float(sys.argv[5]) if len(sys.argv) > 5 else 1e18
    T0 = time.process_time()
    with open(outf, 'a') as fh:
        for s in range(seed0, seed0 + nruns):
            try:
                rec = one_run(n, s)
            except Exception as ex:  # record and continue
                rec = dict(seed=s, n=n, ok=False, err=repr(ex)[:200])
            fh.write(json.dumps(rec) + '\n')
            fh.flush()
            if time.process_time() - T0 > cpu_lim:
                break
    print('done n=%d cpu=%.1f' % (n, time.process_time() - T0))


if __name__ == '__main__':
    main()
