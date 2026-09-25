"""SN-REDOCK piece file, version make_pieces_v1.

Reads the pinned exact E1V (inputs/e1_rational_at_V.json; commit 532630f1, sha256 80517f41...), recomputes its
short-neighbour graph exactly (|c_i - c_j|^2 < 5/4) and its components, requires them to equal the six M2
components {0,3,4,5,7,8,13}, {1}, {2,6,9,15}, {10}, {11,12,16}, {14}, and writes pieces_E1V_v1.json:
for every group q (members in increasing label order)
  centroid g_q = mean of the member centres (exact rational, and its double),
  offsets o_i = c_i - g_q (exact rational, and doubles),
  frames (cos_i, sin_i) (exact rational) and theta_i = atan2(sin_i, cos_i) (double).
The groups are a fixed PARAMETRIZATION of the initial pieces (M4): they are not claimed to stay components.
Doubles are written with repr() (shortest round-trip decimal), so node's parseFloat reads the identical binary64.
usage: python make_pieces_v1.py   (writes pieces_E1V_v1.json next to this file)
"""
import hashlib, json, math, os, sys
sys.dont_write_bytecode = True  # keep pinned directories free of __pycache__
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sn_classify_v1 as C  # noqa: E402

SRC = os.path.join(HERE, 'inputs', 'e1_rational_at_V.json')
SRC_SHA = '80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70'
M2 = [[0, 3, 4, 5, 7, 8, 13], [1], [2, 6, 9, 15], [10], [11, 12, 16], [14]]


def main():
    raw = open(SRC, 'rb').read()
    if hashlib.sha256(raw).hexdigest() != SRC_SHA:
        raise ValueError('E1V input changed')
    L, rows = C.exact_rows(json.loads(raw))
    edges = C.graph_exact(rows)
    comps = C.components(len(rows), edges)
    if comps != M2:
        raise ValueError(f'components differ from M2: {comps}')
    groups = []
    for mem in comps:
        gx = sum(rows[i][0] for i in mem) / len(mem)
        gy = sum(rows[i][1] for i in mem) / len(mem)
        sq = []
        for i in mem:
            x, y, c, s = rows[i]
            sq.append({'label': i, 'ox': str(x - gx), 'oy': str(y - gy), 'cos': str(c), 'sin': str(s),
                       'ox_f': repr(float(x - gx)), 'oy_f': repr(float(y - gy)),
                       'theta_f': repr(math.atan2(float(s), float(c)))})
        groups.append({'members': mem, 'gx': str(gx), 'gy': str(gy), 'gx_f': repr(float(gx)), 'gy_f': repr(float(gy)),
                       'squares': sq})
    out = {'tool': 'make_pieces_v1.py', 'source': 'inputs/e1_rational_at_V.json', 'source_commit': '532630f17e9535d243be44a00e4347a9252f4e56',
           'source_sha256': SRC_SHA, 'L_source': str(L), 'n': len(rows), 'short_neighbour_edges': edges,
           'components_equal_M2': True,
           'note': 'groups = fixed parametrization of the initial pieces (M4); reference placement X=g, phi=0, d=0 reproduces E1V',
           'groups': groups}
    p = os.path.join(HERE, 'pieces_E1V_v1.json')
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, indent=1)
        f.write('\n')
    print(json.dumps({'pieces': 'pieces_E1V_v1.json', 'sha256': hashlib.sha256(open(p, 'rb').read()).hexdigest(),
                      'components': comps, 'n_edges': len(edges)}))


if __name__ == '__main__':
    main()
