"""
SLOT confinement (primary code path).

Lemma SLOT (claim certified here).  Let P be a packing of 17 unit squares in [0,L]^2, L <= U_hi, and suppose 13 of its
squares (labelled by the LOCAL-E1 core C) have poses in the CORE BOX: centres within r_c of E1's (X_i, Y_i) (sup norm)
and angle offsets in [-w_c, w_c] around E1's reference angles.  Then every other square s of P lies in one of the
SLOT BOXES S_k (k in {2,4,9,13}): centre within r_s of E1's square k, angle offset in [-w_s, w_s] around E1's angle of k
(rattler 9: any angle).

Proof by exhaustion over cells of the free square's pose (centre in [1/2, U_hi-1/2]^2, angle in a full period):
every cell is (a) contained in a slot box, or (b) excluded: some core square i admits no separating option with s on
the cell ('empty' pair, interval FORCE test), or (c) excluded by a node certificate (walls + pairs of s and the core
squares within reach; dropping the other squares is a relaxation) with bound > U_hi or infeasible.
Cells are a regular grid in position, refined by bisection; angles: the two slot intervals (axis, tilted) and two
complementary intervals, each refined by bisection of the offset range (reference angle kept).
usage: slot.py [r_c w_c r_s w_s] [out.json]
"""
import os
import sys
import json
import math
import time
import copy
from fractions import Fraction as F
from flint import arb, fmpq
import configs
import assemble
import tighten
from ratgeom import pyth
assemble.Node.PARVER = 2
U = 4.675530093604551
U_hi = F(6516737830346070288263373431971037812025159, 1393796574908163946345982392040522594123776)
BASE = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/B/b2-crossover/g10work'
CORE = [0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16]
NONCORE = [2, 4, 9, 13]
LO = F(1, 2)
HI = U_hi - F(1, 2)


class Cfg:
    pass


def e1cfg():
    sq, L = configs.get('E1')
    return assemble.Config('E1', sq, L)


def sub_cfg(E, idx, cell):
    """configuration of the core squares idx (E1 poses) plus the free square (cell centre, reference t)"""
    c = Cfg()
    c.name = 'slot'
    c.n = len(idx) + 1
    c.Lref = E.Lref
    c.X = [E.X[i] for i in idx] + [cell['X']]
    c.Y = [E.Y[i] for i in idx] + [cell['Y']]
    c.t = [E.t[i] for i in idx] + [cell['t']]
    c.cs = [pyth(v) for v in c.t]
    c.phi0 = [2 * math.atan(float(v)) for v in c.t]
    return c


def angle_pieces(E, w_s):
    """partition of a full period into 4 offset ranges (reference t, elo, ehi): axis slot, complement, tilted slot,
    complement.  Coverage is re-proved by the checker."""
    t_ax = F(0)
    t_ti = E.t[4]                                         # E1's tilted reference (squares 4, 13 share it)
    phi_ti = 2 * math.atan(float(t_ti))                  # about -0.6947 (i.e. 50.195 deg mod 90)
    pieces = [(t_ax, -w_s, w_s), (t_ti, -w_s, w_s)]
    # complements: from axis+w_s up to tilted-w_s (+pi/2), and from tilted+w_s up to axis-w_s
    a1 = float(w_s); b1 = phi_ti + math.pi / 2 - float(w_s)          # (w_s, phi_ti + pi/2 - w_s)
    a2 = phi_ti + float(w_s); b2 = -float(w_s)                       # (phi_ti + w_s, -w_s)
    for (a, b) in ((a1, b1), (a2, b2)):
        mid = (a + b) / 2
        t = F(round(math.tan(mid / 2) * 10 ** 9), 10 ** 9)
        ph = 2 * math.atan(float(t))
        eps = 1e-7
        elo = F(round((a - ph - eps) * 10 ** 9), 10 ** 9) - F(1, 10 ** 9)
        ehi = F(round((b - ph + eps) * 10 ** 9), 10 ** 9) + F(1, 10 ** 9)
        pieces.append((t, elo, ehi))
    return pieces


def in_slot(cell, E, r_s, w_s):
    """cell (position box, angle piece) inside a slot box?  returns slot label or None (exact rationals)"""
    for k in NONCORE:
        if not (E.X[k] - r_s <= cell['X'] - cell['rx'] and cell['X'] + cell['rx'] <= E.X[k] + r_s and
                E.Y[k] - r_s <= cell['Y'] - cell['ry'] and cell['Y'] + cell['ry'] <= E.Y[k] + r_s):
            continue
        if k == 9:
            return k                                       # rattler: any angle
        if cell['t'] == E.t[k] and -w_s <= cell['elo'] and cell['ehi'] <= w_s:
            return k
    return None


def near_core(E, cell, reach):
    """core squares whose centre box can come within 'reach' (sup norm) of the cell's centre box"""
    out = []
    for i in CORE:
        dx = abs(E.X[i] - cell['X']) - cell['rx']
        dy = abs(E.Y[i] - cell['Y']) - cell['ry']
        if max(dx, dy) <= reach:
            out.append((max(dx, dy), i))
    return [i for (_, i) in sorted(out)]


def test_cell(E, cell, r_c, w_c, max_nodes=40):
    idx = near_core(E, cell, F(8, 5))
    c = sub_cfg(E, idx, cell)
    m = len(idx)
    rx = [r_c] * m + [cell['rx']]; ry = [r_c] * m + [cell['ry']]
    elo = [-w_c] * m + [cell['elo']]; ehi = [w_c] * m + [cell['ehi']]
    w = [max(abs(a), abs(b)) for a, b in zip(elo, ehi)]
    node = assemble.Node(c, rx, w, rx=rx, ry=ry, elo=elo, ehi=ehi)
    s = m
    for q in range(m):
        if not any(node.option_possible(q, s, *o) for o in assemble.options(q, s)):
            return {'kind': 'empty', 'core': idx[q]}
    nc, cb = assemble.node_bound_tree(c, rx, w, target=U_hi, max_nodes=max_nodes, rx=rx, ry=ry, elo=elo, ehi=ehi)
    if tighten.tree_status(nc, U_hi):
        nc['core_idx'] = idx
        return {'kind': 'node', 'cert': nc}
    return None


def split(cell):
    """bisect the widest dimension (position half-widths vs angle half-range scaled by 1)"""
    kids = []
    wa = (cell['ehi'] - cell['elo']) / 2
    if max(cell['rx'], cell['ry']) >= wa:
        if cell['rx'] >= cell['ry']:
            for sg in (-1, 1):
                k = dict(cell); k['rx'] = cell['rx'] / 2; k['X'] = cell['X'] + sg * cell['rx'] / 2; kids.append(k)
            return 'x', kids
        for sg in (-1, 1):
            k = dict(cell); k['ry'] = cell['ry'] / 2; k['Y'] = cell['Y'] + sg * cell['ry'] / 2; kids.append(k)
        return 'y', kids
    mid = (cell['elo'] + cell['ehi']) / 2
    k1 = dict(cell); k1['ehi'] = mid
    k2 = dict(cell); k2['elo'] = mid
    return 'e', [k1, k2]


def cell_key(cell):
    return {k: str(cell[k]) for k in ('X', 'Y', 'rx', 'ry', 't', 'elo', 'ehi')}


def solve(E, cell, r_c, w_c, r_s, w_s, stats, depth=0, minw=F(1, 400)):
    stats['cells'] += 1
    if stats['cells'] % 500 == 0:
        print('  cells', stats['cells'], 'slot', stats['slot'], 'empty', stats['empty'], 'node', stats['node'],
              'fail', stats['fail'], 'depth', depth, 'cell', float(cell['X']), float(cell['Y']), float(cell['rx']),
              float(cell['elo']), float(cell['ehi']), flush=True)
    if stats['cells'] > stats.get('budget', 10 ** 9):
        stats['fail'] += 1
        return {'cell': cell_key(cell), 'OPEN': True, 'budget': True}
    k = in_slot(cell, E, r_s, w_s)
    if k is not None:
        stats['slot'] += 1
        return {'cell': cell_key(cell), 'slot': k}
    res = test_cell(E, cell, r_c, w_c)
    if res is not None:
        stats[res['kind']] += 1
        out = {'cell': cell_key(cell), 'excl': res['kind']}
        if res['kind'] == 'empty':
            out['core'] = res['core']
        else:
            out['cert'] = res['cert']
        return out
    if max(cell['rx'], cell['ry']) < minw and (cell['ehi'] - cell['elo']) < 2 * minw:
        stats['fail'] += 1
        stats['fail_cells'].append(cell_key(cell))
        return {'cell': cell_key(cell), 'OPEN': True}
    dim, kids = split(cell)
    return {'cell': cell_key(cell), 'split': dim,
            'kids': [solve(E, kd, r_c, w_c, r_s, w_s, stats, depth + 1, minw) for kd in kids]}


def main():
    r_c = F(sys.argv[1]) if len(sys.argv) > 1 else F(3, 100)
    w_c = F(sys.argv[2]) if len(sys.argv) > 2 else F(3, 100)
    r_s = F(sys.argv[3]) if len(sys.argv) > 3 else F(1, 10)
    w_s = F(sys.argv[4]) if len(sys.argv) > 4 else F(1, 10)
    grid = int(sys.argv[5]) if len(sys.argv) > 5 else 16
    out = sys.argv[6] if len(sys.argv) > 6 else BASE + '/certs/chain2/slot_rc%s_wc%s_rs%s_ws%s.json' % tuple(
        str(v).replace('/', '_') for v in (r_c, w_c, r_s, w_s))
    E = e1cfg()
    pieces = angle_pieces(E, w_s)
    h = (HI - LO) / (2 * grid)
    stats = {'cells': 0, 'slot': 0, 'empty': 0, 'node': 0, 'fail': 0, 'fail_cells': [],
             'budget': int(os.environ.get('SLOT_BUDGET', '200000'))}
    only = os.environ.get('SLOT_PIECES')
    if only is not None:
        pieces = [pieces[int(k)] for k in only.split(',')]
    t0 = time.time()
    roots = []
    for (t, elo, ehi) in pieces:
        for gx in range(grid):
            for gy in range(grid):
                cell = {'X': LO + (2 * gx + 1) * h, 'Y': LO + (2 * gy + 1) * h, 'rx': h, 'ry': h,
                        't': t, 'elo': elo, 'ehi': ehi}
                roots.append(solve(E, cell, r_c, w_c, r_s, w_s, stats))
        print('piece', str(t), float(elo), float(ehi), stats['cells'], stats['slot'], stats['empty'], stats['node'],
              stats['fail'], round(time.time() - t0, 1), flush=True)
    cert = {'kind': 'slot', 'core': CORE, 'noncore': NONCORE, 'r_c': str(r_c), 'w_c': str(w_c), 'r_s': str(r_s),
            'w_s': str(w_s), 'target': str(U_hi), 'grid': grid, 'domain': [str(LO), str(HI)],
            'E1_X': [str(v) for v in E.X], 'E1_Y': [str(v) for v in E.Y], 'E1_t': [str(v) for v in E.t],
            'pieces': [[str(t), str(a), str(b)] for (t, a, b) in pieces], 'roots': roots, 'parver': 2}
    rec = {k: v for k, v in stats.items() if k != 'fail_cells'}
    rec.update({'r_c': str(r_c), 'w_c': str(w_c), 'r_s': str(r_s), 'w_s': str(w_s), 'time': time.time() - t0,
                'ok': stats['fail'] == 0, 'fail_sample': stats['fail_cells'][:5]})
    if stats['fail'] == 0:
        json.dump(cert, open(out, 'w'))
        rec['cert'] = out
    with open(BASE + '/logs/slot.jsonl', 'a') as f:
        f.write(json.dumps(rec) + '\n')
    print(json.dumps(rec), flush=True)


if __name__ == '__main__':
    main()
