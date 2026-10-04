"""Records check of cons-assembly campaign records, pool and exports (read-only; no producer imports).

Checks per campaign record (CONSTRUCTION_RULES rule 4 / campaign.example.json at ba22bc4):
  required keys present; lower_bound_implication == 'none'; runner snapshot exists and its SHA-256
  (bytes on disk) equals runner_snapshot_sha256; candidate paths exist; if an exact export is named,
  its L equals exact_check.L_exact and lies within [L_float, L_float*(1+2e-10)+1e-12] of the stated
  polished float side; float residuals are labelled as discovery in residual_convention.
Pool: every exact/final export L matches exact_final_summary L_exact and pool_final L (float) the same way.
Text: scan all producer JSON/py for lower-bound wording.
Usage: python records_check.py   (writes out/records_check.json)
"""
import glob
import hashlib
import json
import re
from fractions import Fraction as Q
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROD = HERE.parent / 'cons-assembly'
REPO = HERE.parents[4]
REQ = ['campaign_id', 'family', 'runner_path', 'seed', 'start_family', 'uses_E1_geometry', 'free_variables',
       'imposed_restrictions', 'actual_budget', 'termination_reason', 'candidate_paths', 'best_numerical_side',
       'minimum_wall_residual', 'minimum_pair_residual', 'residual_convention', 'exact_check',
       'lower_bound_implication', 'next_experiment']


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def rp(p):
    return REPO / p


def near(Lx, Lf):
    return Q(Lf) <= Lx <= Q(Lf) * (1 + Q(2, 10 ** 10)) + Q(1, 10 ** 12)


def main():
    out = {'campaigns': [], 'issues': []}
    for f in sorted(glob.glob(str(PROD / 'campaigns' / '*.json'))):
        d = json.loads(Path(f).read_text(encoding='utf-8'))
        cid = d.get('campaign_id')
        row = {'id': cid, 'missing': [k for k in REQ if k not in d]}
        row['lb_none'] = d.get('lower_bound_implication') == 'none'
        snap = d.get('runner_snapshot')
        row['snapshot_hash_ok'] = bool(snap) and rp(snap).exists() and sha(rp(snap)) == d.get('runner_snapshot_sha256')
        row['candidate_paths_exist'] = all(rp(p).exists() for p in d.get('candidate_paths') or [])
        rc = d.get('residual_convention', '')
        row['residuals_labelled_discovery'] = ('float' in rc) and ('NOT feasibility' in rc or 'discovery' in rc)
        ab = d.get('actual_budget') or {}
        row['budget'] = {k: ab.get(k) for k in ('wall_s', 'starts_completed', 'starts_failed_or_unsuccessful',
                                                 'basin_hopping_moves_total', 'penalty_evaluations_total')}
        row['best_numerical_side'] = d.get('best_numerical_side')
        ec = d.get('exact_check') or {}
        cp = ec.get('candidate_path')
        if cp:
            ex = json.loads(rp(cp).read_text())
            Lx = Q(ex['L'])
            row['export_L'] = ex['L']
            row['export_L_matches_record'] = ex['L'] == ec.get('L_exact')
            sp = d.get('slp_polish') or {}
            Lf = sp.get('L_slp_float', d.get('best_numerical_side'))
            row['L_float_ref'] = Lf
            row['export_L_consistent_with_float'] = near(Lx, Lf) if Lf is not None else None
            vo = ec.get('output_path')
            if vo and rp(vo).exists():
                v = json.loads(rp(vo).read_text())
                row['stored_verifier'] = [v.get('geometry'), v.get('L'), v.get('comparison_to_reference_U'),
                                          v.get('input_sha256') == sha(rp(cp))]
        for k in ('missing',):
            if row[k]:
                out['issues'].append('%s: missing keys %s' % (cid, row[k]))
        for k in ('lb_none', 'snapshot_hash_ok', 'candidate_paths_exist'):
            if not row[k]:
                out['issues'].append('%s: %s false' % (cid, k))
        if row.get('export_L_consistent_with_float') is False:
            out['issues'].append('%s: export L %s not within inflation of float %s' % (cid, row['export_L'], row['L_float_ref']))
        out['campaigns'].append(row)
    # final pool vs exports
    pf = json.loads((PROD / 'pool' / 'pool_final.json').read_text())
    ef = json.loads((PROD / 'pool' / 'exact_final_summary.json').read_text())
    cand = {c['id']: c for c in pf['candidates']}
    prow = []
    for r in ef['rows']:
        ex = json.loads(rp(r['candidate_path']).read_text())
        c = cand.get(r['id'])
        ok = ex['L'] == r['L_exact'] and c is not None and c['L'] == r['L_float'] and near(Q(ex['L']), r['L_float'])
        prow.append({'id': r['id'], 'L_float_pool': c and c['L'], 'L_exact': ex['L'], 'cluster_size': c and len(c.get('cluster_members', [])),
                     'min_wall_res_float': c and c['min_wall_residual_float'], 'min_pair_res_float': c and c['min_pair_residual_float'],
                     'consistent': ok})
        if not ok:
            out['issues'].append('pool %s inconsistent' % r['id'])
    out['final_pool_vs_exports'] = prow
    out['pool_ids'] = [(c['id'], c['L'], len(c.get('cluster_members', []))) for c in pf['candidates']]
    # lower-bound wording scan
    hits = []
    pat = re.compile(r'(lower bound|s_17\s*=|optimal|excluded|excludes|proves)', re.I)
    for f in glob.glob(str(PROD / '**' / '*.json'), recursive=True) + glob.glob(str(PROD / '*.py')):
        if Path(f).stat().st_size > 3_000_000:
            continue
        for m in pat.finditer(Path(f).read_text(encoding='utf-8', errors='replace')):
            s = Path(f).read_text(encoding='utf-8', errors='replace')
            ctx = s[max(0, m.start() - 90): m.end() + 90].replace('\n', ' ')
            hits.append({'file': str(Path(f).relative_to(PROD)).replace('\\', '/'), 'ctx': ctx})
    out['wording_hits'] = hits
    with open(HERE / 'out' / 'records_check.json', 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(out, fh, indent=1)
        fh.write('\n')
    for r in out['campaigns']:
        print(r['id'], 'miss=%s lb=%s snap=%s paths=%s disc=%s exportL=%s cons=%s stored=%s' % (
            r['missing'], r['lb_none'], r['snapshot_hash_ok'], r['candidate_paths_exist'],
            r['residuals_labelled_discovery'], r.get('export_L'), r.get('export_L_consistent_with_float'),
            r.get('stored_verifier')))
    for r in prow:
        print(r)
    print('issues:', out['issues'])
    print('wording hits:', len(hits))


if __name__ == '__main__':
    main()
