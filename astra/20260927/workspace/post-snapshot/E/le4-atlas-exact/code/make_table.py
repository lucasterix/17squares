"""Aggregate: level -> claimed theorem -> exact status (VERIFIZIERT-EXAKT / PARTIAL / FLOAT / none) with window slacks.
Inputs: data/atlas_table.json, runs/member_arb.json (primary), runs/member_iv.json (checker), runs/polish_0_235.json,
runs/scan_float.json.  Output: runs/level_table.json, runs/level_table.md."""
import json, collections, math
ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le4-atlas-exact'
tab = json.load(open(ME + '/data/atlas_table.json'))
MA = json.load(open(ME + '/runs/member_arb.json'))['records']
MI = {r['idx']: r for r in json.load(open(ME + '/runs/member_iv.json'))['records']}
PO = {r['idx']: r for r in json.load(open(ME + '/runs/polish_0_235.json'))['records']}
SF = json.load(open(ME + '/runs/scan_float.json'))['variants']
EXPAT = {'4.682461', '4.682975', '4.683014', '4.683018', '4.685293'}   # g4a attempt-3 exact-pattern word certificates


def claimed(t):
    s = t['status']
    if s.startswith('h-word (hub'):
        return 'h-word open type (g4a Cor open / region C / w=0.15)'
    if 'LOCAL-E1' in s:
        return 'E1 local theory (LOCAL-E1 r=1/100, SEMI-E1 3/100, S1.6)'
    if 'S4.2' in s:
        return 'S4.2 Burns open type (+ h-word pocket)'
    if s.startswith('h-word (hub'):
        return 'h-word open type (g4a Cor open / region C / w=0.15)'
    if 'F_L3' in s:
        return 'g4b Thm B / B-bis (L3 pocket type)'
    if s.startswith('F_C'):
        return 'g4b Thm A (arch)'
    if 'double-arch sub-word' in s:
        return 'g4b Thm A-ext (arch)'
    if 'non-parallel block' in s:
        return 'none (kinked h-word; exact-pattern bound only)' + (' + g4a exact-pattern word cert +-1 deg' if t['level'] in EXPAT else '')
    if t['level'] in EXPAT:
        return 'none (g4a exact-pattern word certificate only)'
    return 'none'


def theorem_label(tp, dom):
    if tp == 'POCKET8':
        if 'w=0.15' in dom:
            return 'h-word w=0.15 (M2 hub [39.5,80])'
        if '[57,80]' in dom:
            return 'h-word w=0.1 region C (M2 hub [10,33])'
        return 'h-word w=0.1 (M2 hub [39.5,80])'
    if tp == 'BURNS11':
        return 'S4.2 Thm 5.1 [45,58]' if 'Thm5.1' in dom else 'S4.2 Cor 5.2 [10,80]'
    if tp == 'ARCH':
        return 'g4b ' + dom.split(':')[0].replace('g4b ', '')
    if tp == 'L3P':
        return 'g4b ' + dom.split(':')[0].replace('g4b ', '')
    if tp == 'E1OPEN':
        return 'S1.6 T_E1 (w=%s)' % ('1/20' if 'w=1/20' in dom else ('1/10' if 'w=1/10' in dom else '1/50'))
    return tp


lev = collections.OrderedDict()
for r in MA:
    lev.setdefault(r['level'], []).append(r)
rows = []
for t in tab:
    L = t['level']
    vs = lev[L]
    nvar = len(vs)
    cover = collections.defaultdict(dict)    # theorem -> idx -> best record
    for r in vs:
        ci = MI[r['idx']]
        for e in r['emb']:
            if not e['ok_r0'] or not e['r_cert']:
                continue
            chk = [c for c in ci['checks'] if c['type'] == e['type'] and c['domain'] == e['domain']]
            okc_r0 = any(c['ok'] and c['radius'] == 'r0' for c in chk)
            okc_rc = any(c['ok'] and c['radius'] == 'r_cert' for c in chk)
            if not (okc_r0 and okc_rc):
                continue
            th = theorem_label(e['type'], e['domain'])
            s = e['slack_r0']
            item = dict(r_cert=e['r_cert_f'], T1=s['T1_deg'], T2=s['T2_deg'], T3=s['T3_deg'], cell=s['T4_len'], binding=s['T4_binding'],
                        g=e['g'], t1=e['t1'])
            if e['type'] == 'E1OPEN':
                s16 = [c.get('s16') for c in chk if c['radius'] == 'r_cert']
                item['s16'] = s16[0] if s16 else None
            prev = cover[th].get(r['idx'])
            if prev is None or item['r_cert'] > prev['r_cert']:
                cover[th][r['idx']] = item
        # chart distance (SEMI-E1 / LOCAL-E1): primary upper bound and checker upper bound both below the radius
        du = max(r['e1_delta_up'], ci['e1_delta_up'])
        dl = min(r['e1_delta_lo'], ci['e1_delta_lo'])
        for (nm, rad) in (('LOCAL-E1 (delta<=1/100)', 0.01), ('SEMI-E1 (delta<=3/100)', 0.03), ('SEMI-E1 ext (delta<=17/500)', 0.034)):
            if du < rad:
                cover[nm][r['idx']] = dict(r_cert=rad - du, delta_up=du, delta_lo=dl)
    idxs = [r['idx'] for r in vs]
    thm_full = {th: d for th, d in cover.items() if len(d) == nvar}
    thm_part = {th: d for th, d in cover.items() if 0 < len(d) < nvar}
    covered_idx = set(i for d in cover.values() for i in d)
    if len(covered_idx) == nvar:
        st = 'VERIFIZIERT-EXAKT'
    elif covered_idx:
        st = 'PARTIAL (%d/%d variants)' % (len(covered_idx), nvar)
    else:
        st = 'none'
    # guaranteed radius per variant: best theorem for that variant; level radius = min over variants
    best_r = {}
    for th, d in cover.items():
        for i, it in d.items():
            best_r[i] = max(best_r.get(i, 0), it['r_cert'])
    lvl_r = min(best_r.values()) if len(best_r) == nvar else None
    summ = {}
    for th, d in cover.items():
        its = list(d.values())
        summ[th] = dict(n=len(d), nvar=nvar, r_cert_min=min(x['r_cert'] for x in its))
        if 'T1' in its[0]:
            summ[th].update(T1_min=min(x['T1'] for x in its), T2_min=min(x['T2'] for x in its), T3_min=min(x['T3'] for x in its),
                            cell_min=min(x['cell'] for x in its), binding=sorted(set(x['binding'] for x in its)),
                            t1=its[0]['t1'])
        if 'delta_up' in its[0]:
            summ[th].update(delta_up_max=max(x['delta_up'] for x in its), delta_lo_min=min(x['delta_lo'] for x in its))
        if 's16' in its[0]:
            summ[th]['s16'] = [x['s16'] for x in its]
    # FLOAT near misses (best min-slack over all embeddings found) for levels without full coverage
    near = {}
    for v in SF:
        if v['level'] != L:
            continue
        for e in v['emb']:
            for d in e['domains']:
                m = min(d['T1'], d['T2'], d['T3'], d['T4'])
                k = theorem_label(e['type'], d['name'])
                near[k] = max(near.get(k, -99), m)
    pol = [PO[i] for i in idxs]
    rows.append(dict(level=L, name=t.get('name'), tier=t['tier'], nvar=nvar, claimed=claimed(t), claimed_status_g4a=t['status'],
                     status=st, theorems_all_variants=sorted(thm_full), theorems_some_variants={k: len(v) for k, v in thm_part.items()},
                     r_level=lvl_r, detail=summ, float_best_by_type=near,
                     polish=dict(converged=sum(p['converged'] for p in pol), feas_pol=sum(p['feas_pol'] for p in pol),
                                 feas_rep=sum(p['feas_rep'] for p in pol), max_res_pol=max(p['res_pol'] for p in pol),
                                 max_disp=max(p['disp'] for p in pol), L_pol=pol[0]['L_pol'])))
json.dump(rows, open(ME + '/runs/level_table.json', 'w'), indent=1)
# markdown
out = ['| level | name | tier | var | claimed (g4a/g4b) | exact status | theorems (all variants) | slack at basin: T1 hub/tilt [deg], rel/frame [deg], cell [len] | r_cert (chart, rad/len) |',
       '|---|---|---|---|---|---|---|---|---|']
for r in rows:
    th = r['theorems_all_variants'] + ['%s (%d/%d)' % (k, v, r['nvar']) for k, v in r['theorems_some_variants'].items()]
    sl = []
    for k in r['theorems_all_variants'] + list(r['theorems_some_variants']):
        d = r['detail'][k]
        if 'T1_min' in d:
            sl.append('%s: %.3f, %.3f/%.3f, %.4f' % (k.split(' (')[0][:22], d['T1_min'], d['T2_min'], d['T3_min'], d['cell_min']))
        elif 'delta_up_max' in d:
            sl.append('%s: delta<=%.2e' % (k.split(' (')[0], d['delta_up_max']))
    out.append('| %s | %s | %d | %d | %s | %s | %s | %s | %s |' % (
        r['level'], r['name'] if r['name'] != r['level'] else '', r['tier'], r['nvar'], r['claimed'], r['status'],
        '; '.join(th) if th else '-', '; '.join(sl) if sl else '-', ('%.2e' % r['r_level']) if r['r_level'] else '-'))
open(ME + '/runs/level_table.md', 'w').write('\n'.join(out) + '\n')
cnt = collections.Counter(r['status'].split(' (')[0] for r in rows)
print(cnt)
for r in rows:
    print(r['level'], r['tier'], r['nvar'], r['status'], '| claimed:', r['claimed'][:40], '| all:', r['theorems_all_variants'], '| some:', r['theorems_some_variants'],
          '| r=%s' % r['r_level'])
