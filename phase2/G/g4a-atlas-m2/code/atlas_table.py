"""Merge atlas_configs, atlas_words, word-tightness tests, B2 census and B4 level data into the word atlas (FLOAT).
Outputs data/atlas_table.json, data/atlas_reps.json (representative configurations), runs/atlas_table.md."""
import sys, json, math
from collections import defaultdict
import numpy as np

WS = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo'
ME = WS + '/phase2/G/g4a-atlas-m2'
U = 4.675530093604550951634
NAMES = {'4.675530': 'E1', '4.677648': 'Burns', '4.678575': 'L3', '4.678926': 'M2', '4.680125': 'Cantrell',
         '4.682461': 'X000 (B2 new level)', '4.682975': 'B012'}


def F(b):
    c, s = math.cos(b), math.sin(b)
    return (2 + 3 * c + 2 * s + 2 * c * s + s * s) / (1 + c * s)


def f(b):
    c, s = math.cos(b), math.sin(b)
    return (3 + 2 * c + 3 * s) / (c + s)


cfg = defaultdict(list)
for line in open(ME + '/data/atlas_configs.jsonl'):
    d = json.loads(line)
    cfg['%.6f' % d['L']].append(d)
words = {}
for line in open(ME + '/data/atlas_words.jsonl'):
    d = json.loads(line)
    words['%.6f' % d['L']] = d
b2 = defaultdict(list)
for r in json.load(open(ME + '/data/b2_census.json'))['records']:
    b2['%.6f' % r['L']].append(r)
b4 = defaultdict(list)
for r in json.load(open(WS + '/phase1/B/b4-forcing/runs/tb_exactdirs.json')):
    b4['%.6f' % r['L']].append(r)

hid = json.load(open(ME + '/runs/hword_ident.json'))
rows = []
reps = {}
for Lk in sorted(cfg, key=float):
    vs = cfg[Lk]
    Lmin = min(v['L'] for v in vs)
    lean = sorted(vs, key=lambda v: (v['n_stressed'], -v['count']))[0]
    srcs = sorted(set(s.split(':')[0] for v in vs for s in v['srcs']))
    count = sum(v['count'] for v in vs)
    frames = sorted(set(v['frame'] for v in vs))
    # tightness of known closed words at group angles
    tight = set()
    for v in vs:
        for g in v['groups']:
            t = abs(g[0])
            for bb in (t, 90 - t):
                if abs(F(math.radians(bb)) - v['L']) < 1e-7:
                    tight.add('h')
                if abs(f(math.radians(bb)) - v['L']) < 1e-7:
                    tight.add('f')
    w = words.get(Lk, {})
    best_single = max([s['min10'] for s in w.get('structs', [])], default=None)
    best_struct = None
    if w.get('structs'):
        best_struct = max(w['structs'], key=lambda s: s['min10'])
    b2r = b2.get(Lk, [])
    b4r = b4.get(Lk, [])
    cls = sorted(set(r['mechanism'] for r in b2r))
    chain_slack = min([r['best_chain_slack'] for r in b2r], default=None)
    straight_slack = min([r['best_straight_slack'] for r in b2r], default=None)
    alpha = max([r['alpha_best'] for r in b2r if r.get('alpha_best') is not None], default=None)
    tmin = sorted(set('%d:%s' % (m['size'], m['fam']) for r in b2r[:1] for m in r['trans_minimal']))
    k0 = min([r['k0'] for r in b4r if r.get('k0') is not None], default=None)
    k1 = min([r['k1'] for r in b4r if r.get('k1') is not None], default=None)
    name = NAMES.get(Lk, Lk)
    # theorem status
    if name == 'E1':
        status = 'LOCAL-E1 (radius 1/100, exact) + pocket theorem [B3] for E1 type in exact angle pattern, non-tight window closed by S1.5 (VERIFIZIERT-EXAKT); SEMI-E1 conditional (STRUT-4/SLIDE-4 open)'
    elif name == 'Burns':
        status = 'Burns word theorem [B3] (BEWIESEN), h>U all b (S4.1 exact); OPEN TYPE CERTIFIED by S4.2 (w=0.1 deg, I_b=[45,58] + far [10,80]); its pocket = h-word'
    elif name == 'Cantrell':
        status = 'F_C [B4 v2] (BEWIESEN, needs MAX-TILT); double arch H_C > U exact on [0,85.2 deg]^2 (g4b, VERIFIZIERT-EXAKT there; min 4.6785735); arch sub-word found here with the same min (FLOAT)'
    elif name == 'L3':
        status = 'F_L3 [B4 v2] (BEWIESEN, needs 2-angle MAX-TILT); pocket H_L3 > U exact on [0,85.2 deg]^2 (g4b; min 4.6784072 = my best single-structure min, FLOAT)'
    elif best_single is not None and abs(best_single - 4.6756568402) < 2e-7 and not (Lk in hid and hid[Lk]['covered']):
        status = 'contains an h-word with non-parallel block squares at the basin: exact-pattern bound >= min F = 4.6756568 > V (FLOAT identification); open type not covered (kink > 0.1 deg)'
    elif best_single is not None and abs(best_single - 4.6785735104) < 2e-7:
        status = 'contains the Cantrell double-arch sub-word: exact-pattern bound H_C >= 4.6785735 > U (g4b exact on [0,85.2 deg]^2; identification FLOAT)'
    elif Lk in hid and hid[Lk]['covered']:
        status = 'h-word (hub %.2f deg, cell margin %.3f): exact pattern L>=F(b)>V (Thm F, exact); open type w=0.1 deg certified via S4.2 pocket + reflection (Cor open)' % (hid[Lk]['hub_deg'], hid[Lk]['min_margin'])
    elif 'h' in tight:
        status = 'h-word tight: closed in exact-pattern form by Thm F (this work): L >= F(b) > V > U'
    else:
        status = 'none'
    full = w.get('full', {})
    row = dict(level=Lk, name=name, L=Lmin, margin=Lmin - U, tier=(1 if Lmin <= U + 0.01 else 2), variants=len(vs), raw_hits=count,
               sources=srcs, frames=frames, n_stressed=lean['n_stressed'], n_axis_stressed=lean['n_axis_stressed'],
               angle_groups=lean['groups'], tight_words=sorted(tight), b2_class=cls, b2_best_chain_slack=chain_slack,
               b2_straight_slack=straight_slack, b2_alpha=alpha, b2_trans_minimal=tmin, b4_level0_slack=k0, b4_level1_slack=k1,
               trans_structs=[(s['size'], round(s['min10'], 6)) for s in w.get('structs', [])],
               best_single_min10=best_single, best_single_struct=(best_struct['S'] if best_struct else None),
               full_min1=full.get('min1'), full_min10=full.get('min10'), status=status, rep_id=lean['ids'][0])
    rows.append(row)
    reps[Lk] = dict(name=name, L=lean['L'], P=lean['P'], src=lean['srcs'], id=lean['ids'][0],
                    note='FLOAT representative (lean stressed-graph variant); rows (x, y, angle_rad), container [0, L]^2')
json.dump(rows, open(ME + '/data/atlas_table.json', 'w'), indent=1)
json.dump(reps, open(ME + '/data/atlas_reps.json', 'w'))


def fmt(x, p=6):
    return '-' if x is None else ('%.*f' % (p, x))


lines = ['| # | level (FLOAT) | name | L-U | var | frame (D4-min) | tilted groups (deg) | B2 class / chain slack / alpha | B4 lvl0/lvl1 slack | tight words | best single-structure min (+-10 deg) | full-word min (+-1 / +-10 deg) | theorem status |',
         '|---|---|---|---|---|---|---|---|---|---|---|---|---|']
for i, r in enumerate(rows):
    g = ', '.join('%.2fx%d' % (x[0], len(x[1])) for x in r['angle_groups'])
    lines.append('| %d | %.7f | %s | %.4f | %d | %s | %s | %s / %s / %s | %s / %s | %s | %s | %s / %s | %s |' % (
        i + 1, r['L'], r['name'], r['margin'], r['variants'], ' '.join(r['frames'][:2]) + (' ..' if len(r['frames']) > 2 else ''), g,
        ','.join(r['b2_class']) or '-', ('%.1e' % r['b2_best_chain_slack']) if r['b2_best_chain_slack'] is not None else '-',
        ('%.3f' % r['b2_alpha']) if r['b2_alpha'] is not None else '-',
        ('%.1e' % r['b4_level0_slack']) if r['b4_level0_slack'] is not None else '-',
        ('%.1e' % r['b4_level1_slack']) if r['b4_level1_slack'] is not None else '-',
        ','.join(r['tight_words']) or '-', fmt(r['best_single_min10']),
        ('%+.1e' % (r['full_min1'] - r['L'])) if r['full_min1'] is not None else '-', fmt(r['full_min10']), r['status']))
open(ME + '/runs/atlas_table.md', 'w').write('\n'.join(lines) + '\n')
print('\n'.join(lines))

# compact list for RESULT.md
comp = []
for r in rows:
    comp.append('%s %.6f (+%.4f) var=%d %s; tight=%s; single-min10=%s; full-min10=%s; %s' % (
        r['name'] if not r['name'].startswith('4.') else 'L', r['L'], r['margin'], r['variants'],
        ('B2 ' + ','.join(r['b2_class'])) if r['b2_class'] else 'B2 -', ','.join(r['tight_words']) or '-',
        fmt(r['best_single_min10']), fmt(r['full_min10']), r['status'].split(';')[0][:80]))
open(ME + '/runs/atlas_compact.txt', 'w').write('\n'.join(comp) + '\n')
