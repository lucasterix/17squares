"""Independent EXACT checker for v2 'geo' leaf certificates (lifted nogoods) of tied tbnb nodes.

Separate code path from geo_oracle*.py / n2 cegar.py: pieces are re-derived here in rational
arithmetic (own D4 code), every refutation (leaf proofs, split trees) is checked by n2's
independent exact checker check_proof.Checker (no import of cegar.py), and the coverage of all
image assignments is re-established by this file's own search.

Claim: no packing of 17 closed unit squares in [0,T]^2 has n_k distinct squares in class k (all k),
tied semantics (a square is in class k iff some D4 image of it lies in the piece P_k).
  (i)   each square of class k lies in some image g(P_k), g in D4 (identical images merged, order of
        first g in 0..7; g = r quarter turns about the centre, then diagonal reflection if g >= 4);
  (ii)  WLOG: the anchor slot (first slot of its class) has image 0; image indices are
        non-decreasing along the slots of each class;
  (iii) a nogood is a multiset of pieces (k,a) with a verified refutation of the product cell:
        distinct squares with poses in these pieces cannot be pairwise disjoint inside [0,T]^2;
  (iv)  every assignment satisfying (ii) contains some nogood (multiset inclusion over distinct slots).
Exit 0 iff everything verifies.  Usage: python check_geo2.py CERT.json [...]
"""
if not __debug__:
    raise SystemExit('Run without -O')
import sys, os, json
from fractions import Fraction as F
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'n2'))
import check_proof as cp

T = F(4675530093604551, 10 ** 15)
THI = F(20711, 50000)


class Uncovered(Exception):
    pass


def images(c):
    x0, x1, y0, y1 = (F(v) for v in c['box'])
    a, b = F(c['k0'], 6000), min(F(c['k1'], 6000), THI)
    assert 0 <= c['k0'] < c['k1'] <= 2486 and x0 <= x1 and y0 <= y1
    out = []
    for g in range(8):
        r, f = g % 4, g // 4
        pts = []
        for (x, y) in ((x0, y0), (x1, y1)):
            for _ in range(r):
                x, y = T - y, x
            if f:
                x, y = y, x
            pts.append((x, y))
        box = (min(pts[0][0], pts[1][0]), max(pts[0][0], pts[1][0]), min(pts[0][1], pts[1][1]), max(pts[0][1], pts[1][1]))
        iv = (a, b) if f == 0 else (-b, -a)
        if (box, iv) not in out:
            out.append((box, iv))
    return out


def checker():
    ck = cp.Checker.__new__(cp.Checker)
    ck.L = T; ck.CW = F(1, 10)
    ck.stats = dict(leaves=0, E=0, X=0, B=0, pruned=0, min_margin=None, pairs_regen=0)
    return ck


def verify_tree(ck, tree, cell):
    if 'leaf' in tree:
        members = [(None, cell[s][0], cell[s][1]) for s in tree['S']]
        assert len(set(tree['S'])) == len(tree['S'])
        ck.verify_proof(tree['leaf'], members)
        return 1
    s, kind, mid = tree['split']
    mid = F(mid)
    box, (a0, b0) = cell[s]
    c1 = dict(cell); c2 = dict(cell)
    if kind == 'a':
        assert a0 < mid < b0, 'angle split not interior'
        c1[s] = (box, (a0, mid)); c2[s] = (box, (mid, b0))
    elif kind == 'x':
        assert box[0] < mid < box[1]
        c1[s] = ((box[0], mid, box[2], box[3]), (a0, b0)); c2[s] = ((mid, box[1], box[2], box[3]), (a0, b0))
    elif kind == 'y':
        assert box[2] < mid < box[3]
        c1[s] = ((box[0], box[1], box[2], mid), (a0, b0)); c2[s] = ((box[0], box[1], mid, box[3]), (a0, b0))
    else:
        raise AssertionError('bad split kind')
    assert len(tree['kids']) == 2
    return verify_tree(ck, tree['kids'][0], c1) + verify_tree(ck, tree['kids'][1], c2)


def check(cert):
    classes = cert['classes']
    assert sum(c['n'] for c in classes) == 17 and all(type(c['n']) is int and c['n'] >= 1 for c in classes)
    imgs = [images(c) for c in classes]
    slots = [k for k, c in enumerate(classes) for _ in range(c['n'])]
    n = len(slots)
    ck = checker()
    ngs = []; leaves = 0
    for ng in cert['nogoods']:
        mem = [tuple(m) for m in ng['members']]
        for k, a in mem:
            assert 0 <= k < len(classes) and 0 <= a < len(imgs[k])
        cell = {q: imgs[k][a] for q, (k, a) in enumerate(mem)}
        leaves += verify_tree(ck, ng['tree'], cell)
        need = {}
        for m in mem:
            need[m] = need.get(m, 0) + 1
        ngs.append(need)
    pair = set()
    big = []
    for need in ngs:
        if sum(need.values()) == 2:
            ms = [m for m, v in need.items() for _ in range(v)]
            pair.add((ms[0], ms[1])); pair.add((ms[1], ms[0]))
        else:
            big.append(need)
    sa = cert['anchor_slot']
    assert slots.index(slots[sa]) == sa, 'anchor must be the first slot of its class'
    stats = dict(nodes=0, complete=0)
    asg = {}; counts = {}

    def contains_big(k, a):
        for need in big:
            if (k, a) in need and all(counts.get(m, 0) >= v for m, v in need.items()):
                return True
        return False

    def dfs(dom):
        stats['nodes'] += 1
        free = [s for s in range(n) if s not in asg]
        if not free:
            stats['complete'] += 1
            raise Uncovered(dict(asg))       # an assignment covered by no nogood: the certificate fails
        s = min(free, key=lambda q: (len(dom[q]), q))
        k = slots[s]
        for a in dom[s]:
            if any(slots[t] == k and ((t < s and b > a) or (t > s and b < a)) for t, b in asg.items()):
                continue
            asg[s] = a; counts[(k, a)] = counts.get((k, a), 0) + 1
            dead = (((k, a), (k, a)) in pair and counts[(k, a)] >= 2) or contains_big(k, a)
            if not dead:
                nd = {}
                for t in free:
                    if t == s:
                        continue
                    nd[t] = [b for b in dom[t] if ((k, a), (slots[t], b)) not in pair]
                    if not nd[t]:
                        dead = True; break
            if not dead:
                dfs(nd)
            counts[(k, a)] -= 1
            if not counts[(k, a)]:
                del counts[(k, a)]
            del asg[s]
    dom0 = {s: ([0] if s == sa else list(range(len(imgs[slots[s]])))) for s in range(n)}
    # pairwise conflicts between already-assigned squares are enforced by forward checking; the only
    # pairs not seen by forward checking are between a slot and itself (impossible) -> complete.
    try:
        dfs(dom0)
    except Uncovered:
        pass
    ok = stats['complete'] == 0
    return ok, dict(nogoods=len(ngs), pair_nogoods=len(pair) // 2, big_nogoods=len(big), proof_leaves=leaves,
                    farkas_leaves=ck.stats['leaves'], E=ck.stats['E'], X=ck.stats['X'], B=ck.stats['B'],
                    min_margin=float(ck.stats['min_margin']) if ck.stats['min_margin'] is not None else None,
                    dfs_nodes=stats['nodes'], uncovered=stats['complete'])


def main(paths):
    allok = True
    for p in paths:
        cert = json.load(open(p))
        try:
            ok, st = check(cert)
        except (AssertionError, cp.Fail, KeyError, IndexError, ValueError, TypeError, ZeroDivisionError) as e:
            ok, st = False, dict(error=repr(e)[:200])
        allok &= ok
        print(json.dumps(dict(cert=os.path.basename(p), status='PASS' if ok else 'FAIL', **st)), flush=True)
    return allok


if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1:]) else 1)
