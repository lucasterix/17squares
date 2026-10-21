#!/usr/bin/env python3
"""Non-author check: ZB scope (60 orthants), the 38 orthants in no single run-03 candidate cube, E1 control,
and the per-bin leaf table of ZB_DEPENDENCIES.md. Exact arithmetic (Fraction); own code.
Replay: PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 teams/team-a/runs/20260924-06/zb-consolidate-check/zbc_scope.py
(run zbc_certs.py first: it writes zbc_bins.json)
"""
import json, re, subprocess
from fractions import Fraction as F
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'; REL = '1822393e'
P = 'teams/team-a/runs/20260923-03/rd-zone-2/'; C = 'teams/team-a/runs/20260924-06/zb-consolidate/'
H = 'teams/team-a/runs/20260924-06/zb-consolidate-check/'
def blob(p, rev=REL): return subprocess.run([GIT, 'show', f'{rev}:{p}'], capture_output=True, check=True).stdout
fails = []; n = [0]
def check(c, m):
    n[0] += 1
    if not c: fails.append(m); print('FAIL', m)
# 1/64 rad in degrees is 180/(64 pi) < 180/192 < 1 (pi > 3); every generator >= 9 is therefore > 1/64 rad.
TAIL_TILTED_BOUND = F(1)
spec = json.loads(blob(P + 'r04/spec_ZB.json'))
O = spec['orthants']; check(len(O) == 60, '60 orthants')
cover = {'WA': F(22), 'WB': F(20)}
# run-03 candidate cubes, from their claim files' statements (closed thresholds as stated)
cubes = {}
for c in ['z95', 'k3', 'k4', 'k5', 'k6', 'k7', 'k8']:
    st = json.loads(blob(P + f'claim_{c}.json'))['statement']
    m = re.search(r'tilts <= ([0-9.]+) deg', st); T = F(m.group(1))
    if c == 'z95': cubes['Z95'] = (17, T)
    else:
        k = int(re.search(r'at most (\w+) tilts > 1/64', st).group(1).replace('three', '3').replace('four', '4').replace('five', '5'))
        cubes[c.upper()] = (k, T)
print('cubes', {k: (v[0], str(v[1])) for k, v in cubes.items()})
check(cubes == {'Z95': (17, F(19, 2)), 'K3': (3, F('17.46')), 'K4': (4, F(25, 2)), 'K5': (5, F('11.18')), 'K6': (6, F('10.4')), 'K7': (7, F(10)), 'K8': (8, F('9.75'))}, 'cube parameters')
new = []; inside = []
for i, o in enumerate(O):
    g = [F(x) for x in o['gen']]
    check(all(a >= b for a, b in zip(g, g[1:])), f'#{i} sorted')
    check(all(x >= 9 for x in g), f'#{i} gens >= 9 (> 1/64 rad)')
    if o['tail'] == '1/64rad': cnt, tail_max = len(g), None
    else:
        t = F(o['tail']); check(t <= g[-1] and t > TAIL_TILTED_BOUND, f'#{i} tail'); cnt, tail_max = 17, t
    y1 = g[0]
    check(y1 <= cover[o['weight']], f'#{i} y1 within certified range')
    # O is contained in cube (k,T) iff y1 <= T and the max number of tilted squares in O is <= k
    ins = [c for c, (k, T) in cubes.items() if y1 <= T and cnt <= k]
    (inside if ins else new).append((i, o['weight'], o['gen'], o['tail'], ins))
y1s = [F(o['gen'][0]) for o in O]
print('min y1', min(y1s), 'max y1', max(y1s), 'max y1 WA', max(F(o['gen'][0]) for o in O if o['weight'] == 'WA'), 'WB', max(F(o['gen'][0]) for o in O if o['weight'] == 'WB'))
check(min(y1s) == F(19, 2) and max(y1s) == 21, 'y1 range')
print('new (in no single cube):', len(new), ' inside some cube:', len(inside))
check(len(new) == 38, '38 new')
# compare with claim_zb_v2.json list (indices '#i' are 0-based there)
v2 = json.loads(open(C + 'claim_zb_v2.json').read())['scope']
lst = v2['new_relative_to_run03_cubes']['orthants']
idx = sorted(int(re.match(r'#(\d+)', s).group(1)) for s in lst)
check(idx == [x[0] for x in new], 'v2 new list == recomputed')
check(v2['new_relative_to_run03_cubes']['count'] == 38, 'v2 count 38')
iidx = sorted(int(re.match(r'#(\d+)', s).group(1)) for s in v2['inside_some_run03_cube']['orthants'])
check(iidx == [x[0] for x in inside], 'v2 inside list == recomputed')
for s in v2['inside_some_run03_cube']['orthants']:
    i = int(re.match(r'#(\d+)', s).group(1)); named = set(re.search(r' in (\S+)$', s).group(1).split('+'))
    rec = [x for x in inside if x[0] == i][0]
    check(named <= set(rec[4]), f'v2 cube attribution #{i} {named} vs {rec[4]}')
    if named != set(rec[4]): pass
    if set(rec[4]) != named: print('  note: #%d named %s, contained in %s' % (i, sorted(named), rec[4]))
# bold entries of RD_ZONE2 s.12.2: y > T*(k) per k, rows x=9, 9.5, 10 (k=3..9, any); recompute count from table text
rd = blob(P + 'RD_ZONE2.md').decode()
sec = rd[rd.index('### 12.2'):rd.index('### 12.3')]
rows = [l for l in sec.split('\n') if re.match(r'\| (\d|any) ', l)]
bold = sum(l.count('**') // 2 for l in rows)
print('bold entries in s.12.2 table:', bold, 'from', len(rows), 'rows')
check(bold == 38, 'bold == 38')
# all-k bullets are also listed in the table 'any' row; spec k-any orthants
# E1 control
e1 = json.loads(blob('teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json', '49d4f23'))
check(F(e1['L']) == F(11689, 2500), 'E1 at V')
big = 0
for q in e1['squares']:
    c, s = abs(F(q['cos'])), abs(F(q['sin'])); check(c * c + s * s == 1, 'unit rotation')
    lo, hi = min(c, s), max(c, s)
    if hi and lo / hi > F(4143, 10000): big += 1
check((1 + F(4143, 10000)) ** 2 > 2, '4143/10000 > sqrt2 - 1')
print('E1 squares with tilt > 22.5 deg:', big)
check(big >= 1, 'E1 has tilt > 22.5 > 21 >= every y1: outside all 60 orthants')
# leaf table of ZB_DEPENDENCIES.md vs recomputed (zbc_bins.json)
bins = json.load(open(H + 'zbc_bins.json'))
dep = open(C + 'ZB_DEPENDENCIES.md').read()
trs = re.findall(r'^\| \[([0-9.]+),([0-9.]+)\] \| ([0-9/]+) \| (\d+) / (\d+)', dep, re.M)
check(len(trs) == 41, '41 table rows')
wa = [b for b in bins if b[0] == 'WA']; wb = [b for b in bins if b[0] == 'WB']
for (a, b, t, lp, la), rec in zip(trs, wa + wb):
    check((F(a), F(b), F(t), int(lp), int(la)) == (F(str(rec[1])), F(str(rec[2])), F(rec[3]), rec[4], rec[5]), f'table row {a},{b}')
for w, tot in [('WA', (258769, 413869)), ('WB', (114214, 186678))]:
    s = (sum(b[4] for b in bins if b[0] == w), sum(b[5] for b in bins if b[0] == w))
    check(s == tot, f'{w} totals {s}')
json.dump([[i, w, g, t] for i, w, g, t, _ in new], open(H + 'zbc_new38.json', 'w'))
print('checks', n[0], 'fails', len(fails)); print('SCOPE: ALL PASS' if not fails else 'SCOPE: FAIL')
