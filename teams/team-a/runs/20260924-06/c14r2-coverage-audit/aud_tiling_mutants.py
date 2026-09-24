#!/usr/bin/env python3
"""Mutation self-test of aud_tiling.partition/inside on a REAL certified job (read-only): the unmodified leaf set
must pass; dropping a leaf, duplicating a leaf, shrinking a leaf, and splitting a leaf into overlapping halves must
each fail.  Also mutation tests of aud_closure-style closure are not needed (it reproduces the producer exactly).
Run from the worktree root."""
import json, os, sys, itertools
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import aud_tiling as T
M = T.M
job = 'mpairs_111_0e000e01-0e110e00_mp'
r = [x for x in json.load(open(os.path.join(M, 'certs', 'mpairs_summary.json'))) if x['job'] == job][0]
boxes = T.read_boxes(os.path.join(M, 'certs', job + '.jsonl.gz'), 2)
ib = [tuple(T.iv(x) for x in b[:2]) for b in r['init_boxes']]
def ok(bs):
    for t in ib:
        sub = [b for b in bs if T.inside(b, t)]
        if not T.partition(t, sub):
            return False
    return all(sum(1 for t in ib if T.inside(b, t)) == 1 for b in bs)
res = {'orig': ok(boxes)}
big = max(range(len(boxes)), key=lambda i: (boxes[i][0][1] - boxes[i][0][0]) * (boxes[i][1][1] - boxes[i][1][0]))
b = boxes[big]
res['drop'] = ok(boxes[:big] + boxes[big + 1:])
res['dup'] = ok(boxes + [b])
shr = ((b[0][0], (b[0][0] + b[0][1]) / 2), b[1])
res['shrink'] = ok(boxes[:big] + [shr] + boxes[big + 1:])
m = (b[0][0] + b[0][1]) / 2; q = (b[0][1] - b[0][0]) / 4
over = [((b[0][0], m + q), b[1]), ((m, b[0][1]), b[1])]
res['overlap'] = ok(boxes[:big] + over + boxes[big + 1:])
print(job, len(boxes), 'boxes', res)
print('MUTANTS', 'PASS' if res['orig'] and not any(v for k, v in res.items() if k != 'orig') else 'FAIL')
