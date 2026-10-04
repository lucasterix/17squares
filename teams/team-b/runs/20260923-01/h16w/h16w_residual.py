"""Exact residual statement for a PARTIAL H16W covering tree (Team B worker h16w, run 20260923-01).

Walks a certificate that still contains uncertified leaves ('f'), rebuilds every cell exactly
from the root (same code path as h16w_certificate.verify), checks every certified leaf witness
exactly with h16w_certificate.check_witness (explicit raises), and lists the uncertified cells
exactly with their share of the root volume.  The output is NOT a certificate of H16W; it is
the exact statement: every H16W configuration at L = V with width bound w1 has its parameter
(p, c, h), after the D4 normalisation of Theorem PR, inside one of the listed residual cells.
usage (repository root):
  python teams/team-b/runs/20260923-01/h16w/h16w_residual.py <partial.json[.gz]>
expected last line: RESIDUAL LISTING DONE (n residual cells; not a certificate)
"""
import gzip
import json
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import h16w_certificate as C


def main(path):
    if path.endswith('.gz'):
        with gzip.open(path, 'rt', encoding='utf-8') as fh:
            d = json.load(fh)
    else:
        with open(path, encoding='utf-8') as fh:
            d = json.load(fh)
    w1, L, HM = F(*d['w1']), F(*d['L']), F(*d['HM'])
    S = C.Setup(w1, L, int(d['NS']), int(d['NL']), HM)
    if 'H1' in d:
        S.set_narrow_tilts(F(*d['H1']), int(d['NT']))
    root = C.Cell((C.HALF, L / 2, C.HALF, L / 2), (C.HALF, L - C.HALF, C.HALF, L - C.HALF), (-HM, HM))
    codes, wits = d['codes'], d['witnesses']
    pos = wi = 0
    stack = [(root, F(1))]
    res = []
    nleaf = 0
    while stack:
        cell, vol = stack.pop()
        C.need(pos < len(codes), 'code string too short')
        ch = codes[pos]
        pos += 1
        if ch == 'l':
            C.need(wi < len(wits), 'too few witnesses')
            C.check_witness(S, cell, wits[wi])
            wi += 1
            nleaf += 1
        elif ch in 'abcde':
            lo, hi = C.split(cell, 'abcde'.index(ch))
            stack.append((hi, vol / 2))
            stack.append((lo, vol / 2))
        elif ch == 'f':
            res.append((cell, vol))
        else:
            raise C.CertificateError('bad code %r' % ch)
    C.need(pos == len(codes) and wi == len(wits), 'trailing codes or witnesses')
    tot = sum(v for _, v in res)
    print('  %s: w1 = %s, L = %s: %d certified leaves verified exactly; %d residual cells, total share of '
          'the root volume %s (~%.3e)' % (path, w1, L, nleaf, len(res), tot, float(tot)))
    for cell, vol in res:
        print('   residual p=[%.6f,%.6f]x[%.6f,%.6f] c=[%.6f,%.6f]x[%.6f,%.6f] h=[%.6f,%.6f] share %.3e' % (
            tuple(float(v) for v in cell.p + cell.c + cell.h) + (float(vol),)))
    print('RESIDUAL LISTING DONE (%d residual cells; not a certificate)' % len(res))


if __name__ == '__main__':
    main(sys.argv[1])
