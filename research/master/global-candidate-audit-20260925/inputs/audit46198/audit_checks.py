#!/usr/bin/env python3
"""audit46198: exact data/interface checks for the 4.6198 candidate (RR-081).

Team A run 20260925-08, worker audit46198 (NON-AUTHOR).  Standard library only,
exact integers and Fractions only.  No producer code is imported.  Written from
scratch for this audit; it re-implements (independently) the site-expansion
convention of the scanner (scan_bounded_L.js line 16) in order to check index
preservation, but it does NOT compute any row minimum (no centre sweep).

Inputs (both pinned by sha256):
  NEW = teams/team-a/runs/20260925-08/replay46198/inputs/candidate_46198.json
        (identical bytes to git show a0672b0:research/master/global-geometry-20260925/candidate_46198.json)
  OLD = the EXT461 base certificate global-certificate.json (Kleddamag a499e2c7),
        read-only from the EXT461 acquisition scratch directory authorised in
        WORKER_RULES (run 20260924-03 amendment); pass its path as argv[1].

Replay:
  /opt/homebrew/bin/python3 teams/team-a/runs/20260925-08/audit46198/audit_checks.py \
      <scratchpad>/ext461/repo/global-certificate.json
Expected: last line 'AUDIT_CHECKS_PASS', JSON summary in audit_checks.out.json.
Never run with python -O (the checks use 'need', not assert, anyway).
"""
import hashlib
import json
import sys
from fractions import Fraction as Fr
from pathlib import Path

HERE = Path(__file__).resolve().parent
NEW = HERE.parent / 'replay46198' / 'inputs' / 'candidate_46198.json'
NEW_SHA = '55bd4599a2b343456f375b977f82bac71fa1800d5803b4139f33e7036b610056'
OLD_SHA = '0288aaac680131aa675adb63ea6a67e3d363fcca6061d4c788301da7c5d69cec'


def need(ok, msg):
    if not ok:
        raise SystemExit('FAIL: ' + msg)


def load(path, sha):
    raw = Path(path).read_bytes()
    h = hashlib.sha256(raw).hexdigest()
    need(h == sha, 'sha256 of %s is %s' % (path, h))
    return json.loads(raw)


def expand_like_scanner(c, LONG):
    """Site list in the scanner's index convention (scan_bounded_L.js l.16):
    per orbit, the set {(u,v) in {(x,y),(y,x)}} x {u, LONG-u} x {v, LONG-v},
    sorted lexicographically by (X, Y); orbits in listed order."""
    atoms, w = [], []
    for x, y, wt in c['point_orbits']:
        need(all(type(z) is int for z in (x, y, wt)), 'integer orbit data')
        imgs = set()
        for u, v in ((x, y), (y, x)):
            for X in (u, LONG - u):
                for Y in (v, LONG - v):
                    imgs.add((X, Y))
        for p in sorted(imgs):
            atoms.append(p)
            w.append(wt)
    need(len(set(atoms)) == len(atoms), 'duplicate site')
    return atoms, w


def d4maps(N):
    return [lambda x, y: (x, y), lambda x, y: (N - x, y), lambda x, y: (x, N - y),
            lambda x, y: (N - x, N - y), lambda x, y: (y, x), lambda x, y: (N - y, x),
            lambda x, y: (y, N - x), lambda x, y: (N - y, N - x)]


def main():
    need(len(sys.argv) == 2, 'usage: audit_checks.py OLD_CERT')
    new = load(NEW, NEW_SHA)
    old = load(sys.argv[1], OLD_SHA)
    out = {}

    # ---------------------------------------------------------- item 2: scaling
    A = Fr(new['A'])
    Ln, Lo = Fr(new['L']), Fr(old['L'])
    need(A == Fr(99853, 100000) == Fr(old['A']), 'A')
    need(Ln == Fr(2306504447, 500000000) == A * Fr(23099, 5000), "L' = A*23099/5000")
    need(Lo == Fr(4613, 1000) and Lo / A == Fr(461300, 99853), 'old L/A')
    need(Fr(new['bound']) == Ln / A == Fr(23099, 5000), 'bound field = L/A')
    gain = Fr(23099, 5000) - Fr(461300, 99853)
    need(gain == Fr(4447, 499265000), 'gain')
    out['item2'] = {"L'": str(Ln), 'A': str(A), "L'/A": str(Ln / A), 'gain': str(gain),
                    'gain_float_label_only': float(gain)}

    # ---------------------------------------------------- item 1: translation
    Dn, Do = new['coordinate_denominator'], old['coordinate_denominator']
    need(Dn == 10 ** 9 and Do == 10 ** 8, 'denominators')
    Nn, No = Ln * Dn, Lo * Do
    need(Nn.denominator == 1 and No.denominator == 1, 'integral sides')
    Nn, No = int(Nn), int(No)
    need(No == 461300000 and Nn == 4613008894 == 10 * No + 2 * 4447, 'N_new = 10 N_old + 8894')
    shift = Fr(4447, Dn)
    need(shift == (Ln - Lo) / 2, 'shift is half the side increase (centres coincide)')
    need(len(new['point_orbits']) == len(old['point_orbits']) == 1134, 'orbit count')
    for (xn, yn, wn), (xo, yo, wo) in zip(new['point_orbits'], old['point_orbits']):
        need(xn == 10 * xo + 4447 and yn == 10 * yo + 4447 and wn == wo, 'orbit translation')
    need(new['threshold_orbits'] == old['threshold_orbits'], 'threshold orbits identical')
    need(new['entries'] == old['entries'], 'catalogue rows identical')
    need(new['weight_denominator'] == old['weight_denominator'], 'weight denominator')
    need(new['budget_units'] == old['budget_units'] == 16998427356, 'budget field')
    an, wn_ = expand_like_scanner(new, Nn)
    ao, wo_ = expand_like_scanner(old, No)
    need(len(an) == len(ao) == 8988, 'site count 8988')
    for (Xn, Yn), (Xo, Yo) in zip(an, ao):
        need(Xn == 10 * Xo + 4447 and Yn == 10 * Yo + 4447, 'index-wise translation')
    need(wn_ == wo_, 'index-wise weights')
    # D4 invariance about the NEW centre, on indices
    idx = {p: i for i, p in enumerate(an)}
    tri, tw = [], []
    for o in new['threshold_orbits']:
        wt = o['weight']
        need(type(wt) is int and wt >= 0, 'triple weight >= 0 integer')
        for g in o['triples']:
            need(len(g) == 3 and len(set(g)) == 3 and all(type(i) is int and 0 <= i < len(an) for i in g),
                 'triple indices distinct and in range')
            tri.append(tuple(g))
            tw.append(wt)
    need(len(tri) == 2008, 'triple count 2008')
    need(all(type(x) is int and x >= 0 for x in wn_), 'site weights >= 0 integer')
    tri_ms = {}
    for g, wt in zip(tri, tw):
        k = tuple(sorted(g))
        tri_ms[k] = tri_ms.get(k, 0) + wt
    for gmap in d4maps(Nn):
        perm = [idx.get(gmap(*p)) for p in an]
        need(None not in perm, 'site set D4-invariant about new centre')
        need(all(wn_[perm[i]] == wn_[i] for i in range(len(an))), 'site weights D4-invariant')
        img = {}
        for k, wt in tri_ms.items():
            kk = tuple(sorted(perm[i] for i in k))
            img[kk] = img.get(kk, 0) + wt
        need(img == tri_ms, 'weighted triple multiset D4-invariant')
    # reflection identity in integer units
    for (x, y) in ao[:50]:
        need(Nn - (10 * x + 4447) == 10 * (No - x) + 4447, 'reflection commutes with translation')
    M = sum(wn_) + sum(tw)
    need(M == 16998427356, 'budget recomputed')
    out['item1'] = {'N_old': No, 'N_new': Nn, 'shift': str(shift), 'sites': len(an), 'triples': len(tri),
                    'distinct_triples': len(tri_ms), 'D4_invariant_new_centre': True,
                    'index_preserved': True, 'rows_identical_to_EXT461': True}

    # -------------------------------------------- items 3, 4, 5: rows exactly
    def cs(u):
        d = 1 + u * u
        return (1 - u * u) / d, 2 * u / d

    def f_t(u, t):  # TeX Lemma: cos(phi-psi)+|sin(phi-psi)|, phi=2atan u, psi=2atan t
        num = (1 - u * u) * (1 - t * t) + 4 * u * t + 2 * abs(u - t) * (1 + u * t)
        return num / ((1 + u * u) * (1 + t * t))

    root2m1_sq_test = lambda z: (z + 1) * (z + 1)   # z >= sqrt2-1 <=> (z+1)^2 >= 2 for z >= 0
    cur = Fr(0)
    min_clear = None
    min_clear_row = None
    max_halfwidth_tan = Fr(0)
    Hmin = None
    for k, row in enumerate(new['entries']):
        need(all(type(z) is str for z in row) and len(row) == 4, 'row strings')
        a, b, t, B = map(Fr, row)
        need(a == cur, 'exact chaining a_k = b_{k-1} (a_0 = 0) at row %d' % k)
        need(0 <= a < b < 1 and a <= t <= b and B > 0, 'row ranges %d' % k)
        # half-angle width: arctan b - arctan a < pi/8 <=> tan(diff) = (b-a)/(1+ab) < sqrt2-1
        tw_ = (b - a) / (1 + a * b)
        need(root2m1_sq_test(tw_) < 2, 'interval angular width < pi/4 at row %d' % k)
        if tw_ > max_halfwidth_tan:
            max_halfwidth_tan = tw_
        # strict containment (item 4): B*max(f_t(a), f_t(b)) < A
        fm = max(f_t(a, t), f_t(b, t))
        clear = (A - B * fm) / 2          # half-width slack on both parent normals
        need(clear > 0, 'strict containment row %d' % k)
        if min_clear is None or clear < min_clear:
            min_clear, min_clear_row = clear, k
        # legal-centre domain (item 5)
        ca, sa = cs(a)
        cb, sb = cs(b)
        need(ca > 0 and sa >= 0 and cb > 0 and sb > 0, 'phi in [0, pi/2)')
        r = A * min(ca + sa, cb + sb) / 2
        Hn, Ho = Ln / 2 - r, Lo / 2 - r
        need(Hn > 0 and Hn - Ho == shift, 'H_new = H_old + 4447/1e9 > 0 row %d' % k)
        if Hmin is None or Hn < Hmin:
            Hmin = Hn
        cur = b
    need(cur > 0 and root2m1_sq_test(cur) > 2, 'last b > sqrt2 - 1 (strict, irrational end)')
    need(len(new['entries']) == 7853, '7853 rows')
    out['item3'] = {'rows': len(new['entries']), 'a0': '0', 'chaining': 'exact equality a_k=b_{k-1}',
                    'last_b': str(cur), 'last_b_float_label_only': float(cur),
                    '(last_b+1)^2-2': str(root2m1_sq_test(cur) - 2),
                    'max_tan_halfwidth': str(max_halfwidth_tan)}
    out['item4'] = {'min_half_clearance_(A-B*max f)/2': str(min_clear),
                    'min_half_clearance_float_label_only': float(min_clear), 'row': min_clear_row}
    out['item5'] = {'H_new_minus_H_old_all_rows': str(shift), 'min_H_new': str(Hmin),
                    'min_H_new_float_label_only': float(Hmin)}

    # ------------------------------------------------------------- item 7
    G1, G0 = 1000020517, new['minimum_units']
    need(G0 == 999907492 and 17 * G0 - M == 8, 'certificate threshold Gamma0 = 999907492, 17*Gamma0 - M = 8')
    need(17 * G1 - M == 1921433, 'observed minimum surplus 1921433')
    need(old['minimum_units'] == G1, 'old certificate threshold equals observed new minimum')
    out['item7'] = {'M': M, 'Gamma_cert': G0, '17*Gamma_cert-M': 17 * G0 - M,
                    'Gamma_observed': G1, '17*Gamma_observed-M': 17 * G1 - M}
    (HERE / 'audit_checks.out.json').write_text(json.dumps(out, indent=1) + '\n')
    print(json.dumps(out, indent=1))
    print('AUDIT_CHECKS_PASS')


if __name__ == '__main__':
    main()
