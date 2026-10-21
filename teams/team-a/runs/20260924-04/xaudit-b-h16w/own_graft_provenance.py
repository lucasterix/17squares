"""Team A (xaudit-b-h16w): provenance check of the grafted assembly of cert_w1050 (INFORMATIONAL;
soundness rests on the root replay own_h16w_verify.py, which does not use this).

Checks, with own code: (1) the partial tree's 'f' leaves and their bisection paths; (2) each of the
13 grafted subtree files has a subpath equal to exactly one 'f' path and the same header; (3) the
final code string / witness list equal the partial ones with every 'f' replaced by its subtree
(pre-order); (4) the exact volume share of the 13 residual cells.

usage: python3 own_graft_provenance.py FINAL.json.gz PARTIAL.json.gz SUBDIR
expected last line: GRAFT PROVENANCE CONSISTENT
"""
import gzip, json, os, sys
from fractions import Fraction as Fr


def load(p):
    with gzip.open(p, 'rt', encoding='utf-8') as fh:
        return json.loads(fh.read(), parse_float=Fr)


def paths(codes):
    out, stack, pos = [], [()], 0
    while stack:
        pth = stack.pop()
        ch = codes[pos]
        pos += 1
        out.append((ch, pth))
        if ch in 'abcde':
            stack.append(pth + (ch + '1',))
            stack.append(pth + (ch + '0',))
    assert pos == len(codes)
    return out


def main(a):
    fin, par = load(a[1]), load(a[2])
    hdr = ('w1', 'L', 'NS', 'NL', 'HM', 'H1', 'NT', 'useE')
    for k in hdr:
        if fin[k] != par[k]:
            raise SystemExit('header mismatch ' + k)
    pp = paths(par['codes'])
    fpaths = [p for ch, p in pp if ch == 'f']
    print('partial: %d leaves, %d witnesses, %d f-cells' % (sum(ch == 'l' for ch, _ in pp),
                                                             len(par['witnesses']), len(fpaths)))
    share = Fr(0)
    for p in fpaths:
        share += Fr(1, 2 ** len(p))
    print('residual share of the root volume: %s = %.3e' % (share, float(share)))
    subs = {}
    for g in fin['grafted']:
        s = load(os.path.join(a[3], os.path.basename(g['file'])))
        for k in hdr:
            if s[k] != fin[k]:
                raise SystemExit('subtree header mismatch')
        sp = tuple(t.strip() for t in s['subpath'].split(',') if t.strip())
        if s.get('n_fail', 0) != 0 or s.get('timeout'):
            raise SystemExit('subtree with failures')
        subs[sp] = s
    if sorted(subs) != sorted(fpaths):
        raise SystemExit('grafted subpaths do not match the f-cells')
    codes, wits, wi = [], [], 0
    for ch, p in pp:
        if ch == 'f':
            codes.append(subs[p]['codes'])
            wits.extend(subs[p]['witnesses'])
        else:
            codes.append(ch)
            if ch == 'l':
                wits.append(par['witnesses'][wi])
                wi += 1
    ok = ''.join(codes) == fin['codes'] and wits == fin['witnesses']
    print('final = partial with the 13 f-cells replaced by their subtrees: %s' % ok)
    print('grafted leaves: %d; final leaves: %d' % (sum(len(s['witnesses']) for s in subs.values()),
                                                   len(fin['witnesses'])))
    if not ok:
        raise SystemExit('GRAFT PROVENANCE MISMATCH')
    print('GRAFT PROVENANCE CONSISTENT')


if __name__ == '__main__':
    main(sys.argv)
