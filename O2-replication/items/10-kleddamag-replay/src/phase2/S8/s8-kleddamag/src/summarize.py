# summarize.py -- collect S8 results into out/summary.json (own code). Data: Kleddamag v1.1.0 (MIT).
import os, json, glob, statistics
from fractions import Fraction as Fr

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def jl(p):
    return [json.loads(l) for l in open(p)] if os.path.exists(p) else []


def main():
    S = {}
    A = jl(os.path.join(W, 'out', 'pathA_full_T464002.jsonl'))
    rowsA = {r['idx']: r for r in A if r.get('kind') == 'interval'}
    M = A[0]['M']
    G = min(r['min'] for r in rowsA.values())
    S['pathA'] = dict(n=len(rowsA), M=M, Gamma=G, surplus=17 * G - M,
                      binding=[k for k, r in rowsA.items() if r['min'] == G],
                      match_min=sum(r['match_min'] for r in rowsA.values()),
                      match_cells=sum(r['match_cells'] for r in rowsA.values()),
                      cpu=A[-1].get('cpu'), wall=A[-1].get('wall'))
    B = []
    for f in ('pathB_64.jsonl', 'pathB_extra96.jsonl'):
        B += [r for r in jl(os.path.join(W, 'out', f)) if r.get('kind') == 'interval']
    agree = [r['idx'] for r in B if rowsA[r['idx']]['min'] == r['min']]
    dis = [(r['idx'], r['min'], rowsA[r['idx']]['min']) for r in B if rowsA[r['idx']]['min'] != r['min']]
    smallest16 = sorted(rowsA.values(), key=lambda r: (r['min'], r['idx']))[:16]
    S['pathB'] = dict(n=len(B), agree=len(agree), disagree=dis,
                      covers_16_smallest=all(any(b['idx'] == r['idx'] for b in B) for r in smallest16),
                      zero_region_any=any(r['zero_region'] for r in B), sec=sum(r['sec'] for r in B))
    # T-scan
    ts = {}
    for p in sorted(glob.glob(os.path.join(W, 'out', 'tscan_*.jsonl'))):
        L = jl(p)
        rows = [r for r in L if r.get('kind') == 'interval']
        if not rows:
            continue
        T = L[0]['T']
        g = min(r['min'] for r in rows)
        ts[T] = dict(T_float=float(Fr(T)), n=len(rows), complete=(len(rows) == 2048), Gamma=g,
                     ratio=17 * g / M, argmin=[r['idx'] for r in rows if r['min'] == g][:5],
                     frac_intervals_ge_M17=sum(17 * r['min'] >= M for r in rows) / len(rows),
                     median_interval_ratio=statistics.median(17 * r['min'] / M for r in rows),
                     cpu=L[-1].get('cpu') if L[-1].get('kind') == 'footer' else None)
    ts['232001/50000 (main run)'] = dict(T_float=4.64002, n=len(rowsA), complete=True, Gamma=G, ratio=17 * G / M,
                                         argmin=S['pathA']['binding'],
                                         frac_intervals_ge_M17=sum(17 * r['min'] >= M for r in rowsA.values()) / len(rowsA),
                                         median_interval_ratio=statistics.median(17 * r['min'] / M for r in rowsA.values()))
    S['tscan'] = ts
    # probe
    P = [r for r in jl(os.path.join(W, 'out', 'probe_U.jsonl')) if r.get('kind') == 'probe']
    pr = {}
    for k in (4, 8, 16):
        rr = [r for r in P if r['k'] == k]
        if not rr:
            continue
        pooled = sorted(17 * v / M for r in rr for v in r['box_min'])
        per = {}
        for r in rr:
            vals = sorted(17 * v / M for v in r['box_min'])
            per['%.4f' % r['angle_deg']] = dict(interval=r['interval'], env_ratio=r['env_ratio'],
                                                min=vals[0], q25=vals[len(vals) // 4], median=statistics.median(vals),
                                                q75=vals[3 * len(vals) // 4], max=vals[-1],
                                                frac_gt1=sum(v > 1 for v in vals) / len(vals),
                                                min_box_equals_env=(min(r['box_min']) == r['env_min']))
        pr[k] = dict(pooled_median=statistics.median(pooled), pooled_min=pooled[0], pooled_max=pooled[-1],
                     pooled_frac_gt1=sum(v > 1 for v in pooled) / len(pooled),
                     pooled_q25=pooled[len(pooled) // 4], pooled_q75=pooled[3 * len(pooled) // 4], per_angle=per)
    S['probe_U'] = pr
    S['e1_control'] = {k: v for k, v in json.load(open(os.path.join(W, 'out', 'e1_control.json'))).items() if k != 'squares'}
    C = json.load(open(os.path.join(W, 'out', 'controls', 'controls_report.json')))
    S['controls'] = [(c['name'], c['pathA_exit'], c['pathB_static_exit']) for c in C['controls']]
    S['controls_sensitivity'] = C.get('weight_plus1_consistent')
    json.dump(S, open(os.path.join(W, 'out', 'summary.json'), 'w'), indent=1)
    print(json.dumps(S, indent=1)[:6000])


if __name__ == '__main__':
    main()
