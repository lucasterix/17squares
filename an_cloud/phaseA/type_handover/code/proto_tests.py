"""proto_tests.py -- prototype handover checker for the S4.2 Burns open type: builds bnb2-format nodes around Burns
(atlas level 4.677648, polished exact variants, le4 embeddings as proposals), positive tests and negative controls,
evaluates them with the PRIMARY exact checker (handover.py) and dumps every case (node, certificate, patch, scale range,
expectation) to runs/proto_cases.json for the independent replay (check_cases_arb.py).
Usage: python proto_tests.py      exit 0 iff all positives pass and all negative controls are rejected."""
import sys, os, json, time, copy
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from types_def import make_types
from handover import check_node, fmt, S_DEFAULT
from nodes import load_polished, load_embeddings, make_node, ref_angles

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
t0 = time.process_time()
TY = make_types(load_cells=False)
pol = load_polished()
embs = load_embeddings()


def apply_patch(types, patch):
    if not patch:
        return types
    types = copy.deepcopy(types)
    if patch[0] == 't1':
        _, tname, dname, t1 = patch
        types[tname]['domains'][dname]['t1'] = [tuple(F(x) if isinstance(x, str) and '/' in x or (isinstance(x, str) and x.isdigit()) else x for x in c) for c in t1]
    elif patch[0] == 'link':
        _, tname, lname, A, B, N, TT = patch
        types[tname]['links'][lname] = (A, B, [tuple(n) for n in N], [tuple(t) for t in TT])
    return types


def case_from(idx, typ, dom, rp, ra):
    rec = [r for r in embs if r['idx'] == idx][0]
    e = [e for e in rec['emb'] if e['type'] == typ][0]
    X = [tuple(F(v) for v in row) for row in pol[idx]['X']]
    L = F(pol[idx]['L'])
    roles = {int(k): v for k, v in e['roles'].items()}
    g = tuple(e['g'])
    cls = make_node(X, L, rp, ra)
    cert = dict(type=typ, domain=dom, g=list(g), labels={q: roles[q] for q in TY[typ]['squares']},
                ref=ref_angles(TY[typ], X, g, roles))
    return dict(cls=cls, cert=cert, patch=None, s_hi='1', s_lo=str(S_DEFAULT[0]))


cases = []


def add(name, case, expect):
    case = dict(case); case['name'] = name; case['expect'] = expect
    cases.append(case)


burns_idx = sorted(set(r['idx'] for r in embs if r['level'] == '4.677648' and any(e['type'] == 'BURNS11' for e in r['emb'])))
DOM = 'S4.2 Thm5.1'
for idx in burns_idx:
    add('PC1 idx%d rp=1/2000 chain-min angles' % idx, case_from(idx, 'BURNS11', DOM, F(1, 2000), F(1, 1000)), True)
i0 = burns_idx[0]
for rp, ra in ((F(1, 100), F(1, 100)), (F(1, 50), F(1, 100)), (F(1, 1000), F(3, 100))):
    add('PC2 idx%d rp=%s ra=%s' % (i0, rp, ra), case_from(i0, 'BURNS11', DOM, rp, ra), True)
add('PC3 Cor5.2 domain', case_from(i0, 'BURNS11', 'S4.2 Cor5.2', F(1, 100), F(1, 100)), True)
base = case_from(i0, 'BURNS11', DOM, F(1, 200), F(1, 1000))
add('NC1 angle box too wide (ra=0.1 deg > w/2)', case_from(i0, 'BURNS11', DOM, F(1, 1000), F(1, 10)), False)
add('NC2 position box too wide (rp=0.2)', case_from(i0, 'BURNS11', DOM, F(2, 10), F(1, 1000)), False)
c = copy.deepcopy(base); c['cert']['g'] = [0, 0, 0]
add('NC3 wrong D4 element (identity)', c, False)
c = copy.deepcopy(base); lab = c['cert']['labels']; lab[14], lab[11] = lab[11], lab[14]
add('NC4 labelling swapped (14<->11)', c, False)
c = copy.deepcopy(base); c['s_hi'] = '3/2'
add('NC5 scale range up to s=3/2 (L > T not allowed)', c, False)
c = copy.deepcopy(base); c['patch'] = ('t1', 'BURNS11', DOM, [('in', 4, '45', '50')])
add('NC6 hub domain [45,50] (Burns hub 50.37)', c, False)
c = copy.deepcopy(base); c['patch'] = ('link', 'BURNS11', 'L2', 14, 1, [(14, 1, 1)], [(14, 0), (1, 0)])
add('NC7 tampered link table (L2 candidate/transverse exchanged)', c, False)
c = copy.deepcopy(base); c['cert']['labels'][9] = c['cert']['labels'][13]
add('NC8 two labels on one n=1 class', c, False)
c = copy.deepcopy(base); i = c['cert']['labels'][16]; c['cls'][i].update(k0=6, k1=7, signs=[1] if c['cls'][i]['signs'] != [-1] else [-1])
add('NC9 frame tilt 0.115-0.134 deg > w (square 16)', c, False)
c = copy.deepcopy(base); i = c['cert']['labels'][10]; b = [F(v) for v in c['cls'][i]['box']]
c['cls'][i]['box'] = [str(b[0] + F(3, 10)), str(b[1] + F(3, 10)), str(b[2]), str(b[3])]
add('NC10 square 10 displaced by 0.3', c, False)
c = copy.deepcopy(base); c['cert']['type'] = 'POCKET8'; c['cert']['domain'] = 'h-word w=0.1 [57,80]'
c['cert']['labels'] = {q: c['cert']['labels'][q] for q in TY['POCKET8']['squares']}
c['cert']['ref'] = {q: c['cert']['ref'][q] for q in TY['POCKET8']['squares']}
add('NC11 h-word domain [57,80] (Burns hub 50.37)', c, False)
c = copy.deepcopy(base); c['cls'][c['cert']['labels'][4]]['k0'] = 0; c['cls'][c['cert']['labels'][4]]['signs'] = [1, -1]
add('NC12 hub class widened to all tilts of both signs', c, False)
# informative (not controls): variants with small L2 transverse margins at rp=1/200
for idx in (32, 43):
    if idx in burns_idx:
        add('INFO idx%d rp=1/200 (small L2 margin; expected reject)' % idx, case_from(idx, 'BURNS11', DOM, F(1, 200), F(1, 1000)), False)

results = []
for cs in cases:
    types = apply_patch(TY, cs['patch'])
    res = check_node(types, cs['cert'], cs['cls'], (F(cs['s_lo']), F(cs['s_hi'])))
    out = fmt(res); out.update(name=cs['name'], expect=cs['expect'], behaves=(res['ok'] == cs['expect']))
    results.append(out)
npos = sum(1 for r in results if r['expect']); nneg = len(results) - npos
pos_ok = sum(1 for r in results if r['expect'] and r['behaves']); neg_ok = sum(1 for r in results if not r['expect'] and r['behaves'])
cpu = time.process_time() - t0
summary = dict(n_cases=len(cases), positive='%d/%d' % (pos_ok, npos), negative='%d/%d' % (neg_ok, nneg), cpu_s=cpu)
json.dump(dict(summary=summary, results=results), open(HERE + '/runs/proto_tests.json', 'w'), indent=1, default=str)
json.dump(cases, open(HERE + '/runs/proto_cases.json', 'w'), default=str)
for r in results:
    print(('OK  ' if r['behaves'] else 'BAD ') + r['name'], r['ok'], r.get('fails'), 'cell_min=%.5f' % r['cell_min'] if 'cell_min' in r else '')
print(summary)
sys.exit(0 if (pos_ok == npos and neg_ok == nneg) else 1)
