"""Calibration gate (a): branches read from exact E1V at E1V's rational angles -> LP -> exact packing.
Replay (from this directory):  python gate_a.py
Input: teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json (E1V, exact rational packing at L=V).
Expected: exact packing with U <= L <= V, own exact check admissible, master verifier PASS.
If L < U: FREEZE (not expected)."""
import json, os, subprocess, sys
from fractions import Fraction as F
import exact_lpx as E

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
E1V = os.path.join(REPO, 'teams', 'team-b', 'runs', '20260922-01', 'lp-branch', 'e1_rational_at_V.json')


def main():
    d = json.load(open(E1V, encoding='utf-8'))
    L = F(d['L'])
    xs = [F(q['x']) for q in d['squares']]
    ys = [F(q['y']) for q in d['squares']]
    cs = [F(q['cos']) for q in d['squares']]
    ss = [F(q['sin']) for q in d['squares']]
    chk = E.check_packing(L, xs, ys, cs, ss)
    assert chk['admissible'], chk
    c, s, h, tau = E.geom(cs, ss)
    beta = []
    for p, (i, j) in enumerate(E.PAIRS):
        best = None
        for b in range(8):
            nx, ny = E.branch_normal(c, s, p, b)
            gap = nx * (xs[j] - xs[i]) + ny * (ys[j] - ys[i]) - tau[p]
            if best is None or gap > best[0]:
                best = (gap, b)
        assert best[0] >= 0, ('E1V pair without satisfied branch', i, j)
        beta.append(best[1])
    os.makedirs(os.path.join(HERE, 'gate_a'), exist_ok=True)
    cell = {'source': 'E1V teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json; beta = exact max-gap branch per pair',
            'cos': [str(v) for v in cs], 'sin': [str(v) for v in ss], 'beta': beta,
            'x_float': [float(v) for v in xs], 'y_float': [float(v) for v in ys]}
    cp = os.path.join(HERE, 'gate_a', 'e1v_cell.json')
    json.dump(cell, open(cp, 'w', encoding='utf-8', newline='\n'))
    op = os.path.join(HERE, 'gate_a', 'e1v_lp_float.json')
    pr = subprocess.run(['node', os.path.join(HERE, 'lpx_cli.js'), 'solve', cp, op], capture_output=True, text=True)
    print('node:', pr.stdout.strip(), pr.stderr.strip())
    lp = json.load(open(op, encoding='utf-8'))
    cell['basis'] = lp['basis']
    json.dump(cell, open(cp, 'w', encoding='utf-8', newline='\n'))
    rec = E.exact_step(cell, os.path.join(HERE, 'gate_a', 'e1v_lp'))
    rec['L_minus_V_float'] = rec.get('L_float', 0) - float(L)
    rec['E1V_L'] = str(L)
    with open(os.path.join(HERE, 'gate_a', 'e1v_lp.exact_record.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({k: v for k, v in rec.items() if k != 'stress_rows'}, indent=1))


if __name__ == '__main__':
    main()
