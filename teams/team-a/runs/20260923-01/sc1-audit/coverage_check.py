"""sc1-audit coverage checker (own code, exact).

For each of the 16 certificate files cert_k{k}r{r}.jsonl:
  (1) every line parses; its (k,r) equals the file's cell; boxes are exact rationals with
      -UMAX <= lo < hi <= UMAX in both coordinates; status in {OK, F<=D}.
  (2) EXACT COVER by elementary-cell multiplicity: let X (resp. Y) be the sorted set of all u1 (resp. u2)
      endpoints.  Every leaf is a union of elementary cells [X_i,X_{i+1}] x [Y_j,Y_{j+1}].  We add 1 to each
      elementary cell a leaf contains and require multiplicity exactly 1 everywhere, X_0=Y_0=-UMAX and
      X_last=Y_last=UMAX.  Then the closed leaves cover [-UMAX,UMAX]^2 and have pairwise disjoint interiors.
  (3) sha256 of each file equals the hash recorded by the master (update_certificate.json) and SHA256SUMS.txt.
  (4) theta(UMAX) > pi/4 exactly (tan(theta(UMAX)) = 2U/(1-U^2) > 1), so [-UMAX,UMAX] covers all orientations
      theta in [-pi/4, pi/4].
Replay:  /opt/homebrew/bin/python3 coverage_check.py      (run from this directory)
"""
import json, hashlib, sys, os
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
SRC = os.path.join(ROOT, 'archive/packing17_proof_7pc6f5x7/responses/r3_20260922/family-B')
MASTER = os.path.join(ROOT, 'archive/packing17_proof_7pc6f5x7/reviews/master_update_check_20260922_r3/update_certificate.json')
UMAX = Fr(41422, 100000)


def main():
    assert 2 * UMAX / (1 - UMAX ** 2) > 1, "theta(UMAX) must exceed pi/4"
    master = json.load(open(MASTER))
    mhash = {tuple(t['cell']): t['sha256'] for t in master['SC1_tilings']}
    sums = {}
    for line in open(os.path.join(SRC, 'SHA256SUMS.txt')):
        hsh, name = line.split()
        sums[name.lstrip('*')] = hsh
    summary = {'cells': {}, 'total_leaves': 0, 'status_counts': {}, 'all_ok': True}
    for k in range(4):
        for r in range(4):
            fn = 'cert_k%dr%d.jsonl' % (k, r)
            raw = open(os.path.join(SRC, fn), 'rb').read()
            sha = hashlib.sha256(raw).hexdigest()
            leaves = []
            ok = True
            for ln in raw.decode().splitlines():
                o = json.loads(ln)
                if (o['k'], o['r']) != (k, r):
                    ok = False
                a, b = Fr(o['u1'][0]), Fr(o['u1'][1])
                c, e = Fr(o['u2'][0]), Fr(o['u2'][1])
                if not (-UMAX <= a < b <= UMAX and -UMAX <= c < e <= UMAX):
                    ok = False
                if o['status'] not in ('OK', 'F<=D'):
                    ok = False
                leaves.append((a, b, c, e, o['status']))
                summary['status_counts'][o['status']] = summary['status_counts'].get(o['status'], 0) + 1
            X = sorted({x for L in leaves for x in (L[0], L[1])})
            Y = sorted({y for L in leaves for y in (L[2], L[3])})
            ix = {x: i for i, x in enumerate(X)}; iy = {y: j for j, y in enumerate(Y)}
            cnt = [[0] * (len(Y) - 1) for _ in range(len(X) - 1)]
            for (a, b, c, e, st) in leaves:
                for i in range(ix[a], ix[b]):
                    row = cnt[i]
                    for j in range(iy[c], iy[e]):
                        row[j] += 1
            mult = {}
            for row in cnt:
                for v in row:
                    mult[v] = mult.get(v, 0) + 1
            cover = (X[0] == -UMAX and X[-1] == UMAX and Y[0] == -UMAX and Y[-1] == UMAX and set(mult) == {1})
            area = sum((L[1] - L[0]) * (L[3] - L[2]) for L in leaves)
            hash_ok = (sha == mhash[(k, r)] == sums[fn])
            cell_ok = ok and cover and hash_ok and area == (2 * UMAX) ** 2
            summary['cells']['%d%d' % (k, r)] = {
                'leaves': len(leaves), 'elementary_cells': (len(X) - 1) * (len(Y) - 1),
                'multiplicities': {str(m): n for m, n in sorted(mult.items())},
                'exact_cover': cover, 'area_identity': area == (2 * UMAX) ** 2, 'sha256_matches_master_and_sums': hash_ok,
                'min_width_u1': str(min(L[1] - L[0] for L in leaves)), 'min_width_u2': str(min(L[3] - L[2] for L in leaves)),
                'OK': sum(1 for L in leaves if L[4] == 'OK'), 'F<=D': sum(1 for L in leaves if L[4] == 'F<=D'),
                'pass': cell_ok}
            summary['total_leaves'] += len(leaves)
            summary['all_ok'] = summary['all_ok'] and cell_ok
            print('cell (%d,%d): %d leaves, %d elementary cells, multiplicities %s, cover %s, hash %s -> %s'
                  % (k, r, len(leaves), (len(X) - 1) * (len(Y) - 1), dict(sorted(mult.items())), cover, hash_ok,
                     'PASS' if cell_ok else 'FAIL'), flush=True)
    print('total leaves', summary['total_leaves'], 'status counts', summary['status_counts'])
    print('COVERAGE:', 'PASS (16/16 cells exact cover)' if summary['all_ok'] else 'FAIL')
    json.dump(summary, open(os.path.join(HERE, 'coverage_summary.json'), 'w'), indent=1)
    return 0 if summary['all_ok'] else 1


if __name__ == '__main__':
    sys.exit(main())
