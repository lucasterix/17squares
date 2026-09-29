"""Stage 1(b): topmost tbnb nodes closable by the tilt theorems MT20..MT23 / TT13, TT14.

Exact test (Fractions only, no floats):
  chain FULL = make_intervals(0, THI, 1/6000) has endpoints a_k = k/6000 (k <= 2485), last b = THI.
  A class with slice [k0,k1) covers half-angle tangents t in [k0/6000, b_{k1-1}] with
  b_{k1-1} = min(k1/6000, THI); every square of the class has tilt <= 2 atan(b_{k1-1}).
  MTx (tmax):   node closed if b_{k1-1} <= tmax for EVERY class with n > 0 (strict < is automatic
                here since tmax*6000 is not an integer; we test <= and report).
  TTx (tlo):    node closed if sum of n over classes with b_{k1-1} > tlo is <= 1.
Both need sum n_k = 17 (checked for every node).
Usage: python theorem_leaves.py DATADIR [events-file-name] > out
"""
import sys, os, json
from fractions import Fraction as F

THI = F(20711, 50000); WIDTH = F(1, 6000); NFULL = 2486
MT = {'MT20': F(176327, 10**6), 'MT21': F(9267, 50000), 'MT22': F(194381, 10**6), 'MT23': F(203453, 10**6)}
TT = {'TT13': F(7121, 62500), 'TT14': F(24557, 200000)}


def full_chain_ends():
    ends = []; a = F(0)
    while a < THI:
        b = min(a + WIDTH, THI); ends.append((a, b)); a = b
    assert len(ends) == NFULL and ends[-1][1] == THI
    for k in range(NFULL - 1):
        assert ends[k][1] == F(k + 1, 6000)
    return ends


CH = full_chain_ends()


def t_top(c):
    return CH[c['k1'] - 1][1]


def closers(classes):
    out = []
    assert sum(c['n'] for c in classes) == 17, 'count sum'
    for name, tm in MT.items():
        if all(t_top(c) <= tm for c in classes if c['n'] > 0):
            assert all(t_top(c) < tm for c in classes if c['n'] > 0)
            out.append(name)
    for name, tl in TT.items():
        if sum(c['n'] for c in classes if t_top(c) > tl) <= 1:
            out.append(name)
    return out


def load(path):
    nodes = {}; results = {}; bad = 0
    for line in open(path):
        try:
            e = json.loads(line)
        except ValueError:
            bad += 1; continue
        if e['kind'] == 'node':
            nodes[e['node']['id']] = e['node']
        else:
            results[e['res']['id']] = e['res']
    return nodes, results, bad


def analyse(path, label):
    nodes, results, bad = load(path)
    kids = {}
    for nid, nd in nodes.items():
        kids.setdefault(nd.get('parent'), []).append(nid)
    clos = {}
    for nid, nd in nodes.items():
        if nd.get('classes'):
            clos[nid] = closers(nd['classes'])
    # monotonicity check: every child of a closable node is closable by the same theorem
    viol = 0
    for nid, cl in clos.items():
        for k in kids.get(nid, []):
            if k in clos and not set(cl) <= set(clos[k]):
                viol += 1
    top = [nid for nid, cl in clos.items() if cl and not clos.get(nodes[nid].get('parent'))]

    def subtree(nid):
        st = [nid]; out = []
        while st:
            x = st.pop(); out.append(x); st.extend(kids.get(x, []))
        return out
    tot_secs = sum(r.get('secs', 0) or 0 for r in results.values())
    rows = []; allsub = set()
    for nid in sorted(top, key=lambda s: (nodes[s]['depth'], s)):
        sub = subtree(nid); allsub.update(sub)
        opn = [x for x in sub if x not in results]
        secs = sum(results[x].get('secs', 0) or 0 for x in sub if x in results)
        st = {}
        for x in sub:
            s = results[x]['status'] if x in results else 'open'
            st[s] = st.get(s, 0) + 1
        cls = nodes[nid]['classes']
        rows.append(dict(id=nid, depth=nodes[nid]['depth'], thm=clos[nid], nsub=len(sub), open=len(opn), cpu_h=secs / 3600,
                         status=st, own=(results.get(nid) or {}).get('status', 'open'),
                         k1max=max(c['k1'] for c in cls if c['n']), n_hi736=sum(c['n'] for c in cls if c['k1'] > 736),
                         nclasses=len(cls)))
    opn_all = [x for x in nodes if x not in results and nodes[x].get('classes')]
    summ = dict(label=label, file=os.path.basename(path), nodes=len(nodes), results=len(results), open=len(opn_all),
                badlines=bad, cpu_h_total=tot_secs / 3600, top=len(top),
                top_by_thm={t: sum(1 for r in rows if t in r['thm']) for t in list(MT) + list(TT)},
                top_mt23=sum(1 for r in rows if 'MT23' in r['thm']), top_tt14_only=sum(1 for r in rows if 'MT23' not in r['thm']),
                sub_nodes=len(allsub), sub_open=sum(1 for x in allsub if x not in results),
                sub_cpu_h=sum(results[x].get('secs', 0) or 0 for x in allsub if x in results) / 3600,
                monotonicity_violations=viol,
                closable_nodes_any=sum(1 for v in clos.values() if v))
    return summ, rows


if __name__ == '__main__':
    d = sys.argv[1]; fn = sys.argv[2] if len(sys.argv) > 2 else 'events.jsonl'
    summ, rows = analyse(os.path.join(d, fn), os.path.basename(d.rstrip('/')))
    print(json.dumps(summ))
    for r in rows:
        print(json.dumps(r))
