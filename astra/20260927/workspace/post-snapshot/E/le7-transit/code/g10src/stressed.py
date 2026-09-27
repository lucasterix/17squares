"""identify the squares carrying stress in the fixed-angle reference LP (FLOAT diagnostic; used to choose
which squares to DROP from a node certificate -- dropping squares is always a valid relaxation)"""
import json
from fractions import Fraction as F
import configs
import assemble


def stressed_squares(name, r=F(1, 10 ** 6)):
    sq, L = configs.get(name)
    cfg = assemble.Config(name, sq, L)
    node = assemble.Node(cfg, r, F(0))
    forced, unforced, empty = node.classify()
    rows = node.wall_rows()
    for (i, j), grp in forced.items():
        rows += node.group_rows(i, j, grp)
    st, val, y, x = assemble.solve_lp(node, rows)
    S = set()
    for (row, rhs, tag), v in zip(rows, y):
        if v > 1e-9:
            if tag[0] in ('WL', 'WR', 'WB', 'WT'):
                S.add(tag[1])
            else:
                S.add(tag[1]); S.add(tag[2])
    return sorted(S), val, L


if __name__ == '__main__':
    out = {}
    for name in ['E1', 'Burns', 'L3', 'M2', 'Cantrell', 'S007', 'Cross', 'F45', 'L4701', 'L4683b']:
        S, val, L = stressed_squares(name)
        free = [i for i in range(17) if i not in S]
        out[name] = {'stressed': S, 'unstressed': free, 'lp': val, 'L': L}
        print(name, 'unstressed', free, 'lp-L=%.2e' % (val - L))
    json.dump(out, open('../data/stressed.json', 'w'), indent=1)
