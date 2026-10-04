"""Task 2 driver: re-certify cases of the producer's case lists with the independent box code
(adv_box) and the independent enumeration (adv_patterns, producer universe 'len4').
Usage:
  python adv_run.py full ROW M [NPROC]        every case of (ROW, M)   (dense probes iff M >= 10;
                                              M = 6: the certify_m6 system, no pin filter / midpoints)
  python adv_run.py sample M [NPROC]          the seeded sample samples/sample_F1_mM.json
Writes results/ROW_mM_{full|sample}.json and prints a summary line.  Exit code 0 iff all refuted.
"""
import sys, json, time
from pathlib import Path
from multiprocessing import Pool
import adv_kernel as AK
import adv_patterns as AP
import adv_box as AB

HERE = Path(__file__).resolve().parent
_ROWS = {}


def _row(name):
    if name not in _ROWS:
        _ROWS[name] = AB.Row(name)
    return _ROWS[name]


def work(item):
    row, m, idx, P, X, a = item
    R = _row(row)
    Js = [tuple(J) for J in P] + [tuple(J) for J in X]
    t0 = time.time()
    C = AB.Case(R, Js, a, dense=(m >= 10), mid=(m != 6))
    ok, nodes, reasons, box = C.refute(max_nodes=3000)
    out = {'i': idx, 'ok': ok, 'nodes': nodes, 'reasons': reasons, 'secs': round(time.time() - t0, 3)}
    if not ok:
        out['case'] = {'P': [AP.fmt(J) for J in P], 'X': [AP.fmt(J) for J in X], 'a': list(a)}
        out['box'] = [[str(lo), str(hi)] for lo, hi in box] if box else None
    return out


def main():
    mode = sys.argv[1]
    if mode == 'full':
        row, m = sys.argv[2], int(sys.argv[3]); nproc = int(sys.argv[4]) if len(sys.argv) > 4 else 8
        K = AK.row_constants(row)
        if m == 6:
            # M6 (certify_m6.py): no pin filter, cases = distinct line-count vectors, no midpoint probes
            res = AP.enumerate_cases(K, m, use_pin=False, keep=True, mode='len4')
            seen = {}
            for key, a in res['cases']:
                n = [0] * 8
                for k, v in enumerate(a):
                    n[k] += v; n[k + 1] += v
                seen.setdefault((key, tuple(n)), a)
            cases = sorted((key, a) for (key, n), a in seen.items())
        else:
            res = AP.enumerate_cases(K, m, use_pin=True, keep=True, mode='len4')
            cases = sorted(res['cases'])
        items = [(row, m, i, key[:3], key[3], a) for i, (key, a) in enumerate(cases)]
        tag = '%s_m%d_full' % (row, m)
    else:
        m = int(sys.argv[2]); nproc = int(sys.argv[3]) if len(sys.argv) > 3 else 8
        row = 'F1'
        d = json.loads((HERE / 'samples' / ('sample_F1_m%d.json' % m)).read_text(encoding='utf-8'))
        items = [(row, m, c['i'], [tuple(J) for J in c['P']], [tuple(J) for J in c['X']], tuple(c['a'])) for c in d['sample']]
        tag = '%s_m%d_sample' % (row, m)
    t0 = time.time()
    with Pool(nproc) as pool:
        out = pool.map(work, items, chunksize=4)
    wall = time.time() - t0
    bad = [o for o in out if not o['ok']]
    reasons = {}
    for o in out:
        for k, v in o['reasons'].items():
            reasons[k] = reasons.get(k, 0) + v
    summ = {'level': tag, 'row': row, 'm': m, 'cases': len(out), 'refuted': len(out) - len(bad),
            'not_refuted': bad, 'total_nodes': sum(o['nodes'] for o in out),
            'max_nodes': max(o['nodes'] for o in out), 'cpu_secs': round(sum(o['secs'] for o in out)),
            'wall_secs': round(wall), 'nproc': nproc, 'reasons': reasons}
    (HERE / 'results').mkdir(exist_ok=True)
    (HERE / 'results' / (tag + '.json')).write_text(json.dumps(summ, indent=1) + '\n', encoding='utf-8', newline='\n')
    print(tag, 'cases', len(out), 'refuted', len(out) - len(bad), 'NOT refuted', len(bad),
          'nodes', summ['total_nodes'], 'max', summ['max_nodes'], 'cpu %ds wall %ds' % (summ['cpu_secs'], wall), flush=True)
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main())
