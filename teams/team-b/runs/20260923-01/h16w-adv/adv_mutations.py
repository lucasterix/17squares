"""Mutation (required-failure) controls for the adversary verifier adv_verify.py (Team B adversary
h16w-adv, run 20260923-01).  Imports only the adversary's own adv_verify.py.  Every mutation that
invalidates a witness or the header must be REJECTED (AdvError); the script raises if one is
accepted.  Informative mutations (not guaranteed to be invalid) are reported with their outcome.

usage (repository root):
  python teams/team-b/runs/20260923-01/h16w-adv/adv_mutations.py teams/team-b/runs/20260923-01/h16w/cert/cert_w1050.json.gz
expected last line: ADV H16W MUTATIONS PASS
"""
import copy
import os
import random
import sys
from fractions import Fraction as Fr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import adv_verify as av  # noqa: E402  (the adversary's own verifier)


class MutError(Exception):
    pass


def geo_of(d):
    return av.Geo(av.fr(d['w1']), av.fr(d['L']), int(d['NS']), int(d['NL']), av.fr(d['HM']),
                  av.fr(d['H1']), int(d['NT']))


def cells_for(d, wanted):
    """walk the tiling; return {leaf index: Cell} for the wanted leaf indices"""
    L, HM = av.fr(d['L']), av.fr(d['HM'])
    root = ((Fr(1, 2), L / 2), (Fr(1, 2), L / 2), (Fr(1, 2), L - Fr(1, 2)), (Fr(1, 2), L - Fr(1, 2)), (-HM, HM))
    codes = d['codes']
    out = {}
    todo = [root]
    pos = li = 0
    while todo:
        iv = todo.pop()
        ch = codes[pos]
        pos += 1
        if ch == 'l':
            if li in wanted:
                out[li] = av.Cell(*iv)
            li += 1
        else:
            dd = 'abcde'.index(ch)
            a, b = iv[dd]
            mid = (a + b) / 2
            lo, hi = list(iv), list(iv)
            lo[dd], hi[dd] = (a, mid), (mid, b)
            todo.append(tuple(hi))
            todo.append(tuple(lo))
    return out


def rejected(fn):
    try:
        fn()
    except av.AdvError as e:
        return True, str(e)
    return False, ''


def main(argv):
    path = argv[1]
    d = av.load(path)
    G = geo_of(d)
    W = d['witnesses']
    rng = random.Random(7)
    by = {}
    for i, w in enumerate(W):
        by.setdefault(w[0], []).append(i)
    wanted = set()
    for t, lst in by.items():
        wanted.update(lst[:3])
        wanted.update(rng.sample(lst, min(25, len(lst))))
    C = cells_for(d, wanted)
    res = []

    def must(name, fn):
        ok, msg = rejected(fn)
        res.append((name, ok, msg))
        if not ok:
            raise MutError('REQUIRED MUTATION ACCEPTED: ' + name)

    # sanity: unmutated witnesses pass
    for li in sorted(wanted):
        av.check(G, C[li], W[li])
    res.append(('unmutated sample of %d leaves' % len(wanted), 'pass', ''))

    # ---- header mutations
    def hdr(**kw):
        dd = dict((k, d[k]) for k in ('w1', 'L', 'NS', 'NL', 'HM', 'H1', 'NT'))
        dd.update(kw)
        return lambda: geo_of(dd)
    must('w1 := 5479/5000 (h1 unchanged)', hdr(w1=[5479, 5000]))
    must('L := V + 1/10000', hdr(L=[116891, 25000]))
    must('L := V - 1/1000 (verifier accepts only L = V)', hdr(L=[11689 * 2 - 5, 5000]))
    must('HM := 4142/10000 (< sqrt2-1)', hdr(HM=[4142, 10000]))
    must('h1 := 25000/10^6 (w(h1) < 21/20)', hdr(H1=[25000, 1000000]))
    must('h1 := 41422/10^5 (>= sqrt2-1)', hdr(H1=[41422, 100000]))
    must('NT := 3', hdr(NT=3))
    must('w1 := 1096/1000 (tight sets empty)', hdr(w1=[1096, 1000], H1=[45, 1000]))

    # ---- witness mutations on real leaves (each must be rejected)
    def wm(li, w2):
        return lambda: av.check(G, C[li], w2)
    # G: break compatibility / relabel / move a point out
    nG = 0
    for li in [x for x in by.get('G', []) if x in C][:10]:
        w = W[li]
        _, fam, k1, m1, i1, j1, o1, k2, m2, i2, j2, o2 = w
        w2 = list(w)
        w2[7], w2[8], w2[9], w2[10] = k1, m1, i1, j1          # same label as the first point
        must('G#%d same label' % li, wm(li, w2))
        if k1 != k2:
            w3 = list(w)
            # reverse the order of the tight/loose offsets in the first coordinate: incompatible
            w3[4], w3[9] = i2, i1
            if not (i1 == i2):
                must('G#%d swapped first-coordinate offsets' % li, wm(li, w3))
        w4 = list(w)
        w4[6] = 'D' if body_of(o1) == 'Z' else 'Zs'
        ok, _ = rejected(wm(li, w4))
        res.append(('G#%d first point object switched (informative)' % li, ok, ''))
        nG += 1
    # V2: make the lines incompatible, or equal labels
    for li in [x for x in by.get('V2', []) if x in C][:10]:
        w = W[li]
        _, ori, k1, i1, r1, k2, i2, r2 = w
        if i1 != i2:
            w2 = list(w)
            w2[3], w2[6] = i2, i1
            must('V2#%d swapped line offsets (incompatible)' % li, wm(li, w2))
        w3 = list(w)
        w3[5] = k1
        must('V2#%d equal tight labels' % li, wm(li, w3))
        # pt reason moved onto a loose-set endpoint
        if r1[0] == 'pt':
            w4 = copy.deepcopy(w)
            v = av.fr(r1[2])
            m = max(m for m in range(4) if G.Lo[m + 1][0] < v) if any(G.Lo[m + 1][0] < v for m in range(4)) else 0
            w4[4] = ['pt', r1[1], [G.Lo[m + 1][1].numerator, G.Lo[m + 1][1].denominator]]
            must('V2#%d pt coordinate on the closed end of A_m' % li, wm(li, w4))
    # V1: stretch a segment beyond its body
    for li in [x for x in by.get('V1', []) if x in C][:10]:
        w = copy.deepcopy(W[li])
        sg = w[4][0]
        sg[2] = float(av.fr(sg[2]) + 1)
        must('V1#%d segment end moved by +1' % li, wm(li, w))
        w = copy.deepcopy(W[li])
        w[4] = w[4][:1]
        ok, _ = rejected(wm(li, w))
        res.append(('V1#%d second segment dropped (informative)' % li, ok, ''))
    # E: target switch, wrong tilt-interval count, corner changes, F source with k = k0
    nEc = nEcrej = 0
    for li in [x for x in by.get('E', []) if x in C][:25]:
        w = copy.deepcopy(W[li])
        w[1] = 'Z' if w[1] == 'D' else 'D'
        must('E#%d target switched' % li, wm(li, w))
        w = copy.deepcopy(W[li])
        w[3] = w[3][:-1]
        must('E#%d one tilt interval dropped' % li, wm(li, w))
        for nu in range(len(W[li][3])):
            for alt in range(4):
                w = copy.deepcopy(W[li])
                if w[3][nu][1] == alt:
                    continue
                w[3][nu][1] = alt
                nEc += 1
                ok, _ = rejected(wm(li, w))
                nEcrej += ok
        for si, src in enumerate(W[li][2]):
            if src[0] == 'F':
                w = copy.deepcopy(W[li])
                w[2][si][5] = w[2][si][2]
                must('E#%d F source with k = k0' % li, wm(li, w))
                break
        for si, src in enumerate(W[li][2]):
            if src[0] == 'C':
                w = copy.deepcopy(W[li])
                w[2][si][9], w[2][si][10] = w[2][si][3], w[2][si][4]
                must('E#%d C source with mu = lambda' % li, wm(li, w))
                break
    res.append(('E corner changes (informative): %d of %d rejected' % (nEcrej, nEc), True, ''))
    # chain break: move the last rectangle to the front if it then meets nothing earlier
    nch = 0
    for li in [x for x in by.get('E', []) if x in C]:
        srcs = W[li][2]
        if len(srcs) < 2:
            continue
        w = copy.deepcopy(W[li])
        w[2] = [w[2][-1]] + w[2][:-1]
        w[3] = [[(ra + 1) % len(srcs), ca, (rb + 1) % len(srcs), cb] for (ra, ca, rb, cb) in w[3]]
        ok, msg = rejected(wm(li, w))
        if ok and 'does not meet' in msg:
            nch += 1
    res.append(('E chain reorderings rejected with "does not meet"', nch, ''))
    # wrong-cell witnesses: O / S / K / OQ placed on leaves certified by other rules
    for li in [x for x in by.get('V2', []) + by.get('E', []) if x in C][:40]:
        cell = C[li]
        m = max((a - c) ** 2 + (b - e) ** 2 for (a, b) in cell.pc for (c, e) in cell.cc)
        if m >= 1:
            must('O on leaf %d (max |p-c|^2 >= 1)' % li, wm(li, ['O']))
        if cell.px[0] <= cell.py[1]:
            must('S on leaf %d' % li, wm(li, ['S']))
        must('OQ far point on leaf %d' % li, wm(li, ['OQ', 0.0, 0.0]))
    # ---- structural mutations of the tiling
    d2 = dict(d)
    d2['codes'] = d['codes'][:-1]
    d2['witnesses'] = d['witnesses'][:-1]
    must('last leaf removed', lambda: run_struct(d2))
    d3 = dict(d)
    d3['n_fail'] = 1
    must('n_fail = 1 reported', lambda: run_struct(d3, full=False))
    # split letter changed at the root (a <-> b): check leaves of the first subtree until a failure
    d4 = dict(d)
    c0 = d['codes'][0]
    d4['codes'] = ('b' if c0 == 'a' else 'a') + d['codes'][1:]
    must('root split letter changed', lambda: run_struct(d4, full=False, check_first=4000))
    for r in res:
        print(r[0], '->', 'REJECTED' if r[1] is True else r[1], ('(%s)' % r[2][:60]) if r[2] else '')
    print('ADV H16W MUTATIONS PASS')
    return 0


def body_of(o):
    return 'D' if o == 'D' else 'Z'


def run_struct(d, full=True, check_first=0):
    """structural replay: header, tiling, counts; checks witnesses of the first check_first leaves"""
    G = geo_of(d)
    av.req(d.get('n_fail', 0) == 0 and not d.get('timeout', False), 'certificate reports failures')
    L, HM = G.L, G.HM
    root = ((Fr(1, 2), L / 2), (Fr(1, 2), L / 2), (Fr(1, 2), L - Fr(1, 2)), (Fr(1, 2), L - Fr(1, 2)), (-HM, HM))
    codes, wits = d['codes'], d['witnesses']
    todo = [root]
    pos = li = 0
    while todo:
        iv = todo.pop()
        av.req(pos < len(codes), 'codes exhausted')
        ch = codes[pos]
        pos += 1
        if ch == 'l':
            av.req(li < len(wits), 'witnesses exhausted')
            if li < check_first:
                av.check(G, av.Cell(*iv), wits[li])
            li += 1
        elif ch in 'abcde':
            dd = 'abcde'.index(ch)
            a, b = iv[dd]
            mid = (a + b) / 2
            lo, hi = list(iv), list(iv)
            lo[dd], hi[dd] = (a, mid), (mid, b)
            todo.append(tuple(hi))
            todo.append(tuple(lo))
        else:
            raise av.AdvError('bad code')
    av.req(pos == len(codes) and li == len(wits), 'trailing codes/witnesses')


if __name__ == '__main__':
    try:
        sys.exit(main(sys.argv))
    except MutError as e:
        print('ADV H16W MUTATIONS FAIL:', e)
        sys.exit(1)
