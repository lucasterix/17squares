"""Exact decision for the states RETAINED by a v2 batch (retain_v2.js), written to SEPARATE files.
python retain_exact_batch_v2.py RETAIN_ROOT CAMPAIGN_ID CONFIG.json
Reads RETAIN_ROOT/FROZEN/<id>.apparent.jsonl and RETAIN_ROOT/NEAR_U/<id>.near.jsonl (never modified).
The exact LP re-solve depends only on (exact angles, branch vector beta, starting basis), so retained lines
are grouped by (point, where, beta, basis[, SLP angles]) and each group is re-solved once:
  solveBeta states (exact grid angles): exact_lpx exact_step on the recorded basis;
  slpRefine states (float angles): angles rationalised (max_den 1e6 and 1e9), float LP basis at the rational
  angles, exact_step.
Then own exact check, Sturm comparison with the algebraic U, master verifier, --require-improvement.
Output: RETAIN_ROOT/{FROZEN,NEAR_U}/exact_<id>/ and RETAIN_ROOT/FROZEN/<id>.exact_index.json.
Python stdlib; never python -O."""
import json, sys, os, hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import exact_lpx as E
import export_exact as XE


def main():
    root, cid, cfgp = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
    cfg = json.load(open(cfgp, encoding='utf-8'))
    strata = {p['id']: p['stratum'] for p in cfg['points']}
    out_idx = root / 'FROZEN' / ('%s.exact_index.json' % cid)
    if out_idx.exists():
        raise SystemExit('refusing to overwrite %s' % out_idx)
    groups = {}
    for sub, cls in (('FROZEN', 'apparent'), ('NEAR_U', 'near')):
        p = root / sub / ('%s.%s.jsonl' % (cid, cls))
        if not p.exists():
            continue
        for ln, line in enumerate(open(p, encoding='utf-8'), 1):
            r = json.loads(line)
            m = r['meta']
            st = r['state']
            angs = m.get('angs_deg')
            k = hashlib.sha256(json.dumps([m.get('point'), m.get('where'), st['beta'], st['basis'], angs]).encode()).hexdigest()[:16]
            g = groups.setdefault(k, {'key': k, 'class': cls, 'sub': sub, 'lines': [], 'rec': r, 'min_L': r['L']})
            g['lines'].append([p.relative_to(root).as_posix(), ln, r['L_p17']])
            if r['L'] < g['min_L']:
                g['min_L'], g['rec'] = r['L'], r
            if cls == 'apparent':
                g['class'], g['sub'] = 'apparent', 'FROZEN'
    idx = []
    for k, g in sorted(groups.items(), key=lambda kv: kv[1]['min_L']):
        r = g['rec']
        m = r['meta']
        stt = strata[m['point']]
        XE.EXD = str(root / g['sub'] / ('exact_%s' % cid))
        os.makedirs(XE.EXD, exist_ok=True)
        state = dict(r['state'], cls=stt['cls'])
        jobs = []
        if m.get('where') == 'slpRefine':
            for md in (10 ** 6, 10 ** 9):
                jobs.append(('refined', md))
        else:
            jobs.append(('record', None))
        for mode, md in jobs:
            name = '%s_%s%s' % (k, mode, '' if md is None else '_d%d' % len(str(md)))
            if mode == 'record':
                ex = XE.export_record({'state': state, 'L': r['L']}, stt, name, meta={'group': k})
            else:
                ex = XE.export_refined({'state': state, 'angs_deg': m['angs_deg'], 'L_refined': r['L']}, stt, name, max_den=md, meta={'group': k})
            ent = {'group': k, 'class': g['class'], 'n_lines': len(g['lines']), 'lines': g['lines'][:50], 'min_L_float': g['min_L'],
                   'min_L_p17': repr(g['min_L']), 'mode': mode, 'max_den': md, 'point': m['point'],
                   **{kk: ex.get(kk) for kk in ('status', 'candidate_path', 'candidate_sha256', 'L', 'L_float', 'compare_U', 'own_check',
                                                'master_verifier', 'fallback', 'L_float_at_rational_angles', 'cell_optimal_exact')}}
            if ex.get('candidate_path'):
                cp = str(HERE / ex['candidate_path'])
                code, res = E.run_master(cp, require_improvement=True)
                ent['require_improvement'] = {'exit': code, 'strict_improvement': res.get('strict_improvement_over_reference')}
            idx.append(ent)
            print(k, mode, md, ent['n_lines'], repr(g['min_L']), ent.get('L_float'), ent.get('compare_U'),
                  (ent.get('master_verifier') or {}).get('geometry'), (ent.get('require_improvement') or {}).get('exit'), flush=True)
    s = {'campaign_id': cid, 'retain_root': root.as_posix(), 'n_groups': len(groups), 'n_reconstructions': sum(1 for e in idx if e.get('candidate_path')),
         'compare_U_counts': {c: sum(1 for e in idx if e.get('compare_U') == c) for c in ('less', 'equal', 'greater')},
         'all_geometry_pass': all((e.get('master_verifier') or {}).get('geometry') == 'PASS' for e in idx if e.get('candidate_path')),
         'require_improvement_exits': sorted(set((e.get('require_improvement') or {}).get('exit') for e in idx if e.get('candidate_path'))),
         'entries': idx}
    os.makedirs(out_idx.parent, exist_ok=True)
    json.dump(s, open(out_idx, 'w', encoding='utf-8', newline='\n'), indent=1)
    print(json.dumps({kk: v for kk, v in s.items() if kk != 'entries'}))


if __name__ == '__main__':
    main()
