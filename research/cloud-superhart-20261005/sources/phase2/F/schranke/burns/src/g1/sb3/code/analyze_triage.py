"""summary of runs/triage2_<branch>.jsonl (both branches) -> runs/triage2_summary.json + printed table"""
import json, os, sys, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = {}
for br in ('f11c3r1', 'f10c4', 'f11c3r2'):
    fn = os.path.join(ROOT, 'runs', 'triage2_%s.jsonl' % br)
    if not os.path.exists(fn):
        continue
    R = [json.loads(l) for l in open(fn)]
    s = collections.OrderedDict()
    s['siblings'] = len(R)
    s['D_structural_fail'] = sum(1 for r in R if r['D'].get('reason') == 'structural')
    s['D_tsb_run'] = sum(1 for r in R if r['D'].get('reason') != 'structural')
    s['D_pass'] = sum(1 for r in R if r['D'].get('ok'))
    s['D_fail_reasons'] = dict(collections.Counter(str(r['D'].get('reason')) for r in R if not r['D'].get('ok') and r['D'].get('reason') != 'structural'))
    M = [r for r in R if 'M' in r]
    s['with_member'] = len(M)
    def b(x):
        return '<0.0025' if x < 0.0025 else '<0.005' if x < 0.005 else '<0.01' if x < 0.01 else '<0.03'
    s['member_bins'] = dict(collections.Counter(b(r['L_minus_T']) for r in M))
    s['member_in_chart'] = sum(1 for r in M if r['M'].get('in_chart'))
    s['member_in_chart_bins'] = dict(collections.Counter(b(r['L_minus_T']) for r in M if r['M'].get('in_chart')))
    s['PS_structural_fail'] = sum(1 for r in M if r.get('PS', {}).get('reason') == 'structural')
    s['PS_pass'] = sum(1 for r in M if r.get('PS', {}).get('ok'))
    lad = collections.Counter(); best = collections.Counter(); cuts = []
    for r in M:
        for l in r.get('XS', []):
            if l[3]:
                lad[(l[0], l[1])] += 1
        if r.get('XS_best'):
            best[tuple(r['XS_best'])] += 1
            cuts.append([l[2] for l in r['XS'] if l[3]][-1])
    s['XS_pass_by_window'] = {'%g/%d' % k: v for k, v in sorted(lad.items())}
    s['XS_closed_members'] = sum(best.values())
    s['XS_closed_bins'] = dict(collections.Counter(b(r['L_minus_T']) for r in M if r.get('XS_best')))
    s['XS_cuts_min_med_max'] = [min(cuts), sorted(cuts)[len(cuts) // 2], max(cuts)] if cuts else None
    s['XS_fail_reasons_first'] = dict(collections.Counter(str(r['XS'][-1][5]) for r in M if r.get('XS') and not r['XS'][-1][3] and len(r['XS']) == 1))
    un = collections.Counter(); unb = collections.Counter()
    for r in M:
        for l in r.get('UN', []):
            if l[2] and l[3]:
                un['%g/%d' % (l[0], l[1])] += 1
            if l[2] and not l[3]:
                unb['A_pass_B_fail'] += 1
    s['UN_pass_by_window'] = dict(sorted(un.items())); s['UN_A_pass_B_fail'] = unb['A_pass_B_fail']
    s['in_chart_not_closed_XS'] = [r['sib'] for r in M if r['M'].get('in_chart') and not r.get('XS_best')]
    out[br] = s
json.dump(out, open(os.path.join(ROOT, 'runs', 'triage2_summary.json'), 'w'), indent=1)
for br, s in out.items():
    print(br, json.dumps({k: v for k, v in s.items() if k != 'in_chart_not_closed_XS'}))
    print('  in chart but XS not closed:', len(s['in_chart_not_closed_XS']))
