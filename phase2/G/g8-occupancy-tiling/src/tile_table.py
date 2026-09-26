# tile_table.py -- g8: exact frozen-weight (Kleddamag v1.1.0) minimum charge per occupancy tile.
# Own code (g8), uses the S8 path-A engine (copied to ../s8copy/src, unmodified).
# Data: Kleddamag v1.1.0 sites/weights (MIT, Copyright (c) 2026 Kleddamag and contributors).
#
# Target side T (rational).  Original container [0,T]^2, unit squares, centre domain [1/2, T-1/2]^2,
# cut into n x n equal closed tiles.  Scaling by Lc/T (Lc = 4613/1000, certificate container) maps it to
# [A/2, Lc - A/2]^2 with A = Lc/T (parent side).  For every interval I of the certificate's half-angle chain
# (orientations in the fundamental sector [0, pi/4]) and every tile k, we compute EXACTLY
#     m[I][k] = min over centres c in (tile_k  cap  envelope_I) of F(core_I(c))
# (None when tile_k cap envelope_I has empty interior).  One engine call per interval handles all tiles
# (geometry/rects are shared, only the queries differ).
import sys, os, json, time, argparse
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, 's8copy', 'src'))
from cert_a import load, expand_sites, parse_rules, budget_and_d4, interval_rows, CERT_SHA
from engine_a import Engine, envelope_poly


def tile_edges(Lc, T, n):
    A = Lc / T
    lo, hi = A / 2, Lc - A / 2
    return A, [lo + (hi - lo) * Fr(k, n) for k in range(n + 1)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--T', required=True)
    ap.add_argument('--n', type=int, default=6)
    ap.add_argument('--start', type=int, default=0)
    ap.add_argument('--stop', type=int, default=2048)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    cert, sha = load(os.path.join(HERE, 's8copy', 'data', 'certificate.json'), CERT_SHA)
    S = expand_sites(cert)
    images = parse_rules(cert, S)
    M = budget_and_d4(cert, S, images)['M']
    assert M == cert['budget_units']
    Lc = Fr(cert['L'])
    T = Fr(a.T)
    A, E = tile_edges(Lc, T, a.n)
    rows = interval_rows(cert, A=A, recompute_B=True)
    eng = Engine(S, images)
    n = a.n
    tiles = [(i, j) for j in range(n) for i in range(n)]   # k = j*n + i ; x-index i, y-index j
    mode = 'a' if (a.start > 0 and os.path.exists(a.out)) else 'w'
    out = open(a.out, mode)
    if mode == 'w':
        out.write(json.dumps(dict(kind='header', T=str(T), A=str(A), Lc=str(Lc), n=n, M=M,
                                  edges=[str(e) for e in E], cert_sha=sha)) + '\n')
    for idx in range(a.start, a.stop):
        row = rows[idx]
        ts = time.process_time()
        polys, which = [], []
        for k, (i, j) in enumerate(tiles):
            p = envelope_poly(row['r'], Lc, box=(E[i], E[i + 1], E[j], E[j + 1]))
            if p is not None:
                polys.append(p); which.append(k)
        mins = [None] * len(tiles)
        if polys:
            m, info = eng.min_over_polys(row['t'], row['B'], polys)
            for k, v in zip(which, m):
                mins[k] = int(v)
        out.write(json.dumps(dict(kind='iv', idx=idx, mins=mins, cpu=round(time.process_time() - ts, 3))) + '\n')
        out.flush()
    out.close()


if __name__ == '__main__':
    main()
