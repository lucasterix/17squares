"""Aggregate the n=17 basin framework census (FLOAT)."""
import json, collections
import numpy as np

R = [json.loads(l) for l in open('../out/basins_frames.jsonl')]
out = {}


def summ(sel, tag):
    s = {}
    s['count'] = len(sel)
    s['kkt'] = sum(1 for r in sel if r.get('kkt'))
    s['kkt_all_selections'] = sum(1 for r in sel if r.get('kkt_all_selections'))
    s['with_vv'] = sum(1 for r in sel if r.get('n_vv_pairs', 0) > 0)
    k = [r for r in sel if r.get('kkt')]
    def hist(key):
        return dict(sorted(collections.Counter(r[key] for r in k if key in r).items()))
    s['n_stressed'] = hist('n_stressed')
    s['n_rattler'] = hist('n_rattler')
    s['m_support_range'] = [min(r['m_support'] for r in k), max(r['m_support'] for r in k)]
    s['dim_flex1'] = hist('dim_flex1')
    s['dim_stress'] = hist('dim_stress')
    s['isostatic_generic'] = sum(1 for r in k if r['dim_flex1'] == 0 and r['dim_stress'] == 0)
    s['m_minus_3s1'] = hist_vals([r['m_support'] - r['maxwell_3s1'] for r in k])
    s['vertex_indep'] = sum(1 for r in k if r.get('vertex_indep'))
    s['vertex_le_3s1'] = sum(1 for r in k if r.get('vertex_le_3s1'))
    s['vertex_m_minus_3s1'] = hist_vals([r['vertex_m'] - (3 * r['vertex_s'] + 1) for r in k if 'vertex_m' in r])
    s['Fx_range'] = [min(r['Fx'] for r in k), max(r['Fx'] for r in k)]
    s['min_Fy_Fx'] = min(min(r['Fx'], r['Fy']) for r in k)
    s['virtual_work_err_max'] = max(r['virtual_work_err'] for r in k)
    s['d_min_wall'] = min(r['d_min_wall'] for r in k)
    s['d_min_pair'] = min(r['d_min_pair'] for r in k)
    ct = collections.Counter()
    for r in k:
        ct.update(r['contact_types'])
    s['contact_types_total'] = dict(ct)
    s['contact_types_mean'] = {a: round(b / len(k), 2) for a, b in ct.items()}
    s['n_contacts_range'] = [min(r['n_contacts'] for r in k), max(r['n_contacts'] for r in k)]
    dh = collections.Counter()
    for r in k:
        dh.update({int(a): b for a, b in r['deg_hist'].items()})
    s['deg_hist_total'] = dict(sorted(dh.items()))
    nh = collections.Counter()
    for r in k:
        nh.update({int(a): b for a, b in r['ncontact_hist'].items()})
    s['ncontact_hist_total'] = dict(sorted(nh.items()))
    s['max_deg'] = max(r['max_deg'] for r in k)
    s['sq_two_contacts_total'] = sum(r['sq_two_contacts'] for r in k)
    s['basins_with_two_contact_square'] = sum(1 for r in k if r['sq_two_contacts'] > 0)
    s['sq_parallel_forces_only_total'] = sum(r['sq_parallel_forces_only'] for r in k)
    s['sq_all_lines_concurrent_total'] = sum(r['sq_all_lines_concurrent'] for r in k)
    s['n_components'] = hist('n_components')
    s['component_wall_pairing_ok'] = sum(1 for r in k if r['component_wall_pairing_ok'])
    s['square_cut_vertices_total'] = sum(r['square_cut_vertices'] for r in k)
    s['ground_is_cut'] = sum(1 for r in k if r['ground_is_cut'])
    s['euler_ok'] = sum(1 for r in k if r['euler_ok'])
    for lev in ('G0', 'G1', 'G2'):
        s['distinct_' + lev] = len(set(r['canon'][lev] for r in k if r.get('canon')))
    s['distinct_L_levels_1e-6'] = len(set(round(r['L'], 6) for r in k))
    s['distinct_L_G1'] = len(set((round(r['L'], 6), r['canon']['G1']) for r in k if r.get('canon')))
    out[tag] = s


def hist_vals(v):
    return dict(sorted(collections.Counter(v).items()))


summ(R, 'all_194')
summ([r for r in R if r['L'] < 4.70], 'below_4.70')
summ([r for r in R if r['L'] < 4.6755300936 + 0.005], 'below_U+0.005')
json.dump(out, open('../out/basins_summary.json', 'w'), indent=1)
for tag, s in out.items():
    print('==', tag)
    for a, b in s.items():
        print(' ', a, b)
# per-basin table below 4.70
with open('../out/basins_table_below_4p70.txt', 'w') as fh:
    fh.write('id L ns rat m rank flex1 dimS vtx_m Fx VE EE VV VW EW maxdeg two G1\n')
    for r in R:
        if r['L'] >= 4.70 or not r.get('kkt'):
            continue
        c = r['contact_types']
        fh.write('%s %.7f %d %d %d %d %d %d %d %.3f %d %d %d %d %d %d %d %s\n' % (
            r['id'], r['L'], r['n_stressed'], r['n_rattler'], r['m_support'], r['rank_support'], r['dim_flex1'],
            r['dim_stress'], r.get('vertex_m', -1), r['Fx'], c['VE'], c['EE'], c['VV'], c['VW'], c['EW'], r['max_deg'],
            r['sq_two_contacts'], r['canon']['G1']))
