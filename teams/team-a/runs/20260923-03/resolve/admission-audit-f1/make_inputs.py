"""Deterministic inputs for the A8 resolution, with exact (Fraction) feasibility proofs.

All packings here are axis-aligned (cos=1, sin=0). For such unit squares the interior is
(x-1/2, x+1/2) x (y-1/2, y+1/2); two interiors are disjoint iff |dx| >= 1 or |dy| >= 1
(open intervals of length 1 are disjoint iff their centres are at distance >= 1), and
containment in [0,L]^2 holds iff 1/2 <= x, y <= L-1/2. check_axis() decides both exactly.

Files written to inputs/:
  D1_balanced_200000.json  '['*200000 + ']'*200000: grammatical JSON (RFC 8259), not an object.
  D2_grid_deep_note.json   feasible 17-square grid at L=5 plus a top-level "note" nested 200000 deep.
  D3_grid_note_1000.json   the same packing with the note nested 1000 deep (parses normally).
  D4_grid.json             the same packing, no note.
  S2_bigden_L6.json        feasible 17 squares at L=6, pitch 6/5; squares 0,1 shifted by 1/3^4600 and
                           1/7^2600, so the pair-(0,1) gap has a denominator of about 4394 digits.
  refdeep/reference_U.json '['*200000 (a corrupted reference; used with a program copy in refdeep/).
Exit 0 iff every packing that is claimed feasible is exactly feasible.
"""
import json
import sys
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / 'inputs'
DEPTH = 200000


def s(q):
    q = F(q)
    return str(q.numerator) if q.denominator == 1 else '%d/%d' % (q.numerator, q.denominator)


def check_axis(L, centres):
    """Exact feasibility for axis-aligned unit squares; returns (ok, reason)."""
    half = F(1, 2)
    if len(centres) != 17:
        return False, 'count'
    for i, (x, y) in enumerate(centres):
        if not (half <= x <= L - half and half <= y <= L - half):
            return False, 'wall %d' % i
    for i in range(17):
        for j in range(i + 1, 17):
            dx = abs(centres[i][0] - centres[j][0])
            dy = abs(centres[i][1] - centres[j][1])
            if dx < 1 and dy < 1:
                return False, 'overlap %d %d' % (i, j)
    return True, 'feasible'


def grid_centres(pitch, offset):
    cells = [(k % 5, k // 5) for k in range(17)]
    return [(offset + pitch * a, offset + pitch * b) for a, b in cells]


def packing_json(L, centres):
    sq = [{'x': s(x), 'y': s(y), 'cos': '1', 'sin': '0'} for x, y in centres]
    return {'L': s(L), 'squares': sq}


def compact(obj):
    return json.dumps(obj, separators=(',', ':'))


def main():
    OUT.mkdir(exist_ok=True)
    (HERE / 'refdeep').mkdir(exist_ok=True)
    ok = True
    # Grid at L = 5, unit pitch, exact contacts.
    L5 = F(5)
    g = grid_centres(F(1), F(1, 2))
    feas, why = check_axis(L5, g)
    print('grid L=5:', why)
    ok &= feas
    base = compact(packing_json(L5, g))
    (OUT / 'D4_grid.json').write_text(base)
    deep = '[' * DEPTH + ']' * DEPTH
    (OUT / 'D1_balanced_200000.json').write_text(deep)
    (OUT / 'D2_grid_deep_note.json').write_text(base[:-1] + ',"note":' + deep + '}')
    (OUT / 'D3_grid_note_1000.json').write_text(base[:-1] + ',"note":' + '[' * 1000 + ']' * 1000 + '}')
    (HERE / 'refdeep' / 'reference_U.json').write_text('[' * DEPTH)
    # Big-denominator feasible packing at L = 6.
    L6 = F(6)
    c = grid_centres(F(6, 5), F(3, 5))
    d0, d1 = F(1, 3 ** 4600), F(1, 7 ** 2600)
    c[0] = (c[0][0] + d0, c[0][1])
    c[1] = (c[1][0] + d1, c[1][1])
    feas, why = check_axis(L6, c)
    gap01 = (c[1][0] - F(1, 2)) - (c[0][0] + F(1, 2))
    # Exact integer comparison (str() itself is limited to 4300 digits, which is the point).
    big = gap01.denominator >= 10 ** 4300
    part_digits = max(max(len(str(v.numerator)), len(str(v.denominator))) for xy in c for v in xy)
    print('S2 L=6:', why, '| gap01 = 1/5 + 1/7^2600 - 1/3^4600 > 0:', gap01 > 0,
          '| gap01 denominator >= 10^4300:', big, '| max input part digits', part_digits)
    ok &= feas and gap01 > 0 and big and part_digits < 4300
    (OUT / 'S2_bigden_L6.json').write_text(compact(packing_json(L6, c)))
    print('INPUTS', 'OK' if ok else 'MISMATCH')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
