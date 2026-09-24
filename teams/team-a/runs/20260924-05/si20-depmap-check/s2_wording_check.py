#!/usr/bin/env python3
"""si20-depmap-check: exact check of the S2-wording facts used in DEPMAP.md section 5.

Independent re-implementation (Fraction arithmetic, no producer code imported) of
  S1 (MASTER_LEMMAS Lemma 3): max(|dx|+|dy|/64, |dy|+|dx|/64) >= 1 for two A centres;
  S2 (ORBIT20 sec. 3 Lemma S2, CANDIDATE): one of 12 options >= K = (1+W)/2 with
      W = w(1 - eps^2/2) - |c-a| eps at a point tilt m (c=(1-m^2)/(1+m^2), a=2m/(1+m^2), w=c+a),
      u = (c, sigma a), v = (-sigma a, c)  (convention of the producer's tilt(); stated, not imported).
Evaluated at the two exact relaxation points
  S2-NEEDED    = c14-orbit20-2/out/exact_x0102mm_wlaa.json
  PT0101x0202  = c14-orbit20-2/out/exact_0101-0202_pp_m1-128.json
Only 'cores' (A-square centres = core centres), 'T', 'm', 'signs', 'aa_pairs' are read.
Replay (worktree root): /opt/homebrew/bin/python3 teams/team-a/runs/20260924-05/si20-depmap-check/s2_wording_check.py
"""
import json, os, sys
from fractions import Fraction as F

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', '..'))
P = os.path.join(ROOT, 'teams/team-a/runs/20260923-04/c14-orbit20-2/out')
EPS = F(1, 64)


def s1_slack(c1, c2):
    dx, dy = abs(c1[0] - c2[0]), abs(c1[1] - c2[1])
    return max(dx + dy * EPS, dy + dx * EPS) - 1


def s2_slack(m, sg, z, C):
    c = (1 - m * m) / (1 + m * m)
    a = 2 * m / (1 + m * m)
    W = (c + a) * (1 - EPS * EPS / 2) - abs(c - a) * EPS
    K = (1 + W) / 2
    dx, dy = C[0] - z[0], C[1] - z[1]
    u, v = (c, sg * a), (-sg * a, c)
    opts = [abs(u[0] * dx + u[1] * dy), abs(v[0] * dx + v[1] * dy),
            abs(dx) + abs(dy) * EPS, abs(dy) + abs(dx) * EPS]
    return max(opts) - K


def load(fn):
    d = json.load(open(os.path.join(P, fn)))
    cores = {k: (F(v[0]), F(v[1])) for k, v in d['cores'].items()}
    T = [(F(t[0]), F(t[1])) for t in d['T']]
    return d, cores, T


def main():
    out = {}
    ok = True
    # ---- S2-NEEDED
    d, cores, T = load('exact_x0102mm_wlaa.json')
    assert d['cells'] == ['0101', '0102'] and d['signs'] == [-1, -1] and d['m'] == ['2/5', '2/5']
    assert len(cores) == 14
    keys = sorted(cores)
    listed = set(d['aa_pairs'])
    viol = {}
    listed_min = None
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            sl = s1_slack(cores[a], cores[b])
            if f'{a}:{b}' in listed:
                listed_min = sl if listed_min is None else min(listed_min, sl)
            elif sl < 0:
                viol[f'{a}:{b}'] = sl
    print('S2-NEEDED: 91 core pairs; listed aa pairs', len(listed), 'min S1 slack on listed =', float(listed_min))
    for k in sorted(viol, key=lambda k: viol[k]):
        print('  S1 violated on unlisted pair', k, 'slack', f'{float(viol[k]):.6g}')
    expect = {'00:01', '02:03', '21:31', '23:33', '32:33', '30:31'}
    c1 = set(viol) == expect and listed_min >= 0
    print('  violated set == DEPMAP six pairs and listed pairs satisfied:', c1)
    ok &= c1
    # S2 at S2-NEEDED
    ms = [F(x) for x in d['m']]
    s2v = {}
    for i in range(2):
        for k in keys:
            sl = s2_slack(ms[i], d['signs'][i], T[i], cores[k])
            if sl < 0:
                s2v[f'ta:{i}:{k}'] = sl
    print('  S2 (all 12 options) violated at:', {k: f'{float(v):.4g}' for k, v in sorted(s2v.items())})
    c2 = 'ta:1:12' in s2v
    print('  ta:1:12 violated (DEPMAP W1 "excluded by S2 (ta:1:12)"):', c2)
    ok &= c2
    out['S2-NEEDED'] = {'s1_violations': {k: str(v) for k, v in viol.items()},
                        's2_violations': {k: str(v) for k, v in s2v.items()}}
    # ---- PT0101x0202
    d, cores, T = load('exact_0101-0202_pp_m1-128.json')
    assert d['cells'] == ['0101', '0202'] and d['signs'] == [1, 1] and d['m'] == ['1/128', '1/128']
    keys = sorted(cores)
    m1 = min(s1_slack(cores[a], cores[b]) for i, a in enumerate(keys) for b in keys[i + 1:])
    ms = [F(x) for x in d['m']]
    m2 = min(s2_slack(ms[i], d['signs'][i], T[i], cores[k]) for i in range(2) for k in keys)
    npairs = len(keys) * (len(keys) - 1) // 2
    print(f'PT0101x0202: min S1 slack over {npairs} core pairs = {float(m1):.6g}; '
          f'min S2 slack over {2 * len(keys)} T-core pairs = {float(m2):.6g}')
    c3 = m1 >= 0 and m2 >= 0 and npairs == 91
    print('  S1 on all 91 and S2 on all 28 hold (DEPMAP W5):', c3)
    ok &= c3
    out['PT0101x0202'] = {'min_s1': str(m1), 'min_s2': str(m2)}
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 's2_wording_check.json'), 'w'),
              indent=1, sort_keys=True)
    print('S2 WORDING CHECK', 'PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
