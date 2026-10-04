"""Post-hoc comparison of cons-sym pool entries with E1 and with cons-free's pool.

python tools/compare_refs.py POOL.json OUT.json

Read ONLY after the independence gate (B1 and B2 complete and recorded). E1 data:
archive/legacy_workspace/candidate_data.json (x, y, theta used; float precision
suffices for a distance report). cons-free clusters:
teams/team-b/runs/20260923-01/cons-free/pool/pool_all.json (each cluster's config
and structure_family). Metric (geom.distance): min over the 8 container
symmetries and relabellings of max_i(|centre_i - centre_p(i)| + |fold(theta_i - eps*theta_p(i))|),
centred coordinates, no rescaling. Also reports |L - L_ref|.
Discovery-level float comparison; nothing here is a certificate.
"""
import ast
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import geom  # noqa: E402

REPO = HERE.parents[5]
E1_PATH = REPO / 'archive' / 'legacy_workspace' / 'candidate_data.json'
CF_PATH = REPO / 'teams' / 'team-b' / 'runs' / '20260923-01' / 'cons-free' / 'pool' / 'pool_all.json'


def as_obj(v):
    if isinstance(v, str):
        try:
            return json.loads(v)
        except ValueError:
            return ast.literal_eval(v)
    return v


def main():
    pool = json.loads(Path(sys.argv[1]).read_text())
    e1 = json.loads(E1_PATH.read_text())
    L1, sq1 = geom.load(e1)
    A1 = geom.centred(L1, sq1)
    cf = json.loads(CF_PATH.read_text())
    refs = []
    for cl in cf['clusters']:
        cfg = as_obj(cl['config'])
        L, sq = geom.load(cfg)
        refs.append({'cluster': cl['cluster'], 'family': cl.get('structure_family'), 'L': L, 'A': geom.centred(L, sq)})
    out = []
    for e in pool['entries']:
        L, sq = geom.load(e['config'])
        A = geom.centred(L, sq)
        dE1 = geom.distance(A, A1)
        best = None
        for r in refs:
            d = geom.distance(A, r['A'])
            if best is None or d < best[0]:
                best = (d, r)
        rec = {'id': e['id'], 'L': e['L'], 'L_minus_E1_L': float(e['L']) - L1, 'distance_E1': round(dE1, 6),
               'nearest_cons_free_cluster': best[1]['cluster'], 'nearest_cons_free_family': best[1]['family'],
               'nearest_cons_free_L': best[1]['L'], 'distance_nearest_cons_free': round(best[0], 6)}
        out.append(rec)
        print(rec)
    meta = {'tool': 'tools/compare_refs.py', 'pool': sys.argv[1], 'E1': 'archive/legacy_workspace/candidate_data.json',
            'cons_free': 'teams/team-b/runs/20260923-01/cons-free/pool/pool_all.json', 'E1_L_float': L1,
            'metric': 'min over 8 container symmetries and relabellings of max_i(|c_i-c_p(i)| + |fold(theta_i - eps*theta_p(i))|), centred coordinates',
            'note': 'post-hoc, after the independence gate; float discovery-level comparison'}
    Path(sys.argv[2]).write_text(json.dumps({'meta': meta, 'rows': out}, indent=1) + '\n', encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
