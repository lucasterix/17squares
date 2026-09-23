"""Discovery-level (float) comparisons, own code:
 (a) each exact export vs its pool numerical original (centre / angle / L change);
 (b) S000 exact export vs E1 (archive/legacy_workspace/candidate_data.json)
     under the 8 container symmetries and relabelling (nearest-centre bijection).
python e1_match.py -> out/e1_match.json
"""
import json
import math
from fractions import Fraction as Q
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROD = HERE.parent / 'cons-sym'
REPO = HERE.parents[4]
HP = math.pi / 2


def fold(a):
    """distance of angle a to 0 modulo pi/2"""
    a = a % HP
    return min(a, HP - a)


def load_exact(sid):
    d = json.loads((PROD / f'exact/{sid}_rational.json').read_text(encoding='utf-8'))
    L = float(Q(d['L']))
    sq = [(float(Q(r['x'])), float(Q(r['y'])), math.atan2(float(Q(r['sin'])), float(Q(r['cos'])))) for r in d['squares']]
    return L, sq


def sym_maps(L):
    out = []
    for swap in (False, True):
        for fx in (False, True):
            for fy in (False, True):
                def m(x, y, t, swap=swap, fx=fx, fy=fy):
                    s = 1
                    if swap:
                        x, y = y, x
                        s = -s
                    if fx:
                        x = L - x
                        s = -s
                    if fy:
                        y = L - y
                        s = -s
                    return x, y, s * t
                out.append(((swap, fx, fy), m))
    return out


def match(A, B, L):
    best = None
    for tag, m in sym_maps(L):
        Am = [m(*a) for a in A]
        used = set()
        rows = []
        ok = True
        for (x, y, t) in Am:
            j = min(range(len(B)), key=lambda k: math.hypot(x - B[k][0], y - B[k][1]))
            if j in used:
                ok = False
                break
            used.add(j)
            rows.append((math.hypot(x - B[j][0], y - B[j][1]), fold(t - B[j][2])))
        if not ok:
            continue
        score = max(r[0] + r[1] for r in rows)
        if best is None or score < best[0]:
            best = (score, tag, rows)
    return best


def main():
    res = {'exact_vs_pool': {}, 'S000_vs_E1': None}
    pool = {e['id']: e for e in json.loads((PROD / 'pool/pool.json').read_text(encoding='utf-8'))['entries']}
    for sid in ['S000', 'S001', 'S004', 'S005', 'S006', 'S007']:
        L, sq = load_exact(sid)
        e = pool[sid]
        P = [(float(r['x']), float(r['y']), float(r['theta'])) for r in e['config']['squares']]
        Lp = float(e['config']['L'])
        dc = max(math.hypot(a[0] - b[0], a[1] - b[1]) for a, b in zip(sq, P))
        da = max(fold(a[2] - b[2]) for a, b in zip(sq, P))
        res['exact_vs_pool'][sid] = {'pool_L': e['L'], 'config_L': e['config']['L'], 'exact_L_float': repr(L),
                                     'L_increase': L - Lp, 'max_centre_move': dc, 'max_angle_change': da}
    e1 = json.loads((REPO / 'archive/legacy_workspace/candidate_data.json').read_text(encoding='utf-8'))
    E = [(float(r['x']), float(r['y']), float(r['theta'])) for r in e1['squares']]
    L, sq = load_exact('S000')
    score, tag, rows = match(sq, E, L)
    cd = sorted(r[0] + r[1] for r in rows)
    res['S000_vs_E1'] = {'symmetry(swap,fx,fy)': tag, 'max_score': score,
                         'per_square_centre+angle_sorted': cd,
                         'n_within_1e-12': sum(1 for x in cd if x < 1e-12),
                         'n_within_1e-9': sum(1 for x in cd if x < 1e-9),
                         'max_centre_dev': max(r[0] for r in rows), 'max_angle_dev': max(r[1] for r in rows),
                         'E1_L': e1['L'][:22], 'S000_L': repr(L)}
    with open(HERE / 'out/e1_match.json', 'w', encoding='utf-8', newline='\n') as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
