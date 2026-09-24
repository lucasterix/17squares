"""rotarc-audit-check: independent re-derivation of the rotarc-audit input screen
(screen_frozen.py) on the 568 cons-obst FROZEN raw exact records (commit e51c611d).

Independent method: two squares overlap iff their exact intersection polygon
(Sutherland-Hodgman clipping, Fractions) has positive area; wall violation iff
the exact axis half-extent (|c|+|s|)/2 pushes a square outside [0, L]. No
separating-axis code and no distance shortcut is shared with screen_frozen.py.
Also computes, per record, the minimum number of squares whose deletion removes
every violation (exact minimum hitting set by brute force).

Replay: python screen_check.py     expected last line: SCREEN_CHECK PASS
"""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import json
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
COMMIT = 'e51c611d'
DIRP = 'teams/team-b/runs/20260924-04/cons-obst/exact/frozen'


def need(cond, msg):
    if not cond:
        raise RuntimeError('CHECK FAILED: ' + msg)


def git(*args):
    return subprocess.run(['git', '-C', str(ROOT)] + list(args), capture_output=True, check=True).stdout


def square_poly(x, y, c, s):
    # counter-clockwise vertices of the unit square with frame (c, s)
    pts = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    return [(x + (a*c - b*s)/2, y + (a*s + b*c)/2) for a, b in pts]


def clip(poly, P, Q):
    # keep the left side of the directed edge P->Q (closed)
    out = []
    N = len(poly)

    def side(Z):
        return (Q[0] - P[0])*(Z[1] - P[1]) - (Q[1] - P[1])*(Z[0] - P[0])
    for i in range(N):
        A, B = poly[i], poly[(i + 1) % N]
        fa, fb = side(A), side(B)
        if fa >= 0:
            out.append(A)
        if (fa > 0 > fb) or (fb > 0 > fa):
            t = fa/(fa - fb)
            out.append((A[0] + t*(B[0] - A[0]), A[1] + t*(B[1] - A[1])))
    return out


def area2(poly):
    n = len(poly)
    return sum(poly[i][0]*poly[(i + 1) % n][1] - poly[(i + 1) % n][0]*poly[i][1] for i in range(n))


def overlap(pa, pb):
    xa = [p[0] for p in pa]; ya = [p[1] for p in pa]
    xb = [p[0] for p in pb]; yb = [p[1] for p in pb]
    if min(xa) >= max(xb) or min(xb) >= max(xa) or min(ya) >= max(yb) or min(yb) >= max(ya):
        return False
    poly = pa
    for i in range(4):
        poly = clip(poly, pb[i], pb[(i + 1) % 4])
        if len(poly) < 3:
            return False
    return area2(poly) > 0


def min_hitting(pairs, walls):
    forced = set(walls)
    rest = [p for p in pairs if not (p[0] in forced or p[1] in forced)]
    for extra in range(0, 18):
        for S in combinations(range(17), extra):
            s = set(S)
            if all(p[0] in s or p[1] in s for p in rest):
                return len(forced) + extra
    raise RuntimeError('unreachable')


def main():
    audit = json.loads((HERE.parent / 'rotarc-audit' / 'screen_frozen_out.json').read_text(encoding='utf-8'))
    names = sorted(p for p in git('ls-tree', '--name-only', COMMIT, DIRP + '/').decode().split('\n')
                   if p.endswith('_raw_exact.json'))
    need(len(names) == 568, 'record count')
    hist, mh_hist, eligible = {}, {}, 0
    U_UP = F(4675531, 10**6)
    for name in names:
        d = json.loads(git('show', f'{COMMIT}:{name}'))
        L = F(d['L'])
        need(L < U_UP, 'record L below 4.675531 (U = 4.67553009...)')
        sq = [(F(q['x']), F(q['y']), F(q['cos']), F(q['sin'])) for q in d['squares']]
        need(len(sq) == 17 and all(c*c + s*s == 1 for _, _, c, s in sq), 'unit frames')
        polys = [square_poly(*q) for q in sq]
        need(all(area2(p) == 2 for p in polys), 'ccw unit squares have doubled area 2')
        pairs = [(i, j) for i, j in combinations(range(17), 2) if overlap(polys[i], polys[j])]
        walls = []
        for i, (x, y, c, s) in enumerate(sq):
            h = (abs(c) + abs(s))/2
            if x - h < 0 or x + h > L or y - h < 0 or y + h > L:
                walls.append(i)
        key = str((len(pairs), len(walls)))
        hist[key] = hist.get(key, 0) + 1
        mh = min_hitting(pairs, walls)
        mh_hist[mh] = mh_hist.get(mh, 0) + 1
        if mh <= 1:
            eligible += 1
    need(hist == audit['violation_histogram_(pairs,walls)'], 'histogram equals the audit screen exactly')
    need(eligible == audit['eligible_single_culprit'] == 0, 'no single-deletion admissible 16-family')
    out = {'commit': COMMIT, 'records': len(names), 'histogram_matches_audit': True,
           'min_deletions_to_admissible_histogram': {str(k): v for k, v in sorted(mh_hist.items())},
           'single_deletion_eligible': eligible}
    with (HERE / 'screen_check_out.json').open('w', encoding='utf-8', newline='\n') as fh:
        fh.write(json.dumps(out, indent=1) + '\n')
    print(json.dumps(out))
    print('SCREEN_CHECK PASS')


if __name__ == '__main__':
    main()
