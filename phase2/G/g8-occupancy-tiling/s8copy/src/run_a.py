# run_a.py -- PATH A driver: budget, geometry, per-interval exact minima (S8, own code).
# Data: Kleddamag v1.1.0 certificate (MIT, Copyright (c) 2026 Kleddamag and contributors).
import sys, os, json, time, argparse, resource
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cert_a import load, expand_sites, parse_rules, budget_and_d4, interval_rows, CERT_SHA, CertError
from engine_a import Engine, envelope_poly

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def cpu():
    r = resource.getrusage(resource.RUSAGE_SELF)
    return r.ru_utime + r.ru_stime


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cert', default=os.path.join(HERE, 'data', 'certificate.json'))
    ap.add_argument('--sha', default=CERT_SHA)
    ap.add_argument('--T', default=None, help='frozen-weight target T (rational string); default: certificate')
    ap.add_argument('--start', type=int, default=0)
    ap.add_argument('--end', type=int, default=None)
    ap.add_argument('--only', default=None, help='comma list of interval indices')
    ap.add_argument('--out', required=True)
    ap.add_argument('--receipt', default=os.path.join(HERE, 'data', 'receipt_r464002-global-python.json'))
    a = ap.parse_args()
    t0 = time.time(); c0 = cpu()
    cert, sha = load(a.cert, a.sha if a.sha != 'none' else None)
    S = expand_sites(cert)
    images = parse_rules(cert, S)
    bud = budget_and_d4(cert, S, images)
    L = Fr(cert['L'])
    if a.T is None:
        A = Fr(cert['A']); rows = interval_rows(cert)
        Tval = L / A
    else:
        Tval = Fr(a.T); A = L / Tval
        rows = interval_rows(cert, A=A, recompute_B=True)
    eng = Engine(S, images)
    rec = {}
    if a.receipt and os.path.exists(a.receipt):
        for r in json.load(open(a.receipt))['rows']:
            rec[r['interval']] = r
    if a.only:
        idxs = [int(v) for v in a.only.split(',')]
    else:
        idxs = list(range(a.start, a.end if a.end is not None else len(rows)))
    out = open(a.out, 'w')
    head = dict(kind='header', sha=sha, T=str(Tval), A=str(A), M=bud['M'], budget_units=cert['budget_units'],
                budget=bud, n_intervals=len(rows), abs_weight=eng.terms['abs_weight'],
                n_terms=int(len(eng.terms['t_w'])), n_used_sites=len(eng.used), n_sites=len(S['pts']))
    out.write(json.dumps(head) + '\n'); out.flush()
    for k in idxs:
        row = rows[k]
        poly = envelope_poly(row['r'], L)
        ts = time.time()
        mins, info = eng.min_over_polys(row['t'], row['B'], [poly])
        o = dict(kind='interval', idx=k, t=str(row['t']), min=mins[0], cells=info['cells'][0],
                 n_rects=info['n_rects'], nxc=info['nxc'], nyc=info['nyc'], argmin=info['argmin'][0],
                 sec=round(time.time() - ts, 3))
        if k in rec and a.T is None:
            o['rec_min'] = int(rec[k]['minimum_units']); o['rec_cells'] = int(rec[k]['cells'])
            o['match_min'] = (o['rec_min'] == o['min']); o['match_cells'] = (o['rec_cells'] == o['cells'])
        out.write(json.dumps(o) + '\n'); out.flush()
    out.write(json.dumps(dict(kind='footer', wall=time.time() - t0, cpu=cpu() - c0)) + '\n')
    out.close()


if __name__ == '__main__':
    main()
