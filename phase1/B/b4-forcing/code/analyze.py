"""Aggregate the b4 search runs (FLOAT). Writes runs/summary.json and prints a report.
- push/wide: endpoint levels (polished), how many reach E1 / Burns.
- local census (nonchain seeds) and chain-breaking census (chain seeds): distinct KKT levels below 4.70, new levels
  (distance > 1e-6 to every catalogued level of basins_all + X000), classification counts by level-k tightness,
  abort check: endpoints with L < U + 0.005 whose level-0 slack > 0.01 and level-1 slack > 1e-6."""
import json, os, glob, collections
HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, '..', 'runs')
B2 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b2-chain-census'
U = 4.675530093604550951634
cat = sorted(r['L'] for r in json.load(open(os.path.join(B2, 'data', 'basins_all_copy.json'))))
cat.append(4.682461120)


def load(pat):
    out = []
    for f in sorted(glob.glob(os.path.join(R, pat))):
        for l in open(f):
            try:
                out.append(json.loads(l))
            except Exception:
                pass
    return out


def dist_cat(L):
    return min(abs(L - c) for c in cat)


rep = {}
for tag, pat in (('push', 'push_w*.jsonl'), ('wide', 'wide_w*.jsonl')):
    rows = [r for r in load(pat) if 'L' in r]
    ok = [r for r in rows if r['maxover'] < 1e-11]
    c = collections.Counter(round(r['L'], 6) for r in ok)
    rep[tag] = dict(n=len(rows), feasible=len(ok), levels=sorted(c.items()), minL=min((r['L'] for r in ok), default=None),
                    n_seeds=len(set(r['seed'] for r in rows)))
for tag, pat in (('local', 'local_w*.jsonl'), ('chainbreak', 'chainbreak_w*.jsonl')):
    rows = [r for r in load(pat) if 'L' in r]
    ok = [r for r in rows if r['maxover'] < 1e-11]
    low = [r for r in ok if r['L'] < 4.70 and 'c3' in r]
    lv = collections.defaultdict(list)
    for r in low:
        lv[round(r['L'], 6)].append(r)
    levels = []
    for L in sorted(lv):
        rs = lv[L]
        r = min(rs, key=lambda x: x.get('c3p1', 9))
        levels.append(dict(L=L, n=len(rs), new=dist_cat(L) > 1e-6, dcat=dist_cat(L), straight=r.get('straight'), c3=r.get('c3'),
                           c3p1=r.get('c3p1'), c3p2=r.get('c3p2'), c4=r.get('c4'), nsq1=r.get('c3p1_nsq'),
                           seeds=sorted(set(x['seed'] for x in rs))))
    tight = lambda x, k: x.get(k) is not None and x[k] <= 1e-6
    abort = [r for r in low if r['L'] < U + 0.005 and r.get('c3', 0) > 0.01 and not tight(r, 'c3p1')]
    rep[tag] = dict(n=len(rows), feasible=len(ok), below470=len(low), n_levels=len(levels),
                    new_levels=[x for x in levels if x['new']], minL=min((r['L'] for r in ok), default=None),
                    level0_tight=sum(1 for r in low if tight(r, 'c3')), level1_tight=sum(1 for r in low if tight(r, 'c3p1')),
                    level2_tight=sum(1 for r in low if tight(r, 'c3p2')), c4_tight=sum(1 for r in low if tight(r, 'c4')),
                    below_U005=sorted(set(round(r['L'], 6) for r in low if r['L'] < U + 0.005)),
                    abort_candidates=[dict(L=r['L'], seed=r['seed'], c3=r['c3'], c3p1=r.get('c3p1')) for r in abort],
                    not_level2=[dict(L=x['L'], c3p2=x['c3p2'], c4=x['c4'], seeds=x['seeds']) for x in levels if not tight(x, 'c3p2')],
                    levels=levels)
json.dump(rep, open(os.path.join(R, 'summary.json'), 'w'), indent=1)
for tag in rep:
    r = dict(rep[tag]); r.pop('levels', None)
    print(tag, json.dumps(r, indent=0)[:3000])
