"""e3-burns-rim: INDEPENDENT exact checker (no import of nearpack / tbnb / tg10): an actual configuration of 17
unit squares at side L lies in a TIED tbnb node and is a packing.

Input configuration: side L and per square the centre (X, Y) and orientation (c, s) as exact fractions.
Checks (Fraction arithmetic, tolerance 0):
  (1) c^2 + s^2 = 1 for every square;
  (2) containment: h = (|c| + |s|)/2, h <= X <= L - h, h <= Y <= L - h;
  (3) disjoint interiors: for every pair some edge normal of either square separates (|d.n| >= 1/2 + H(delta),
      H = (|cos delta| + |sin delta|)/2, the half-width of the other square along n) -- the separating-axis test;
  (4) tied node claim: scaled centres (X, Y) * T/L; square i is admissible for class k iff some D4 image of it
      (own D4 code: r quarter turns (x, y) -> (T - y, x) about the centre, then the diagonal reflection (x, y) ->
      (y, x) if g >= 4; orientations: quarter turns keep the angle mod 90, the reflection maps (c, s) -> (s, c))
      has its centre in the closed class box and canonical tilt tan(tau/2) in [k0/6000, min(k1/6000, THI)], tau in
      [0, 45 deg] the representative of the image angle mod 90; then a perfect matching of the 17 squares to the
      class slots (class k has n_k slots) must exist (own augmenting-path matching).
Exit 0 iff all configurations pass; prints one JSON line per configuration and a summary.
Usage: e3_verify_conf.py CONF_JSONL NODES_JSON(id->classes) [--expect-fail]"""
import sys, json
from fractions import Fraction as Fr

T = Fr(4675530093604551, 10 ** 15); THI = Fr(20711, 50000); HALF = Fr(1, 2)


def canon_tilt(c, s):
    """representative (c', s') of the orientation mod 90 deg with c' > 0, s' >= 0 (tau in [0, 90)); returns tan(tau/2)"""
    for _ in range(4):
        if c > 0 and s >= 0:
            break
        c, s = -s, c
    return s / (1 + c)             # tan(tau/2), tau in [0, 90); the chain test a <= t <= b <= THI does the rest


def images(x, y, c, s):
    out = []
    for g in range(8):
        X, Y = x, y
        for _ in range(g % 4):
            X, Y = T - Y, X
        cc, ss = c, s
        if g >= 4:
            X, Y = Y, X; cc, ss = s, c
        out.append((X, Y, canon_tilt(cc, ss)))
    return out


def admissible(sq, cls, L):
    X, Y, c, s = sq
    x, y = X * T / L, Y * T / L
    ims = images(x, y, c, s)
    out = []
    for k, cl in enumerate(cls):
        if int(cl['n']) < 1:
            continue
        x0, x1, y0, y1 = (Fr(str(v)) for v in cl['box'])
        a = Fr(int(cl['k0']), 6000); b = min(Fr(int(cl['k1']), 6000), THI)
        for (u, v, t) in ims:
            if t is not None and x0 <= u <= x1 and y0 <= v <= y1 and a <= t <= b:
                out.append(k); break
    return out


def matching(adm, cls):
    slots = [k for k, cl in enumerate(cls) for _ in range(int(cl['n']))]
    if len(slots) != len(adm):
        return False
    owner = [-1] * len(slots)

    def aug(i, seen):
        for j, k in enumerate(slots):
            if k in adm[i] and j not in seen:
                seen.add(j)
                if owner[j] < 0 or aug(owner[j], seen):
                    owner[j] = i; return True
        return False
    return all(aug(i, set()) for i in range(len(adm)))


def check(conf, cls):
    L = Fr(conf['L'])
    sq = [tuple(Fr(v) for v in q) for q in conf['squares']]
    if len(sq) != 17:
        return False, 'n != 17'
    for i, (X, Y, c, s) in enumerate(sq):
        if c * c + s * s != 1:
            return False, 'orientation not unit (square %d)' % i
        h = (abs(c) + abs(s)) / 2
        if not (h <= X <= L - h and h <= Y <= L - h):
            return False, 'containment fails (square %d)' % i
    minq = None
    for i in range(17):
        Xi, Yi, ci, si = sq[i]
        for j in range(i + 1, 17):
            Xj, Yj, cj, sj = sq[j]
            dx, dy = Xj - Xi, Yj - Yi
            cd = ci * cj + si * sj; sd = ci * sj - si * cj
            H = (abs(cd) + abs(sd)) / 2
            P = max(abs(dx * ci + dy * si), abs(-dx * si + dy * ci), abs(dx * cj + dy * sj), abs(-dx * sj + dy * cj))
            q = P - HALF - H
            if q < 0:
                return False, 'overlap %d %d' % (i, j)
            minq = q if minq is None else min(minq, q)
    adm = [admissible(q, cls, L) for q in sq]
    if any(not a for a in adm):
        return False, 'square %d in no class' % [i for i, a in enumerate(adm) if not a][0]
    if not matching(adm, cls):
        return False, 'no perfect matching to the class slots'
    return True, 'ok minsep %.3g' % float(minq)


if __name__ == '__main__':
    cf, nf = sys.argv[1], sys.argv[2]
    expect_fail = '--expect-fail' in sys.argv
    nodes = json.load(open(nf))
    npass = nfail = 0
    for line in open(cf):
        conf = json.loads(line)
        cls = nodes[conf['id']]
        cls = cls['classes'] if isinstance(cls, dict) else cls
        ok, why = check(conf, cls)
        npass += ok; nfail += (not ok)
        print(json.dumps(dict(id=conf['id'][-40:], L_minus_T=float(Fr(conf['L']) - T), ok=ok, why=why)))
    print(json.dumps(dict(summary=True, passed=npass, failed=nfail)))
    good = (nfail == 0 and npass > 0) if not expect_fail else (npass == 0 and nfail > 0)
    sys.exit(0 if good else 1)
