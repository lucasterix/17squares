"""gap_table.py -- aggregate runs/window_gap.json per (level, type, domain) into the window-gap table
(runs/gap_table.md, runs/gap_table.json, tex/gap_rows.tex).  Levels without any certified type are taken from le4's
level table (all tier-1 levels have E1's frame pattern, runs/frame_patterns_tier1.json)."""
import json, os
from collections import defaultdict

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LE4 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le4-atlas-exact/runs/level_table.json'
U = 4.675530093604551
rows = json.load(open(HERE + '/runs/window_gap.json'))['rows']
lt = {d['level']: d for d in json.load(open(LE4))}
pat = json.load(open(HERE + '/runs/frame_patterns_tier1.json'))
patlev = defaultdict(list)
for p in pat:
    patlev[p['level']].append(p['e1pat'])
nvar_level = {lv: len(v) for lv, v in patlev.items()}

agg = defaultdict(list)
for r in rows:
    agg[(r['level'], r['type'], r['domain'])].append(r)
W = {'S4.2 Thm5.1': 0.1, 'S4.2 Cor5.2': 0.1, 'h-word w=0.15 [10,50.5]': 0.15, 'h-word w=0.1 [10,50.5]': 0.1,
     'h-word w=0.1 [57,80]': 0.1, 'g4b Thm A': 0.1, 'g4b Thm A-ext': 0.1, 'g4b Thm A-far/bis': 0.1, 'g4b Thm B': 0.1,
     'g4b Thm B-bis': 0.1, 'g4b Thm B-far/bis': 0.1, 'S1.6 W* (cells)': None}
out = []
for (lv, ty, dm), rs in sorted(agg.items()):
    ok = [r for r in rs if r['ok_at_basin']]
    if not ok:
        out.append(dict(level=lv, name=lt[lv]['name'], type=ty, domain=dm, nvar_emb=len(rs), nvar_ok=0, nvar_level=nvar_level.get(lv)))
        continue
    ra = [r['ra_max_deg'] for r in ok]
    rp0 = [r['rp_max_at_ra0'] for r in ok if r['rp_max_at_ra0']]
    rp1 = [r['rp_max_at_ra_0p01'] for r in ok if r['rp_max_at_ra_0p01']]
    cm = [r['cell_margin_basin'] for r in ok]
    acc = defaultdict(int)
    for r in ok:
        for k, v in r['residual_accept'].items():
            acc[k] += int(v)
    w = W[dm]
    rp1s = sorted(rp1) if rp1 else sorted(rp0)
    med = rp1s[len(rp1s) // 2] if rp1s else None
    # per distinct variant: best (largest) position radius over its embeddings
    best = {}
    for r in ok:
        v = r['rp_max_at_ra_0p01'] or r['rp_max_at_ra0'] or 0
        best[r['idx']] = max(best.get(r['idx'], 0), v)
    rp1s = sorted(best.values())
    med = rp1s[len(rp1s) // 2] if rp1s else None
    pos_ok = {thr: sum(1 for v in rp1s if v >= thr) for thr in (0.01, 0.02, 0.025, 0.05)}
    e = dict(rp_median=med, pos_ok_counts={str(k): v for k, v in pos_ok.items()}, level=lv, name=lt[lv]['name'], type=ty, domain=dm,
             nvar_emb=len(set(r['idx'] for r in rs)), nvar_ok=len(set(r['idx'] for r in ok)), n_emb_ok=len(ok), nvar_level=nvar_level.get(lv),
             window=w, ra_min=min(ra), ra_max=max(ra), rp0_min=min(rp0) if rp0 else None, rp0_max=max(rp0) if rp0 else None,
             rp1_min=min(rp1) if rp1 else None, cell_basin_min=min(cm), binds=sorted(set(r['cell_bind_basin'] for r in ok)),
             residual_accept=dict(acc))
    # gap factors (centred: res/2 over radius; worst case: res over radius), angle and position
    e['gap_angle'] = {'1deg centred': 0.5 / min(ra), '1deg worst': 1.0 / min(ra), '2deg centred': 1.0 / min(ra), '2deg worst': 2.0 / min(ra)}
    rpm = min(rp1) if rp1 else (min(rp0) if rp0 else None)
    if rpm:
        e['gap_pos'] = {'0.02 centred': 0.01 / rpm, '0.02 worst': 0.02 / rpm, '0.05 centred': 0.025 / rpm, '0.05 worst': 0.05 / rpm}
    out.append(e)
# levels with no certified type at all (tier 1)
covered_levels = set(e['level'] for e in out if e.get('nvar_ok'))
for lv, d in sorted(lt.items()):
    if float(lv) - U > 0.01 + 1e-9:
        continue
    if lv not in covered_levels:
        out.append(dict(level=lv, name=d['name'], type='none', domain='-', nvar_emb=0, nvar_ok=0, nvar_level=nvar_level.get(lv)))
json.dump(out, open(HERE + '/runs/gap_table.json', 'w'), indent=1)

# markdown
L = ['| level | name | type / domain | var (ok/level) | w [deg] | r_a,max [deg] | r_p,max at r_a->0 / at 0.01 deg [side T] | basin cell margin (bind) | accepts 0.02/1deg centred | angle gap (1deg c./w., 2deg c./w.) | pos gap 0.02 w., 0.05 w. |',
     '|---|---|---|---|---|---|---|---|---|---|---|']
for e in sorted(out, key=lambda e: (e['level'], e['type'], e['domain'])):
    if not e.get('nvar_ok'):
        L.append('| %s | %s | %s | 0/%s | - | - | - | - | - | no certified type | - |' % (e['level'], e['name'], e['type'] + ' ' + e['domain'], e['nvar_level']))
        continue
    ga = e['gap_angle']; gp = e.get('gap_pos', {})
    pc = e['pos_ok_counts']
    L.append('| %s | %s | %s %s | %d/%s | %s | %.4f | %.4f / %s (median %.4f; >=0.01: %d, >=0.02: %d, >=0.025: %d, >=0.05: %d) | %.4f (%s) | %d/%d | %.0fx/%.0fx, %.0fx/%.0fx | %s, %s |' % (
        e['level'], e['name'], e['type'], e['domain'], e['nvar_ok'], e['nvar_level'], e['window'] if e['window'] else 'W*',
        e['ra_min'], e['rp0_min'] or 0, ('%.4f' % e['rp1_min']) if e['rp1_min'] else '-', e['rp_median'], pc['0.01'], pc['0.02'], pc['0.025'], pc['0.05'],
        e['cell_basin_min'], ','.join(e['binds'][:2]),
        e['residual_accept'].get('1/50/1 centred', 0), e['nvar_ok'],
        ga['1deg centred'], ga['1deg worst'], ga['2deg centred'], ga['2deg worst'],
        ('%.2fx' % gp['0.02 worst']) if gp else '-', ('%.2fx' % gp['0.05 worst']) if gp else '-'))
open(HERE + '/runs/gap_table.md', 'w').write('\n'.join(L) + '\n')
print('\n'.join(L))

# tex rows (compact)
T = []
for e in sorted(out, key=lambda e: (e['level'], e['type'], e['domain'])):
    nm = (e['name'] or '').replace('_', r'\_').split(' ')[0]
    if not e.get('nvar_ok'):
        T.append(r'%s & %s & \multicolumn{8}{l}{no certified open type (%s variants)}\\' % (e['level'], nm, e['nvar_level']))
        continue
    dm = e['domain'].replace('_', r'\_')
    pc = e['pos_ok_counts']
    T.append(r'%s & %s & %s & %d/%s & %s & %.3f & %.4f & %.4f & %d/%d/%d & %.4f\\' % (
        e['level'], nm, dm, e['nvar_ok'], e['nvar_level'], ('%.2f' % e['window']) if e['window'] else r'$W^*$', e['ra_min'],
        e['rp1_min'] if e['rp1_min'] else (e['rp0_min'] or 0), e['rp_median'], pc['0.01'], pc['0.02'], pc['0.05'], e['cell_basin_min']))
open(HERE + '/tex/gap_rows.tex', 'w').write('\n'.join(T) + '\n')
