"""proto_tests_all.py -- the bnb2-format handover test on chain-aligned nodes for ALL five types (one representative
basin variant each; le4 embeddings as proposals): positives and negative controls; primary verdicts; cases dumped
to runs/proto_cases_all.json for the independent arb replay (check_cases_arb.py ... cells).  Exit 0 iff all behave."""
import sys, os, json, time, copy
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from types_def import make_types
from handover import check_node, fmt
from nodes import load_polished, load_embeddings, make_node, ref_angles

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
t0 = time.process_time()
TY = make_types(load_cells=True)
pol = load_polished(); embs = load_embeddings()
REPS = [(0, 'E1OPEN', 'S1.6 W* (cells)', 'E1'), (89, 'E1OPEN', 'S1.6 W* (cells)', 'X000/C425'), (6, 'BURNS11', 'S4.2 Thm5.1', 'Burns'),
        (66, 'POCKET8', 'h-word w=0.15 [10,50.5]', 'M2'), (63, 'L3P', 'g4b Thm B', 'L3'), (76, 'ARCH', 'g4b Thm A', 'Cantrell'),
        (84, 'ARCH', 'g4b Thm A-ext', '4.681980'), (87, 'ARCH', 'g4b Thm A-far/bis', '4.681990')]
cases = []


def base(idx, typ, dom, rp, ra):
    rec = [r for r in embs if r['idx'] == idx][0]
    e = [e for e in rec['emb'] if e['type'] == typ][0]
    X = [tuple(F(v) for v in row) for row in pol[idx]['X']]; L = F(pol[idx]['L'])
    roles = {int(k): v for k, v in e['roles'].items()}; g = tuple(e['g'])
    return dict(cls=make_node(X, L, rp, ra), cert=dict(type=typ, domain=dom, g=list(g), labels={q: roles[q] for q in TY[typ]['squares']},
                ref=ref_angles(TY[typ], X, g, roles)), patch=None, s_hi='1', s_lo='1')


for idx, typ, dom, nm in REPS:
    for rp, ra in ((F(1, 100), F(1, 1000)), (F(1, 100), F(1, 50))):
        c = base(idx, typ, dom, rp, ra)
        exp = not (nm == 'E1' and ra == F(1, 50))          # E1: W* = 1/50 admits only single chain intervals
        c.update(name='%s %s rp=%s ra=%s' % (nm, dom, rp, ra), expect=exp); cases.append(c)
    c = base(idx, typ, dom, F(1, 100), F(1, 5)); c.update(name='NC %s angle ra=0.2 deg' % nm, expect=False); cases.append(c)
    c = base(idx, typ, dom, F(3, 10), F(1, 1000)); c.update(name='NC %s position rp=0.3' % nm, expect=False); cases.append(c)
    c = base(idx, typ, dom, F(1, 100), F(1, 1000)); g = c['cert']['g']; c['cert']['g'] = [1 - g[0], g[1], g[2]]
    c.update(name='NC %s wrong D4 element' % nm, expect=False); cases.append(c)
    c = base(idx, typ, dom, F(1, 100), F(1, 1000)); lab = c['cert']['labels']; sq = TY[typ]['squares']
    fr = [q for q in sq if TY[typ]['role'][q] == 'frm']
    lab[fr[0]], lab[fr[1]] = lab[fr[1]], lab[fr[0]]
    c.update(name='NC %s two frame labels swapped (%d,%d)' % (nm, fr[0], fr[1]), expect=False); cases.append(c)

rows = []
for cs in cases:
    res = check_node(TY, cs['cert'], cs['cls'], (F(cs['s_lo']), F(cs['s_hi'])))
    beh = res['ok'] == cs['expect']
    rows.append(dict(name=cs['name'], expect=cs['expect'], ok=res['ok'], behaves=beh, fails=[list(map(str, f)) for f in res['fails']][:3]))
    print(('OK  ' if beh else 'BAD ') + cs['name'], res['ok'], rows[-1]['fails'][:2])
n = len(rows); nb = sum(r['behaves'] for r in rows)
summ = dict(cases=n, behave=nb, positives=sum(1 for r in rows if r['expect']), negatives=sum(1 for r in rows if not r['expect']),
            cpu_s=time.process_time() - t0)
json.dump(dict(summary=summ, rows=rows), open(HERE + '/runs/proto_tests_all.json', 'w'), indent=1)
json.dump(cases, open(HERE + '/runs/proto_cases_all.json', 'w'), default=str)
print(summ)
sys.exit(0 if nb == n else 1)
