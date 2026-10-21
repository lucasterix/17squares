#!/usr/bin/env python3
"""aud_tiling.py -- c14r2-coverage-audit: OWN exact domain-coverage check of every certificate the closure uses.
Does not check Farkas trees (that is the kernels' arithmetic); checks only COVERAGE, exactly (Fraction):
  singles  : certified leaf intervals (file boxes) + summary open leaves partition [1/128, 41422/100000]
             (sorted, contiguous, no overlap);
  N >= 2   : (i) summary init_boxes == product of the slots' single open leaves (F-domains); (ii) every leaf box
             lies inside exactly one init box; (iii) inside each init box the leaves form an exact partition,
             proved by recursive midpoint splitting (a split is taken in a dimension whose midpoint no leaf
             straddles; success => the closed leaves cover the box with pairwise disjoint interiors).
Jobs: all singles/msingles and every job counted complete by BOTH kernels (from aud_closure.json's inputs:
recomputed here as 'summary open == []' AND listed in the AND set file aud_and_jobs.txt).
Usage (from worktree root): python3 aud_tiling.py <part> <nparts>   -> aud_tiling_<part>.json"""
import gzip, itertools, json, os, sys
from fractions import Fraction as Q
HERE = os.path.dirname(os.path.abspath(__file__))
M = 'teams/team-a/runs/20260923-03/c14r2-merge'
MMIN, MMAX = Q(1, 128), Q(41422, 100000)
sys.setrecursionlimit(10000)


def iv(b):
    return (Q(b[0]), Q(b[1]))


def read_boxes(path, n):
    out = []
    if not os.path.exists(path):
        return out
    with gzip.open(path, 'rt') as fh:
        for line in fh:
            k = line.find(',"tree"')
            if line.startswith('{"box"') and k > 0:
                b = json.loads(line[:k] + '}')['box']
            else:
                b = json.loads(line)['box']
            assert len(b) == n, ('box dimension', path)
            out.append(tuple(iv(x) for x in b))
    return out


def partition(R, boxes):
    """True iff the closed boxes (all inside R) tile R exactly with disjoint interiors, via midpoint splits."""
    if not boxes:
        return False
    if len(boxes) == 1:
        return boxes[0] == R
    if R in boxes:
        return False
    for j in range(len(R)):
        lo, hi = R[j]
        mid = (lo + hi) / 2
        if all(b[j][1] <= mid or b[j][0] >= mid for b in boxes):
            L = [b for b in boxes if b[j][1] <= mid]
            H = [b for b in boxes if b[j][0] >= mid]
            if len(L) + len(H) != len(boxes):
                return False
            RL = R[:j] + ((lo, mid),) + R[j + 1:]
            RH = R[:j] + ((mid, hi),) + R[j + 1:]
            return partition(RL, L) and partition(RH, H)
    return False


def inside(b, R):
    return all(R[j][0] <= b[j][0] and b[j][1] <= R[j][1] and b[j][0] < b[j][1] for j in range(len(R)))


def main():
    part, nparts = int(sys.argv[1]), int(sys.argv[2])
    summ = {}
    for lv in ['singles', 'pairs', 'cpairs', 'msingles', 'mpairs', 'mtriples', 'mcpairs', 'mctriples']:
        for r in json.load(open(os.path.join(M, 'certs', lv + '_summary.json'))):
            summ[r['job']] = (lv, r)
    and_jobs = set(open(os.path.join(HERE, 'aud_and_jobs.txt')).read().split())
    fdom = {}
    for j, (lv, r) in summ.items():
        if lv.endswith('singles'):
            fdom[(lv.startswith('m'), r['si'], tuple(r['regions'][0]), r['signs'][0])] = sorted(iv(o[0]) for o in r['open'])
    todo = sorted(j for j, (lv, r) in summ.items() if lv.endswith('singles') or j in and_jobs)
    todo = todo[part::nparts]
    res = {'part': part, 'n': len(todo), 'fail': [], 'boxes': 0, 'by_level': {}}
    for idx, j in enumerate(todo):
        lv, r = summ[j]
        N = len(r['regions'])
        boxes = read_boxes(os.path.join(M, 'certs', j + '.jsonl.gz'), N)
        res['boxes'] += len(boxes)
        res['by_level'][lv] = res['by_level'].get(lv, 0) + 1
        try:
            if lv.endswith('singles'):
                ivs = sorted([b[0] for b in boxes] + [iv(o[0]) for o in r['open']])
                assert ivs and ivs[0][0] == MMIN and ivs[-1][1] == MMAX, 'ends'
                assert all(a[1] == b[0] for a, b in zip(ivs, ivs[1:])), 'gap/overlap'
                assert all(a[0] < a[1] for a in ivs), 'degenerate'
            else:
                assert not r['open'], 'open boxes listed'
                mv = lv.startswith('m')
                F = [fdom[(mv, r['si'], tuple(r['regions'][q]), r['signs'][q])] for q in range(N)]
                prod = set(itertools.product(*F))
                ib = set(tuple(iv(x) for x in b[:N]) for b in r['init_boxes'])
                assert ib == prod, 'init_boxes != F-domain product'
                buck = {t: [] for t in ib}
                for b in boxes:
                    hit = [t for t in ib if inside(b, t)]
                    assert len(hit) == 1, 'leaf not inside exactly one init box'
                    buck[hit[0]].append(b)
                for t, bs in buck.items():
                    assert partition(t, bs), 'init box not partitioned'
        except AssertionError as e:
            res['fail'].append([j, str(e)])
        if idx % 200 == 0:
            print(part, idx, len(todo), res['boxes'], len(res['fail']), file=sys.stderr, flush=True)
    json.dump(res, open(os.path.join(HERE, f'aud_tiling_{part}.json'), 'w'), indent=1)
    print('AUD TILING part', part, 'jobs', res['n'], 'boxes', res['boxes'], 'fail', len(res['fail']), res['fail'][:5])


if __name__ == '__main__':
    main()
