"""Task 1 (sets): compare the independent enumeration (adv_patterns, no pruning) with the
producer's generators, pattern by pattern (with capacities) and case by case (pair vectors).
The PRODUCER code is imported here ONLY for the comparison, from a replay copy of the committed
files (argument: path of that copy); adv_patterns itself imports no producer code.
Levels: F1 m = 6, 7, 8 (certify_shave.patterns = monotone-pruned generator, certify_refined.patterns
= plain generator) and F13 m = 8; F1 m = 6 without pin filter against certify_m6.patterns and the
stored list certificate_m6_F1.json.
Usage: python adv_compare_sets.py REPLAY_DIR
"""
import sys, json, time
from pathlib import Path
import adv_kernel as AK
import adv_patterns as AP

sys.path.insert(0, sys.argv[1])
import certify_m5 as C          # noqa: E402  (producer, replay copy)
import certify_m6 as E          # noqa: E402
import certify_refined as RR    # noqa: E402
import certify_shave as SH      # noqa: E402


def norm(P1, P2, P3, ex):
    return (tuple(P1), tuple(P2), tuple(P3), tuple(sorted(tuple(J) for J in ex)))


def producer_map(pats):
    out = {}
    for p in pats:
        k = norm(p['P1'], p['P2'], p['P3'], p['extras'])
        assert k not in out
        out[k] = tuple(p['caps'])
    return out


def mine_map(res):
    return {norm(*k[:3], k[3]): tuple(v) for k, v in res['patterns'].items()}


def compare(label, mp, pm, nA):
    ok = set(mp) == set(pm) and all(mp[k] == pm[k] for k in mp)
    nc_m = sum(len(AP.pair_vectors(list(c), nA)) for c in mp.values())
    nc_p = sum(len(RR.pair_avecs(list(c), nA)) for c in pm.values())
    case_ok = all(sorted(AP.pair_vectors(list(mp[k]), nA)) == sorted(RR.pair_avecs(list(pm[k]), nA)) for k in mp if k in pm)
    print('%-44s mine %6d producer %6d  only-mine %d only-producer %d  caps-equal %s  cases %d/%d equal %s'
          % (label, len(mp), len(pm), len(set(mp) - set(pm)), len(set(pm) - set(mp)),
             all(mp[k] == pm[k] for k in set(mp) & set(pm)), nc_m, nc_p, case_ok), flush=True)
    return ok and case_ok


if __name__ == '__main__':
    allok = True
    for row, ms in (('F1', (6, 7, 8)), ('F13', (8,))):
        t0 = time.time()
        Kp = E.row_constants(row)
        Km = AK.row_constants(row)
        for m in ms:
            mine = mine_map(AP.enumerate_cases(Km, m, use_pin=True, keep=False, mode='len4'))
            sh, _ = SH.patterns(Kp, m)
            allok &= compare('%s m=%d vs certify_shave.patterns (pruned)' % (row, m), mine, producer_map(sh), 17 - m)
            rr, _ = RR.patterns(Kp, m)
            allok &= compare('%s m=%d vs certify_refined.patterns' % (row, m), mine, producer_map(rr), 17 - m)
            geo = mine_map(AP.enumerate_cases(Km, m, use_pin=True, keep=False, mode='geo'))
            sub = all(k in mine and geo[k] == mine[k] for k in geo)
            print('%-44s geo patterns %d, subset of len4 with equal caps: %s' % ('%s m=%d' % (row, m), len(geo), sub))
            allok &= sub
        if row == 'F1':
            mine6 = mine_map(AP.enumerate_cases(Km, 6, use_pin=False, keep=False, mode='len4'))
            allok &= compare('F1 m=6 nopin vs certify_m6.patterns', mine6, producer_map(E.patterns(Kp, 6)), 11)
            d = json.loads((AK.PRODUCER / 'certificate_m6_F1.json').read_text(encoding='utf-8'))[0]
            stored = {}
            for c in d['cases_detail']:
                idx = lambda J: tuple(C.NAMES.index(n) for n in J)
                stored[norm(idx(c['P1']), idx(c['P2']), idx(c['P3']), [idx(J) for J in c['extras']])] = tuple(c['caps'])
            allok &= compare('F1 m=6 nopin vs certificate_m6_F1.json', mine6, stored, 11)
        print('  (%s: %ds)' % (row, time.time() - t0))
    print('SETS', 'OK' if allok else 'MISMATCH')
