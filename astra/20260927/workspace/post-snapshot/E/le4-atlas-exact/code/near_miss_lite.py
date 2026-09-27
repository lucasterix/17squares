"""search_capped extracted from near_miss.py (FLOAT)."""
import sys, math
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le4-atlas-exact/code')
from lib import *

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


