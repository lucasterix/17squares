"""FLOAT near-miss analysis for the variants that are in no certified type: relaxed embedding search (block/frame
angles within 3 deg, cells with margin > -0.06, at most 200 complete embeddings per (variant, type, D4 element),
search-node cap 4000; one uncovered variant per level) and, per type, the best embedding by the smallest violation: which condition fails and by how
much (T1 domain distance in deg, T2/T3 window excess in deg, most negative cell margin in length units).
Output runs/near_miss.json.  FLOAT (diagnostic only)."""
import sys, json, math, time
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le4-atlas-exact/code')
import lib
from lib import *

T = make_types()
rows = json.load(open(ME + '/runs/level_table.json'))
MA = json.load(open(ME + '/runs/member_arb.json'))['records']
covered_idx = set()
for r in rows:
    pass
ver = set()
for r in MA:
    if any(e['ok_r0'] for e in r['emb']) or r['e1_delta_up'] < 0.034:
        ver.add(r['idx'])
atlas = load_atlas()


def search_capped(t, Pg, win, celltol, cap_res=200, cap_nodes=4000):
    sq = t['squares']; cls = t['cls']
    hubs = [q for q in sq if cls[q] in ('hub', 'hubR', 'hubL')]
    adj = {q: set() for q in sq}
    for nm, (A, B, N, TT) in t['links'].items():
        adj[A].add(B); adj[B].add(A)
    order = [hubs[0]]
    while len(order) < len(sq):
        nxt = [q for q in sq if q not in order and any(p in order for p in adj[q])] or [q for q in sq if q not in order]
        order.append(nxt[0])
    n = Pg.shape[0]
    ang = [math.degrees(Pg[i, 2]) % 90.0 for i in range(n)]
    res = []
    nodes = [0]

    def ref_of(c):
        return {'blk': [x for x in hubs if cls[x] == 'hub'], 'blkR': [13], 'blkL': [14]}[c][0]

    def ok_angle(q, i, roles):
        c = cls[q]; a = ang[i]
        if c == 'frm':
            return min(a, 90 - a) <= win
        if c in ('hub', 'hubR', 'hubL', 'own'):
            return 3.0 <= a <= 87.0
        ref = ref_of(c)
        if ref not in roles:
            return True
        return abs((a - ang[roles[ref]] + 45) % 90 - 45) <= win

    def partial_ok(roles):
        ph = {}
        for q in roles:
            c = cls[q]; th = Pg[roles[q], 2]
            if c in ('hub', 'hubR', 'hubL', 'own'):
                ph[q] = math.degrees(th) % 90.0
        for q in roles:
            c = cls[q]; th = Pg[roles[q], 2]
            if c == 'frm':
                ph[q] = rep_angle_deg(th, 0.0)
            elif c in ('blk', 'blkR', 'blkL'):
                ref = ref_of(c)
                ph[q] = rep_angle_deg(th, ph[ref]) if ref in ph else math.degrees(th) % 90.0
        Z = {q: Pg[roles[q], :2] for q in roles}
        for nm, (A, B, N, TT) in t['links'].items():
            if A in roles and B in roles and cell_margin_f(t, nm, Z, ph) <= -celltol:
                return False
        return True

    def rec(k, roles, used):
        nodes[0] += 1
        if nodes[0] > cap_nodes or len(res) >= cap_res:
            return
        if k == len(order):
            res.append(dict(roles)); return
        q = order[k]
        for i in range(n):
            if i in used or not ok_angle(q, i, roles):
                continue
            roles[q] = i
            if partial_ok(roles):
                used.add(i); rec(k + 1, roles, used); used.discard(i)
            del roles[q]
    rec(0, {}, set())
    return res, nodes[0]


t0 = time.process_time()
out = []
reps = {}
for idx, v in enumerate(atlas):
    if idx in ver:
        continue
    reps.setdefault(v['level'], []).append(idx)
first_uncov = set(ix[0] for ix in reps.values())   # one uncovered variant per level (the first stored one)
for idx, v in enumerate(atlas):
    if idx not in first_uncov:
        continue
    best = {}
    for tn, t in T.items():
        for g in D4:
            Pg = d4_float(v['P'], v['L'], g)
            embs, nn = search_capped(t, Pg, 3.0, 0.06)
            for roles in embs:
                for dom in t['domains']:
                    sl, ph = slacks_f(t, Pg, roles, dom)
                    viol = {'T1': min(0.0, sl['T1']), 'T2': min(0.0, sl['T2']), 'T3': min(0.0, sl['T3']),
                            'T4': min(0.0, sl['T4'])}
                    score = min(viol['T1'] / 5.0, viol['T2'], viol['T3'], viol['T4'] * 10)   # rough common scale
                    key = (tn, dom['name'][:40])
                    if key not in best or score > best[key]['score']:
                        best[key] = dict(score=score, T1=sl['T1'], T2=sl['T2'], T3=sl['T3'], T4=sl['T4'],
                                         bad_links={k2: round(x, 4) for k2, x in sl['T4_by_link'].items() if x <= 0},
                                         t1={k2: round(x, 3) for k2, x in t['t1'](ph).items()}, g=list(g))
    top = sorted(best.items(), key=lambda kv: -kv[1]['score'])[:4]
    rec_ = dict(idx=idx, level=v['level'], id0=v['ids'][0], best=[dict(type=k[0], domain=k[1], **d) for k, d in top])
    out.append(rec_)
    b = top[0] if top else None
    print('%3d %s %-16s %s' % (idx, v['level'], v['ids'][0][:16],
          ('%s/%s score %.3f T1 %.3f T2 %.3f T3 %.3f T4 %.4f bad %s t1 %s' % (b[0][0], b[0][1][:16], b[1]['score'], b[1]['T1'], b[1]['T2'],
           b[1]['T3'], b[1]['T4'], b[1]['bad_links'], b[1]['t1'])) if b else 'no embedding even relaxed'), flush=True)
json.dump(dict(records=out, cpu_s=time.process_time() - t0), open(ME + '/runs/near_miss.json', 'w'), indent=0)
print('cpu %.1f' % (time.process_time() - t0))
