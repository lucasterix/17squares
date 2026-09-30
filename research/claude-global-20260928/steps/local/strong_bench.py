"""A/B test of split selection with lookahead ("strong branching") on one subtree, sequential, in-process.

    strong_bench.py RUNDIR HEAD --sd N [--k K] [--maxnodes M] [--tmax SEC] [--out FILE]

RUNDIR is a COPY of a family run directory (lib/rows/mincache are written).  HEAD is re-evaluated with the
current code and its subtree is searched depth-first until it is closed or the budget is used up.
--sd 0 : the production rule (every split exactly as tbnb.evaluate chooses it)                        = variant A
--sd N : at the first N levels of the subtree, up to K candidate splits (the production choice, the
         geometric split, midpoint cuts of the classes with most squares) are tried: all children of
         each candidate are evaluated, the candidate with the most closed children (then the smallest
         worst gap M - need of the others) is kept, its evaluated children are reused         = variant B
The losing candidates' child evaluations count as waste.  Only split types of tbnb (x/y/t/a/q) are
used and children always come from split_children_tied, so every tree is certifiable as usual.
Output: JSON with evaluations (incl. waste), closed leaves, splits, open nodes left, CPU/wall seconds."""
import sys, os, json, time, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tbnb

LEAF = {'excluded_lp', 'excluded_lib', 'empty', 'thm_MT23', 'thm_TT14', 'thm_FT4'}
ap = argparse.ArgumentParser()
ap.add_argument('rundir'); ap.add_argument('head')
ap.add_argument('--sd', type=int, default=0); ap.add_argument('--k', type=int, default=3)
ap.add_argument('--maxnodes', type=int, default=200); ap.add_argument('--tmax', type=float, default=4 * 3600)
ap.add_argument('--out', default=None)
a = ap.parse_args()

root = json.load(open(os.path.join(a.rundir, 'root.json')))
nodes, results = {}, {}
for line in open(os.path.join(a.rundir, 'events.jsonl')):
    e = json.loads(line)
    if e['kind'] == 'node':
        nodes[e['node']['id']] = e['node']
    elif e['kind'] == 'result':
        results[e['res']['id']] = e['res']
RP, RD = root.get('res_pos', 0.05), root.get('res_deg', 2.0)
tbnb.init_worker(a.rundir)

st = dict(evals=0, waste=0, closed=0, splits=0, reduce=0, cpu=0.0, wall=0.0, open=0, budget_hit=False,
          cand_tried=0, cand_changed=0, log=[])
T0 = time.time()


def run_eval(nid, classes, libs, warm, pM, pW, waste=False):
    task = dict(node=dict(id=nid, classes=classes), libs=list(libs), warm=warm, res_pos=RP, res_deg=RD,
                parent_M=pM, parent_width=pW)
    c0 = time.process_time(); w0 = time.time()
    r = tbnb.evaluate(task)
    st['cpu'] += time.process_time() - c0; st['wall'] += time.time() - w0
    st['evals'] += 1
    if waste:
        st['waste'] += 1
    return r


def gap(r):
    return (r['M'] - r['need']) if ('M' in r and r.get('need') is not None) else 9.0


def child_libs(r, libs):
    return ([r['lib']] if 'lib' in r else []) + [l for l in libs if l != r.get('lib')][:3]


def candidates(classes, r):
    out = [tuple(r['split'])]
    g = tbnb.geometric_split(classes, RP, RD)
    if g:
        out.append(tuple(g))
    from bnb import k_to_deg
    order = sorted(range(len(classes)), key=lambda i: -classes[i]['n'])
    for i in order[:2]:
        c = classes[i]
        if c['n'] < 1:
            continue
        for dim in ('x', 'y'):
            lo, hi = tbnb.legal_range(c, dim)
            if hi - lo > RP:
                out.append((i, dim, str(tbnb.rational_cut(c, dim, (lo + hi) / 2, 1024))))
        if k_to_deg(c['k1']) - k_to_deg(c['k0']) > RD and c['k1'] - c['k0'] >= 2:
            out.append((i, 't', (c['k0'] + c['k1']) // 2))
    seen, uniq = set(), []
    for s in out:
        key = json.dumps(list(s))
        if key not in seen:
            seen.add(key); uniq.append(s)
    return uniq[:a.k]


def budget():
    if st['evals'] >= a.maxnodes or time.time() - T0 > a.tmax:
        st['budget_hit'] = True
        return True
    return False


def expand(nid, classes, r, libs, warm, rel):
    """r is the evaluated result of node nid; returns the list of child work items (id, classes, result)"""
    if r['status'] in LEAF:
        st['closed'] += 1
        return []
    if r['status'] != 'split':
        st['log'].append(dict(id=nid, status=r['status']))
        return []
    st['splits'] += 1
    if r.get('op') == 'reduce':
        st['reduce'] += 1
    clibs = child_libs(r, libs); cwarm = r.get('rows', warm)
    pM, pW = r.get('M'), r.get('width')
    if r.get('op') == 'reduce':
        pM, pW = pre_M.get(nid, (None, None))
    if a.sd > rel and r.get('op') != 'reduce':
        cands = candidates(classes, r)
        best = None
        for ci, spl in enumerate(cands):
            kids = tbnb.split_children_tied(classes, spl)
            evs = []
            for j, ch in enumerate(kids):
                if budget():
                    break
                evs.append((ch, run_eval('%s.%d' % (nid, j), ch, clibs, cwarm, pM, pW)))
            if len(evs) < len(kids):
                break
            nclosed = sum(1 for ch, cr in evs if cr['status'] in LEAF)
            worst = max([gap(cr) for ch, cr in evs if cr['status'] not in LEAF] or [-9.0])
            score = (nclosed / len(evs), -worst)
            st['cand_tried'] += 1
            st['log'].append(dict(id=nid, cand=list(spl), kids=len(evs), closed=nclosed, worst=round(worst, 4)))
            if best is None or score > best[0]:
                if best is not None:
                    st['waste'] += len(best[2])
                best = (score, spl, evs, ci)
            else:
                st['waste'] += len(evs)
        if best is None:
            return []
        if best[3] != 0:
            st['cand_changed'] += 1
        st['log'].append(dict(id=nid, chosen=list(best[1])))
        return [('%s.%d' % (nid, j), ch, cr, clibs, cwarm) for j, (ch, cr) in enumerate(best[2])]
    out = []
    for j, ch in enumerate(tbnb.split_children_tied(classes, tuple(r['split']))):
        out.append(('%s.%d' % (nid, j), ch, None, clibs, cwarm, pM, pW))
    return out


pre_M = {}
hd = nodes[a.head]
pr = results.get(hd.get('parent')) or {}
r0 = run_eval(a.head, hd['classes'], hd.get('libs', []), hd.get('warm'), pr.get('M'), pr.get('width'))
if r0.get('op') == 'reduce':
    pre_M[a.head] = (pr.get('M'), pr.get('width'))
stack = [(item, 1) for item in expand(a.head, hd['classes'], r0, hd.get('libs', []), hd.get('warm'), 0)]
while stack:
    item, rel = stack.pop()
    nid, classes, r = item[0], item[1], item[2]
    libs, warm = item[3], item[4]
    if r is None:
        if budget():
            st['open'] += 1 + len(stack); break
        pM, pW = item[5], item[6]
        r = run_eval(nid, classes, libs, warm, pM, pW)
        if r.get('op') == 'reduce':
            pre_M[nid] = (pM, pW)
    kids = expand(nid, classes, r, libs, warm, rel)
    if st['budget_hit'] and not kids and r['status'] == 'split':
        st['open'] += 1
    stack.extend((k, rel + 1) for k in reversed(kids))
st['head'] = a.head; st['sd'] = a.sd; st['k'] = a.k; st['total_wall'] = time.time() - T0
txt = json.dumps(st)
print('STRONG_RESULT', txt, flush=True)
if a.out:
    open(a.out, 'w').write(txt)
