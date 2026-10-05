"""Does a known basin configuration lie in a B&B node?  (bookkeeping for residual leaves)

A basin (17 squares (x, y, theta) at its own side L_b) is scaled to side T (centres times T/L_b)
and mapped by each of the 8 D4 elements (rotation keeps theta mod 90, reflections negate it).
It lies in a node iff the squares can be matched to the class slots (class k offers n_k slots) with
every square inside its class: centre in the box (tolerance tol) and tan(|theta|/2) in the chain
range of the class with an admissible sign (theta in (-45, 45] after reduction mod 90)."""
import json, math
from fractions import Fraction as F

T = 4675530093604551 / 10**15


def norm_angle(t):
    d = math.degrees(t) % 90.0
    if d > 45.0:
        d -= 90.0
    return math.radians(d)


def d4_images(sq, L=T):
    out = []
    for refl in (False, True):
        cur = [(L - x, y, -t) if refl else (x, y, t) for x, y, t in sq]
        for r in range(4):
            out.append([(x, y, norm_angle(t)) for x, y, t in cur])
            cur = [(L - y, x, t) for x, y, t in cur]
    return out


def in_class(c, sq, chain_ab, tol=1e-9):
    x, y, t = sq
    b = [float(F(v)) for v in c['box']]
    if not (b[0] - tol <= x <= b[1] + tol and b[2] - tol <= y <= b[3] + tol):
        return False
    s = 1 if t > 0 else (-1 if t < 0 else 0)
    if s != 0 and s not in c['signs']:
        return False
    tt = math.tan(abs(t) / 2)
    a0 = chain_ab[c['k0']][0]; b1 = chain_ab[c['k1'] - 1][1]
    return a0 - tol <= tt <= b1 + tol


def match(classes, squares, chain_ab, tol=1e-9):
    slots = []
    for ci, c in enumerate(classes):
        slots += [ci] * c['n']
    if len(slots) != len(squares):
        return None
    adj = [[j for j, ci in enumerate(slots) if in_class(classes[ci], s, chain_ab, tol)] for s in squares]
    mt = [-1] * len(slots)

    def aug(i, seen):
        for j in adj[i]:
            if j in seen:
                continue
            seen.add(j)
            if mt[j] < 0 or aug(mt[j], seen):
                mt[j] = i
                return True
        return False
    for i in range(len(squares)):
        if not aug(i, set()):
            return None
    return mt


def basins_in_node(classes, basins, chain_ab, tol=1e-9):
    """basins: list of (label, L_b, squares).  Returns labels of basins (some D4 image) in the node."""
    hits = []
    for label, Lb, sq in basins:
        s = T / Lb
        scaled = [(x * s, y * s, t) for x, y, t in sq]
        for img in d4_images(scaled):
            if match(classes, img, chain_ab, tol) is not None:
                hits.append(label)
                break
    return hits


def load_atlas(path, Lmax=4.75):
    d = json.load(open(path))
    return [('L=%.6f#%d' % (b['L'], i), b['L'], [tuple(v) for v in b['sq']]) for i, b in enumerate(d) if b['L'] <= Lmax]
