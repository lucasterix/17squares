#!/opt/homebrew/bin/python3
"""cert2_consistency.py -- structural provenance check for Route III (core-plus-x cert2).

Own code, standard library only (reads files, no geometry). The Route III adversary
(xaudit-core-plus-x) pinned the hashes of its checkers and of bb2.py / bb2_verify.py,
but not of the certificate files. This script checks, for r = 1 and r = 0, that the
committed certificate files (core-plus-x/cert2/r{1,0}_jb/tasks_*.jsonl, tracked at
c6f8e6f) are the ones the adversary replayed:
  (a) the set of task ids equals the set of ids in the adversary's per-task replay
      records xaudit-core-plus-x/out/xreplay_r{1,0}.jsonl;
  (b) for every task, the number of 'K' symbols in its decompressed trace equals the
      adversary's recorded number of re-proved kills for that task;
  (c) the totals equal the adversary's summaries (3,206,184 and 16,750,399), and every
      adversary record has nfails = 0, repairs = 0, complete = true.
It optionally compares the per-task results of this synthesis's own partial replay
(replay_out/xreplay_r1_ck.jsonl, produced with an unmodified copy of xverify.py) with
the adversary's records (kills and kill reasons).

Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/closure-writeup/cert2_consistency.py
Expected last line: CERT2 CONSISTENCY: ALL PASS
"""
import base64
import json
import os
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
BAD = []


def fail(m):
    BAD.append(m)
    print('FAIL', m)


out = {}
for r, total in ((1, 3206184), (0, 16750399)):
    cdir = os.path.join(RUN, 'core-plus-x', 'cert2', 'r%d_jb' % r)
    tasks = {}
    for fn in sorted(os.listdir(cdir)):
        if fn.startswith('tasks_'):
            for line in open(os.path.join(cdir, fn)):
                line = line.strip()
                if line:
                    t = json.loads(line)
                    if t['id'] in tasks:
                        fail('duplicate task id %s r=%d' % (t['id'], r))
                    tasks[t['id']] = t
    adv = {}
    for line in open(os.path.join(RUN, 'xaudit-core-plus-x', 'out', 'xreplay_r%d.jsonl' % r)):
        o = json.loads(line)
        adv[o['id']] = o
    if set(tasks) != set(adv):
        fail('r=%d task id sets differ (%d vs %d)' % (r, len(tasks), len(adv)))
    nk = 0
    mism = 0
    for i, t in tasks.items():
        tr = zlib.decompress(base64.b64decode(t['trace_z'])).decode()
        k = tr.count('K')
        nk += k
        a = adv.get(i)
        if a is None or a['kills'] != k:
            mism += 1
        if a is not None and (a['nfails'] != 0 or a['repairs'] != 0 or not a['complete']):
            fail('r=%d adversary record %s not clean' % (r, i))
    if mism:
        fail('r=%d: %d tasks with kill-count mismatch' % (r, mism))
    if nk != total or sum(a['kills'] for a in adv.values()) != total:
        fail('r=%d totals %d / %d != %d' % (r, nk, sum(a['kills'] for a in adv.values()), total))
    out['r%d' % r] = {'tasks': len(tasks), 'K_symbols': nk, 'adversary_kills': sum(a['kills'] for a in adv.values()),
                      'per_task_mismatches': mism}
    print('r=%d tasks %d K-symbols %d adversary kills %d mismatches %d' % (
        r, len(tasks), nk, out['r%d' % r]['adversary_kills'], mism))
    if r == 1:
        ck = os.path.join(HERE, 'replay_out', 'xreplay_r1_ck.jsonl')
        if os.path.exists(ck):
            own = [json.loads(l) for l in open(ck) if l.strip()]
            same = sum(1 for o in own if adv.get(o['id'], {}).get('kills') == o['kills']
                       and adv.get(o['id'], {}).get('reasons') == o['reasons'])
            nf = sum(o['nfails'] for o in own)
            out['own_partial_replay_r1'] = {'tasks': len(own), 'kills': sum(o['kills'] for o in own),
                                            'identical_to_adversary': same, 'failures': nf}
            print('own partial replay r=1: %d tasks, %d kills, identical to adversary records: %d, failures %d' % (
                len(own), sum(o['kills'] for o in own), same, nf))
            if nf or same != len(own):
                fail('own partial replay differs from adversary records')

json.dump(out, open(os.path.join(HERE, 'cert2_consistency.json'), 'w'), indent=1)
print('CERT2 CONSISTENCY: ALL PASS' if not BAD else 'CERT2 CONSISTENCY: FAIL (%d)' % len(BAD))
sys.exit(0 if not BAD else 1)
