"""Catalogue of all distinct LP bases (branch-cell optima) with float L < LMAX recorded by scan/walk batches,
each re-solved EXACTLY (exact_lpx.exact_lp from the recorded float basis) and checked by the independent
exact actual-square check (68 vertex-wall, 136 pair SAT).  Master verifier is run on the refined-system
exports (export_scan.py) and on grid-point bests; here only the exact re-solve + own check (cheap).
python catalogue.py OUT.json LMAX CONFIG1.json [CONFIG2 ...]   (scan configs; walk configs with 'stratum' also accepted)
Output entries: campaign, point, key, phase (cold/seeded), signature, exact L (string), compare_U, own check,
cell (class t's, cls, beta, exact basis, stress rows) -> exact positions are reproducible by exact_lpx.exact_lp."""
import json, sys
from pathlib import Path
from fractions import Fraction as F
import exact_lpx as E

HERE = Path(__file__).resolve().parent


def main():
    outp, lmax, cfgs = sys.argv[1], float(sys.argv[2]), sys.argv[3:]
    out = []
    for cp in cfgs:
        cfg = json.load(open(cp, encoding='utf-8'))
        if 'points' in cfg:
            strata = {p['id']: p['stratum'] for p in cfg['points']}
        else:
            strata = {None: cfg['stratum']}
        logp = HERE / cfg['out_dir'] / (cfg['campaign_id'] + '.jsonl')
        cold_hits = set()
        recs = []
        for line in open(logp, encoding='utf-8'):
            r = json.loads(line)
            if r.get('type') == 'record_cold_hit':
                cold_hits.add((r.get('point'), r['key']))
            if r.get('type') == 'record' and r['L'] < lmax:
                recs.append(r)
        for r in recs:
            st = strata[r.get('point')]
            s = r['state']
            cos = [st['classes'][k]['cos'] for k in s['cls']]
            sin = [st['classes'][k]['sin'] for k in s['cls']]
            res, info = E.exact_lp(cos, sin, s['beta'], s['basis'])
            ent = {'campaign': cfg['campaign_id'], 'point': r.get('point'), 'key': r['key'], 'L_float': r['L'],
                   'phase_first': r['first'].get('phase', 'cold' if 'phase' not in r['first'] else r['first']['phase']),
                   'cold_found': (r['first'].get('phase', 'cold') == 'cold') or ((r.get('point'), r['key']) in cold_hits),
                   'sig': r.get('sig'), 'class_t': [c.get('t') for c in st['classes']], 'class_cos': [c['cos'] for c in st['classes']],
                   'class_sin': [c['sin'] for c in st['classes']], 'cls': s['cls'], 'beta': s['beta'], 'lp_info': info}
            if res is None:
                ent['exact'] = 'failed: ' + info.get('error', '?')
            else:
                z = res['z']
                L = z[E.IL]
                cs = [F(v) for v in cos]; ss = [F(v) for v in sin]
                chk = E.check_packing(L, z[:17], z[17:34], cs, ss)
                ent.update({'exact_L': str(L), 'exact_L_float': float(L), 'compare_U': E.compare_U(L),
                            'own_check_admissible': chk['admissible'], 'exact_basis': res['basis'],
                            'stress_rows': [[res['basis'][q], str(res['y'][q])] for q in range(E.NV) if res['y'][q] > 0]})
            out.append(ent)
    json.dump(out, open(outp, 'w', encoding='utf-8', newline='\n'), indent=0)
    ok = [e for e in out if e.get('own_check_admissible')]
    print(json.dumps({'entries': len(out), 'exact_ok': len(ok), 'min_exact_L': min((e['exact_L_float'] for e in ok), default=None),
                      'any_less_than_U': any(e.get('compare_U') == 'less' for e in out)}))


if __name__ == '__main__':
    main()
