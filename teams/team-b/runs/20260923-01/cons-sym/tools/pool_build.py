"""Build the cons-sym candidate pool from run outputs (post-hoc clustering).

python tools/pool_build.py OUT.json [--tau 0.08] [--window 0.35] [--max 400] [--lwin 0.5] TOP1.json TOP2.json ...
(--lwin: only candidates whose L differs from a cluster leader's L by less than lwin are compared; with
deep-polished inputs (src/deep_collect.js) a small lwin such as 1e-6 is used: same local optimum => same L)

Every candidate configuration found in the given top.json files is re-validated
with the independent float validator in geom.py (68 vertices, 136 pairs, vertex
projections on the 4 edge normals). Clustering is POST-HOC (not imposed during
search): candidates sorted by L are greedily assigned to the first cluster
leader within distance tau under geom.distance (min over the 8 container
symmetries and relabellings of max(centre distance + folded angle difference)).
Each leader is also tested for post-hoc symmetry: the set of container
symmetries g with distance(A, gA) < 1e-6.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import geom  # noqa: E402


def collect(paths):
    out = []
    for p in paths:
        d = json.loads(Path(p).read_text())
        for key, lst in d.items():
            if not isinstance(lst, list):
                continue
            for r in lst:
                prov = {k: r[k] for k in ('seed', 'start_index', 'source', 'sigma', 'trial', 'family', 'detail', 'episode', 'cycle', 'disc', 'L_sym',
                                          'L_before_deep', 'deep_applied', 'src_file', 'src_list', 'src_rank') if k in r}
                prov['file'] = p.replace('\\', '/')
                prov['list'] = key
                out.append({'Lf': r['Lf'], 'config': r['config'], 'prov': prov})
    return out


def sym_group(A):
    names = ['e', 'r90', 'r180', 'r270', 'mx', 'my', 'md', 'ma']
    res = []
    for name, ((m00, m01, m10, m11), eps) in zip(names, geom.SYMS):
        B = [(m00 * u + m01 * v, m10 * u + m11 * v, eps * t) for u, v, t in A]
        if geom.distance_fixed(A, B) < 1e-6:  # fixed g: distance() would minimise over g again (always 0)
            res.append(name)
    return res


def main():
    argv = sys.argv[1:]
    out = argv.pop(0)
    opts = {'--tau': 0.08, '--window': 0.35, '--max': 400, '--lwin': 0.5}
    files = []
    while argv:
        a = argv.pop(0)
        if a in opts:
            opts[a] = type(opts[a])(argv.pop(0))
        else:
            files.append(a)
    cands = collect(files)
    cands.sort(key=lambda c: c['Lf'])
    best = cands[0]['Lf']
    cands = [c for c in cands if c['Lf'] <= best + opts['--window']][:opts['--max']]
    clusters = []
    for c in cands:
        L, sq = geom.load(c['config'])
        w, p, arg = geom.float_residuals(L, sq)
        c['wall'], c['pair'], c['worst_pair'] = w, p, arg
        c['feasible_float'] = (w >= -1e-12 and p >= -1e-12)
        A = geom.centred(L, sq)
        c['_A'] = A
        for cl in clusters:
            if abs(cl['L'] - c['Lf']) < opts['--lwin'] and geom.distance(cl['_A'], A) < opts['--tau']:
                cl['members'] += 1
                cl['member_L_max'] = max(cl['member_L_max'], c['Lf'])
                cl['sources'].add(c['prov']['file'].split('/runs/')[-1].split('/top.json')[0] + ':' + c['prov']['list'])
                break
        else:
            clusters.append({'L': c['Lf'], 'lead': c, '_A': A, 'members': 1, 'member_L_max': c['Lf'],
                             'sources': {c['prov']['file'].split('/runs/')[-1].split('/top.json')[0] + ':' + c['prov']['list']}})
    entries = []
    for k, cl in enumerate(clusters):
        c = cl['lead']
        entries.append({'id': f'S{k:03d}', 'L': f"{c['Lf']:.17g}", 'feasible_float': c['feasible_float'],
                        'python_float_wall_residual': c['wall'], 'python_float_pair_residual': c['pair'], 'worst_pair': c['worst_pair'],
                        'cluster_members': cl['members'], 'cluster_member_L_max': f"{cl['member_L_max']:.12g}",
                        'found_in': sorted(cl['sources']), 'provenance': c['prov'],
                        'posthoc_symmetry': sym_group(cl['_A']),
                        'distance_to_pool_best': round(geom.distance(clusters[0]['_A'], cl['_A']), 6),
                        'config': c['config']})
    meta = {'builder': 'tools/pool_build.py', 'inputs': [f.replace('\\', '/') for f in files], 'tau': opts['--tau'], 'window': opts['--window'], 'lwin': opts['--lwin'],
            'candidates_considered': len(cands), 'clusters': len(clusters),
            'metric': 'min over 8 container symmetries and relabellings of max_i(|c_i-c_p(i)| + |fold(theta_i - eps*theta_p(i))|), centred coordinates',
            'clustering_note': 'post-hoc deduplication only; no clustering or symmetry constraint was imposed on the full-space runs'}
    Path(out).write_text(json.dumps({'meta': meta, 'entries': entries}, indent=1) + '\n', encoding='utf-8', newline='\n')
    for e in entries[:40]:
        print(e['id'], e['L'], 'feas' if e['feasible_float'] else 'INFEAS', f"pair={e['python_float_pair_residual']:.2e}", 'members', e['cluster_members'],
              'sym', ','.join(e['posthoc_symmetry']), 'd', e['distance_to_pool_best'], e['found_in'][:3])


if __name__ == '__main__':
    main()
