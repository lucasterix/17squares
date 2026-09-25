"""Non-author duplicate-rule test (snredock-codecheck).  Float discovery-level test of the COUNTING rule only.

Replay: python own_duplicate_v1.py   (from this directory; one node call, < 1 CPU-s)
Builds, through the engine's own 'expand' mode, several parameter vectors that describe the SAME 17 squares:
  B: every group re-parametrized (phi + j pi/2, r - j mod 4, same reflection bit), random j per group;
  C: singleton groups toggled between f = 0 and f = 1 with phi' = phi + 2 theta_i (same square);
  D: the container reflection x -> L - x of A (applied to the poses);
  E: two axis-aligned singleton groups exchanged (same set of squares, different labels);
and one genuinely different state F (group 2 shifted by 0.01).  Checks sn_classify_v1.same_packing (label-free, 8
container symmetries) gives 'same' for B..E and 'different' for F, and same_start flags B and C (label-wise) as
duplicate starts.  Also checks the controller's stratum_counts/gate counting on a synthetic event list: each
preregistered start counts at most once, duplicate_start successes are excluded, packing duplicates are counted
as successes but not as distinct.
Writes own_duplicate_v1.json.
"""
import json
import math
import os
import random
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SN = os.path.join(os.path.dirname(HERE), 'snredock')
sys.path.insert(0, SN)
import sn_classify_v1 as C  # noqa: E402

PIECES_SHA = '5680533e18131de46699247736d1cd36b7b7a621f41bb2c288f4756ac7bec212'
L = '4.675599'


def main():
    pieces = json.load(open(os.path.join(SN, 'pieces_E1V_v1.json')))
    G = len(pieces['groups'])
    rng = random.Random(7)
    pA, dA = [], []
    for q in range(G):
        pA += [rng.uniform(0.6, 4.0), rng.uniform(0.6, 4.0), rng.uniform(0, math.pi / 2)]
        dA.append(rng.randrange(8))
    # B: (phi + j pi/2, r - j)
    pB, dB = list(pA), []
    for q in range(G):
        j = rng.randrange(1, 4)
        pB[3 * q + 2] = pA[3 * q + 2] + j * math.pi / 2
        dB.append(((dA[q] & 3) - j) % 4 | (dA[q] & 4))
    # C: singletons toggled
    pC, dC = list(pA), list(dA)
    for q, g in enumerate(pieces['groups']):
        if len(g['members']) == 1:
            th = float(g['squares'][0]['theta_f'])
            f = (dA[q] >> 2) & 1
            # A: theta' = phi + s th; toggled: theta' = phi' - s th  => phi' = phi + 2 s th
            s = -1 if f else 1
            pC[3 * q + 2] = pA[3 * q + 2] + 2 * s * th
            dC[q] = dA[q] ^ 4
    # F: group 2 shifted
    pF = list(pA)
    pF[3 * 2] += 0.01
    spec = {'pieces': 'pieces_E1V_v1.json', 'pieces_sha256': PIECES_SHA, 'L': L,
            'cases': [{'p': [repr(v) for v in p], 'd': d} for p, d in ((pA, dA), (pB, dB), (pC, dC), (pF, dA))]}
    os.makedirs(os.path.join(HERE, 'work'), exist_ok=True)
    sp, op = os.path.join(HERE, 'work', 'dup_spec.json'), os.path.join(HERE, 'work', 'dup_out.json')
    with open(sp, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(spec, f)
    subprocess.run(['node', os.path.join(SN, 'sn_redock_v1.js'), 'expand', sp, op], check=True)
    res = json.load(open(op))['results']
    A, B, Cc, F = ([(float(x), float(y), float(t)) for x, y, t in r['expanded']] for r in res)
    Lf = float(L)
    D = [(Lf - x, y, -t) for (x, y, t) in A]
    singles = [g['members'][0] for g in pieces['groups'] if len(g['members']) == 1]
    E = list(A)
    i1, i2 = singles[0], singles[1]
    E[i1], E[i2] = A[i2], A[i1]
    th1 = [float(g['squares'][0]['theta_f']) for g in pieces['groups'] if g['members'] == [i1]][0]
    th2 = [float(g['squares'][0]['theta_f']) for g in pieces['groups'] if g['members'] == [i2]][0]
    out = {'singleton_labels': singles, 'singleton_thetas': [th1, th2],
           'B_same': C.same_packing(B, Lf, A, Lf), 'C_same': C.same_packing(Cc, Lf, A, Lf), 'D_same': C.same_packing(D, Lf, A, Lf),
           'E_same': C.same_packing(E, Lf, A, Lf), 'F_same': C.same_packing(F, Lf, A, Lf),
           'B_same_start': C.same_start(B, A), 'C_same_start': C.same_start(Cc, A), 'F_same_start': C.same_start(F, A)}
    ok = (out['B_same'][0] == 'same' and out['C_same'][0] == 'same' and out['D_same'][0] == 'same' and out['E_same'][0] == 'same'
          and out['F_same'][0] == 'different' and out['B_same_start'] and out['C_same_start'] and not out['F_same_start'])
    # counting rule of the controller on synthetic events (import without running anything)
    import pilot_controller_v1 as P  # noqa: E402  (module import only; its main() is not called)
    starts = [{'id': f'P1-{i:03d}', 'arm': 'P1', 'stratum': 'P1'} for i in range(5)]
    ev = [{'stage': 's', 'event': 'start_begin', 'id': s['id']} for s in starts]
    ev += [{'stage': 's', 'event': 'start_end', 'id': 'P1-000', 'outcome': 'SUCCESS', 'duplicate_of': None, 'duplicate_start_of': None},
           {'stage': 's', 'event': 'start_end', 'id': 'P1-001', 'outcome': 'SUCCESS', 'duplicate_of': {'of': 'P1-000'}, 'duplicate_start_of': None},
           {'stage': 's', 'event': 'start_end', 'id': 'P1-002', 'outcome': 'SUCCESS', 'duplicate_of': {'of': 'P1-000'}, 'duplicate_start_of': 'P1-000'},
           {'stage': 's', 'event': 'start_end', 'id': 'P1-003', 'outcome': 'FAILURE'},
           {'stage': 's', 'event': 'start_end', 'id': 'P1-000', 'outcome': 'SUCCESS', 'duplicate_of': None, 'duplicate_start_of': None}]
    cnt = P.stratum_counts(ev, 's', starts, [])
    out['counts_synthetic'] = cnt
    out['gate_synthetic_thr2'] = P.gate(cnt, {'P1': 2})
    out['gate_synthetic_thr3'] = P.gate(cnt, {'P1': 3})
    c = cnt['P1']
    ok &= (c['success'] == 2 and c['success_distinct'] == 1 and c['success_packing_duplicate'] == 1 and c['duplicate_start'] == 1
           and c['failure'] == 1 and c['unrun'] == 1 and c['interrupted'] == 1 and out['gate_synthetic_thr2']['P1'] == 'PASS'
           and out['gate_synthetic_thr3']['P1'] == 'INCOMPLETE')
    out['PASS'] = ok
    with open(os.path.join(HERE, 'own_duplicate_v1.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, indent=1)
        f.write('\n')
    print(json.dumps(out))
    return 0 if ok else 1


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('never run with -O')
    sys.exit(main())
