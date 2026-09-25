"""snredock-pilot-check: OWN check of the preregistered duplicate rule on the pilot successes (non-author; stdlib).

DISCOVERY-level float comparison (the rule itself is a float tolerance rule, preregistered in prereg.json 'duplicate_rule'):
two zero-overlap states are the same packing iff, for one of the 8 symmetries of the square container, the squares can be
matched label-free one-to-one with max(|dx|, |dy|) <= 1e-3 and frame-angle distance modulo pi/2 <= 1e-3 rad.
Own implementation (not sn_classify_v1): container symmetry g = (swap, flipx, flipy); an orientation-reversing g maps a
frame angle a to -a (mod pi/2).  Also: every pair of preregistered Stage-P starts has label-wise distinct initial poses
(the duplicate_start rule, tolerance 1e-9), and P1-000 is compared with E1V itself (inputs/e1_rational_at_V.json, floats).
Writes pc_duplicates_v1.json.  Replay: python pc_duplicates_v1.py
"""
import json, math, os, sys
from fractions import Fraction as F

if not __debug__:
    raise SystemExit('never run with -O')
HERE = os.path.dirname(os.path.abspath(__file__))
SN = os.path.normpath(os.path.join(HERE, '..', 'snredock'))
H = math.pi / 2


def angmod(a):
    r = math.fmod(a, H)
    return r + H if r < 0 else r


def angdist(a, b):
    d = abs(angmod(a) - angmod(b))
    return min(d, H - d)


def image(P, L, g):
    swap, fx, fy = g
    out = []
    for x, y, t in P:
        if swap:
            x, y = y, x
        if fx:
            x = L - x
        if fy:
            y = L - y
        rev = (swap + fx + fy) % 2
        out.append((x, y, -t if rev else t))
    return out


def compare(A, LA, B, tau=1e-3):
    """Returns (verdict, g, max_pos_dev, max_ang_dev) for the first symmetry with a perfect unique matching."""
    for g in [(s, a, b) for s in (0, 1) for a in (0, 1) for b in (0, 1)]:
        Ai = image(A, LA, g)
        used, ok, mp, ma, amb = set(), True, 0.0, 0.0, False
        for (x, y, t) in Ai:
            cand = [j for j, (u, v, w) in enumerate(B) if abs(x - u) <= tau and abs(y - v) <= tau and angdist(t, w) <= tau]
            if len(cand) != 1 or cand[0] in used:
                ok = False
                amb = amb or len(cand) > 1
                break
            j = cand[0]
            used.add(j)
            mp = max(mp, abs(x - B[j][0]), abs(y - B[j][1]))
            ma = max(ma, angdist(t, B[j][2]))
        if ok:
            return 'same', g, mp, ma
        if amb:
            return 'ambiguous', g, None, None
    return 'different', None, None, None


ev = [json.loads(l) for l in open(os.path.join(SN, 'ledger', 'pilot_ledger.jsonl'), encoding='utf-8')]
ends = [e for e in ev if e['event'] == 'start_end']
out = {'tool': 'pc_duplicates_v1.py', 'label': 'float discovery-level comparison implementing the preregistered tolerance rule'}
problems = []
for stage in ('smoke', 'stageP'):
    succ = [e for e in ends if e['stage'] == stage and e['outcome'] == 'SUCCESS']
    firsts = []
    rows = []
    for e in succ:
        P = [tuple(float(v) for v in r) for r in e['best_expanded']]
        L = float(e['L'])
        mine = None
        for (fid, FP, FL) in firsts:
            v, g, mp, ma = compare(P, L, FP)
            if v in ('same', 'ambiguous'):
                mine = {'of': fid, 'verdict': v, 'g': g, 'max_pos_dev': mp, 'max_ang_dev': ma}
                break
        if mine is None:
            firsts.append((e['id'], P, L))
        theirs = e.get('duplicate_of')
        agree = (mine is None and theirs is None) or (mine is not None and theirs is not None and mine['of'] == theirs['of'] and mine['verdict'] == theirs['verdict'])
        if not agree:
            problems.append(f"{e['id']}: own duplicate verdict {mine} != ledger {theirs}")
        rows.append({'id': e['id'], 'own': mine, 'ledger': theirs, 'agree': agree})
    devs = [r['own']['max_pos_dev'] for r in rows if r['own'] and r['own']['max_pos_dev'] is not None]
    adevs = [r['own']['max_ang_dev'] for r in rows if r['own'] and r['own']['max_ang_dev'] is not None]
    out[stage] = {'n_success': len(succ), 'n_distinct_own': len(firsts), 'distinct_ids': [f[0] for f in firsts],
                  'max_pos_dev_to_first': max(devs) if devs else None, 'max_ang_dev_to_first': max(adevs) if adevs else None,
                  'all_agree': all(r['agree'] for r in rows)}

# duplicate starts (label-wise initial poses within 1e-9, angles mod pi/2)
sp = [e for e in ends if e['stage'] == 'stageP']
ini = [(e['id'], [tuple(float(v) for v in r) for r in e['initial_expanded']]) for e in sp]
mind = None
for a in range(len(ini)):
    for b in range(a + 1, len(ini)):
        d = max(max(abs(p[0] - q[0]), abs(p[1] - q[1]), angdist(p[2], q[2])) for p, q in zip(ini[a][1], ini[b][1]))
        mind = d if mind is None or d < mind else mind
out['stageP_min_labelwise_initial_distance'] = mind
if not mind > 1e-9:
    problems.append('two Stage-P starts share initial poses')

# P1-000 versus E1V itself (E1V at V; P1-000 at the search side)
e1 = json.load(open(os.path.join(SN, 'inputs', 'e1_rational_at_V.json'), encoding='utf-8'))
E = [(float(F(s['x'])), float(F(s['y'])), math.atan2(float(F(s['sin'])), float(F(s['cos'])))) for s in e1['squares']]
p0 = next(e for e in sp if e['id'] == 'P1-000')
P0 = [tuple(float(v) for v in r) for r in p0['best_expanded']]
v, g, mp, ma = compare(P0, float(p0['L']), E)
out['P1-000_vs_E1V'] = {'verdict': v, 'g': g, 'max_pos_dev': mp, 'max_ang_dev': ma}
out['problems'] = problems
out['PASS'] = not problems
with open(os.path.join(HERE, 'pc_duplicates_v1.json'), 'w', encoding='utf-8', newline='\n') as f:
    json.dump(out, f, indent=1)
    f.write('\n')
print(json.dumps(out, indent=1))
sys.exit(0 if not problems else 1)
