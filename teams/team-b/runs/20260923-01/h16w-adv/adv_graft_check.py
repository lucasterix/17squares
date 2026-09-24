"""Grafted-cover check for cert_w1050 (Team B adversary h16w-adv, run 20260923-01).  Informative
supplement to adv_verify.py (which already checks every leaf of the final file from the root):
locates, in the FINAL file, the cells named by the header's 'grafted' subpaths (the 13 residual
cells of partial_w1050), re-checks every leaf below them with the adversary's own check(), and
prints each grafted cell (compare with partial_w1050.residual.log).  Imports only adv_verify.py.

usage: python teams/team-b/runs/20260923-01/h16w-adv/adv_graft_check.py teams/team-b/runs/20260923-01/h16w/cert/cert_w1050.json.gz
expected last line: ADV H16W GRAFT CHECK PASS
"""
import os
import sys
from fractions import Fraction as Fr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import adv_verify as av  # noqa: E402


def main(argv):
    d = av.load(argv[1])
    G = av.Geo(av.fr(d['w1']), av.fr(d['L']), int(d['NS']), int(d['NL']), av.fr(d['HM']), av.fr(d['H1']), int(d['NT']))
    grafts = [tuple(g['subpath'].split(',')) for g in d.get('grafted', [])]
    av.req(len(grafts) == 13, 'expected 13 grafted subpaths')
    L, HM = G.L, G.HM
    root = ((Fr(1, 2), L / 2), (Fr(1, 2), L / 2), (Fr(1, 2), L - Fr(1, 2)), (Fr(1, 2), L - Fr(1, 2)), (-HM, HM))
    codes, wits = d['codes'], d['witnesses']
    found = {g: [0, {}, None] for g in grafts}
    gset = set(grafts)
    todo = [(root, ())]
    pos = li = 0
    while todo:
        iv, path = todo.pop()
        ch = codes[pos]
        pos += 1
        # which graft (if any) contains this node
        hit = None
        for k in range(len(path), 0, -1):
            if path[:k] in gset:
                hit = path[:k]
                break
        if path in gset:
            found[path][2] = iv
        if ch == 'l':
            if hit is not None:
                av.check(G, av.Cell(*iv), wits[li])
                found[hit][0] += 1
                t = wits[li][0]
                found[hit][1][t] = found[hit][1].get(t, 0) + 1
            li += 1
        else:
            dd = 'abcde'.index(ch)
            a, b = iv[dd]
            mid = (a + b) / 2
            lo, hi = list(iv), list(iv)
            lo[dd], hi[dd] = (a, mid), (mid, b)
            todo.append((tuple(hi), path + (ch + '1',)))
            todo.append((tuple(lo), path + (ch + '0',)))
    av.req(pos == len(codes) and li == len(wits), 'trailing codes/witnesses')
    tot = 0
    for g in grafts:
        n, cnt, iv = found[g]
        av.req(iv is not None, 'graft subpath is not a node of the final tree: %s' % (g,))
        av.req(n >= 1, 'no leaves under graft')
        tot += n
        box = ' '.join('[%.6f,%.6f]' % (float(a), float(b)) for (a, b) in iv)
        print('graft depth %d: %s : %d leaves %s' % (len(g), box, n, dict(sorted(cnt.items()))))
    print('%d leaves below the 13 grafted cells re-checked exactly' % tot)
    print('ADV H16W GRAFT CHECK PASS')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
