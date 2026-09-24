"""stress_all.py -- stressed / zero-multiplier partition for ALL 512 first-order-distinct selections of E1
(worker e1-contacts).  Python stdlib only; never run with -O.

Replay (repository root):
    python teams/team-b/runs/20260923-02/e1-contacts/stress_all.py --verify [--start A --end B]
        re-verifies the stored certificates of selections A..B-1 (default all 512; ~2 s each) exactly /
        rigorously (no LP); last line 'STRESS ALL: PASS (n verified)'.
    python teams/team-b/runs/20260923-02/e1-contacts/stress_all.py --produce [--start A --end B]
        (re)computes selections A..B-1: floating-point LPs PROPOSE Z (motions of squares 2, 4, 9, 13 only)
        and a stress, then the certificate is checked exactly (stress_cert.py) and appended to
        stress_all.jsonl (resumable; existing indices are skipped).
    python teams/team-b/runs/20260923-02/e1-contacts/stress_all.py --summary
        writes STRESS_ALL_SUMMARY.json from stress_all.jsonl.

For each selection sigma (one first-order option per closed-contact pair; 2^5 * 4^2 = 512) the record
certifies: (Z) an exact rational motion d, d_L = 0, G d >= 0 exactly, > 0 on Z  => lambda_Z = 0 in every
stress; (P) an exact stress lambda > 0 on P = rows \\ Z (Krawczyk enclosure, lower bound > 0) => sigma
admits no first-order descent (Farkas) and each P row is stressed in some stress; rank(G_P) = |basis|
(nonsingular block + exact null vectors), so the stress is unique iff |P| = rank(G_P).
"""
from fractions import Fraction as Fr
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kexact  # noqa: E402
import inventory  # noqa: E402
import stress  # noqa: E402
import stress_cert  # noqa: E402

JSONL = os.path.join(HERE, 'stress_all.jsonl')
SUMMARY = os.path.join(HERE, 'STRESS_ALL_SUMMARY.json')
MOBILE = (2, 4, 9, 13)


def fstr(q):
    q = Fr(q)
    return f'{q.numerator}/{q.denominator}' if q.denominator != 1 else str(q.numerator)


def setup():
    E = kexact.e1()
    sq = E['sq']
    inv = inventory.inventory(E['L'], sq, want_enclosures=False)
    W, O = stress.build(sq, inv)
    sels = stress.selections(O)
    assert len(sels) == 512
    disj = [k for k, (p, o) in enumerate(O) if len(o) > 1]
    return sq, W, O, sels, disj


def load_done():
    done = {}
    if os.path.exists(JSONL):
        for line in open(JSONL, encoding='utf-8'):
            line = line.strip()
            if line:
                r = json.loads(line)
                done[r['index']] = r
    return done


def sel_label(O, disj, sel):
    return {'%d-%d' % O[k][0]: [f'F{F}(sq{o})' for o, F in O[k][1][sel[k]]['faces']] for k in disj}


def produce_one(sq, W, O, disj, n, sel):
    rows = stress.selection_rows(W, O, sel)
    names = [r[0] for r in rows]
    Gf = stress.to_float(rows)
    Z, d = stress.lp_zero_set_restricted(Gf, MOBILE)
    P = [j for j in range(len(rows)) if j not in Z]
    drop = [c for c, _ in stress_cert.null_vectors(sq, rows, P, Gf)]
    st, lam, tau = stress.lp_max_min_stress_reduced(Gf, P, drop)
    if st != 'optimal' or tau is None or tau < 1e-7:
        # fall back to the unrestricted zero-set LP
        Z, d, _ = stress.lp_zero_set(Gf)
        P = [j for j in range(len(rows)) if j not in Z]
        drop = [c for c, _ in stress_cert.null_vectors(sq, rows, P, Gf)]
        st, lam, tau = stress.lp_max_min_stress_reduced(Gf, P, drop)
        assert st == 'optimal' and tau > 1e-7, f'selection {n}: no strictly positive stress found ({st}, {tau})'
    dm, signs = stress_cert.exact_motion(sq, rows, P, set(Z), d)
    assert all(isinstance(v, Fr) for v in dm.values()), f'selection {n}: motion not rational'
    cert = stress_cert.certify_stress(sq, rows, P, {j: lam[k] for k, j in enumerate(P)}, Gf)
    assert cert['ok'], f'selection {n}: stress certificate failed'
    return {'index': n, 'selection': sel_label(O, disj, sel), 'n_rows': len(rows),
            'Z_rows': [names[j] for j in Z], 'motion_d': {str(c): fstr(v) for c, v in sorted(dm.items())},
            'basis_rows': [names[j] for j in cert['basis']],
            'lambda_fixed_nonbasic': {names[j]: fstr(v) for j, v in cert['fixed'].items()},
            'dropped_equation_columns': cert['dropped_cols'], 'rank_G_P': cert['rank_GP'], 'n_P': len(P),
            'min_lower_bound_basis_multiplier': f"{float(cert['min_lower_basis']):.6e}",
            'krawczyk_err': f"{float(cert['err']):.3e}", 'lp_tau_float': f'{tau:.6e}'}


def verify_one(sq, W, O, disj, n, sel, rec):
    rows = stress.selection_rows(W, O, sel)
    names = [r[0] for r in rows]
    assert rec['index'] == n and rec['selection'] == sel_label(O, disj, sel)
    Z = [names.index(x) for x in rec['Z_rows']]
    P = [j for j in range(len(rows)) if j not in Z]
    dm = {int(c): Fr(v) for c, v in rec['motion_d'].items()}
    signs = stress_cert.check_motion(rows, set(Z), dm)
    assert all(signs[j] > 0 for j in Z)
    Gf = stress.to_float(rows)
    fixed = {names.index(x): Fr(v) for x, v in rec['lambda_fixed_nonbasic'].items()}
    cert = stress_cert.certify_stress(sq, rows, P, None, Gf, fixed)
    assert cert['ok'], f'selection {n}: stress certificate failed'
    assert [names[j] for j in cert['basis']] == rec['basis_rows'], f'selection {n}: basis differs'
    assert cert['rank_GP'] == rec['rank_G_P'] and len(P) == rec['n_P']
    return True


def summary():
    sq, W, O, sels, disj = setup()
    done = load_done()
    assert sorted(done) == list(range(512)), f'{512 - len(done)} selections missing'
    rows_all = {}
    pair_status = {}
    for n, sel in enumerate(sels):
        rec = done[n]
        rows = stress.selection_rows(W, O, sel)
        for name, _ in rows:
            st = 'Z' if name in rec['Z_rows'] else 'P'
            e = rows_all.setdefault(name, {'present_in': 0, 'P': 0, 'Z': 0})
            e['present_in'] += 1
            e[st] += 1
        for (pair, opts), ci in zip(O, sel):
            names = [nm for nm, _ in opts[ci]['rows']]
            key = '%d-%d' % pair
            e = pair_status.setdefault(key, {'stressed_in': 0, 'zero_in': 0})
            if any(nm not in rec['Z_rows'] for nm in names):
                e['stressed_in'] += 1
            else:
                e['zero_in'] += 1
    for name, e in rows_all.items():
        e['status'] = ('stressed in every selection containing it' if e['Z'] == 0 else
                       'zero in every stress of every selection containing it' if e['P'] == 0 else
                       'selection-dependent')
    zsets = {}
    for n in range(512):
        key = tuple(done[n]['Z_rows'])
        zsets.setdefault(key, []).append(n)
    out = {'selections': 512, 'all_certified': True,
           'n_P_range': [min(done[n]['n_P'] for n in done), max(done[n]['n_P'] for n in done)],
           'rank_G_P_range': [min(done[n]['rank_G_P'] for n in done), max(done[n]['rank_G_P'] for n in done)],
           'stress_unique_in_some_selection': any(done[n]['n_P'] == done[n]['rank_G_P'] for n in done),
           'min_certified_lower_bound': min(float(done[n]['min_lower_bound_basis_multiplier']) for n in done),
           'row_status': rows_all,
           'pair_status': pair_status,
           'distinct_Z_sets': [{'Z_rows': list(k), 'count': len(v), 'example_selection': done[v[0]]['selection']}
                               for k, v in sorted(zsets.items(), key=lambda kv: -len(kv[1]))]}
    with open(SUMMARY, 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(out, fh, indent=1, sort_keys=True)
        fh.write('\n')
    print('wrote', SUMMARY)
    print('n_P range', out['n_P_range'], 'rank range', out['rank_G_P_range'], 'unique somewhere',
          out['stress_unique_in_some_selection'], 'min lower bound', out['min_certified_lower_bound'])
    print('distinct Z sets', len(zsets))
    for k, v in sorted(zsets.items(), key=lambda kv: -len(kv[1]))[:12]:
        print(' ', len(v), list(k))


def main():
    args = sys.argv[1:]
    start = int(args[args.index('--start') + 1]) if '--start' in args else 0
    end = int(args[args.index('--end') + 1]) if '--end' in args else 512
    if '--summary' in args:
        summary()
        return
    t0 = time.time()
    sq, W, O, sels, disj = setup()
    if '--produce' in args:
        done = load_done()
        with open(JSONL, 'a', encoding='utf-8', newline='\n') as fh:
            for n in range(start, end):
                if n in done:
                    continue
                rec = produce_one(sq, W, O, disj, n, sels[n])
                fh.write(json.dumps(rec, sort_keys=True) + '\n')
                fh.flush()
                print(f'{n} ok nP={rec["n_P"]} rank={rec["rank_G_P"]} Z={len(rec["Z_rows"])} '
                      f'lb={rec["min_lower_bound_basis_multiplier"]} t={time.time() - t0:.0f}s', flush=True)
        print('PRODUCE DONE')
        return
    if '--verify' in args:
        done = load_done()
        cnt = 0
        for n in range(start, end):
            verify_one(sq, W, O, disj, n, sels[n], done[n])
            cnt += 1
        print(f'time {time.time() - t0:.1f} s')
        print(f'STRESS ALL: PASS ({cnt} verified)')
        return
    print(__doc__)


if __name__ == '__main__':
    main()
