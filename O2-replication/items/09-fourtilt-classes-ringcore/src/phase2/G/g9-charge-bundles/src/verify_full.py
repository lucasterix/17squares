# verify_full.py -- g9: FULL path-B re-check of the class tables of a bundle (every interval of the given classes x every
# quadrant cell), for theorem-level claims (class-vector exclusion).  Independent of path A (S8 path B: FLINT
# rationals, direct rule evaluation; src/pathb_box.box_min), same inputs (bundle JSON + table JSON).
# Checks: (1) path-B static checks (D4 closure, budget, chain, strict cores, coverage); (2) per[I][q] == path B for ALL
# (I, q) with I meeting the classes; (3) re-derived class minima; (4) optional --min17: 17 * min_cell > M for each class.
# Exit 0 = all pass; 3 = failure.  Progress checkpoint: out/verify_full_<label>.json.
import sys, os, json, math, argparse, hashlib, copy, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 's8copy'))
from fractions import Fraction as Fr
from flint import fmpq
from pathb import parse, static_checks, DirectChecker, Q, Bad
from pathb_box import box_min

CL = [(0.0, 5.0), (5.0, 20.0), (20.0, 34.0), (34.0, 45.0)]


def fail(msg, rep=None):
    print(json.dumps(dict(status='FAIL', reason=msg, **(rep or {}))))
    sys.exit(3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--bundle', required=True)
    ap.add_argument('--tables', required=True)
    ap.add_argument('--n', type=int, required=True)
    ap.add_argument('--classes', required=True)
    ap.add_argument('--min17', action='store_true')
    a = ap.parse_args()
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    raw = open(a.bundle, 'rb').read()
    sha = hashlib.sha256(raw).hexdigest()
    cert = json.loads(raw)
    tb = json.load(open(a.tables))
    if tb['bundle_sha256'] != sha:
        fail('table file refers to a different bundle')
    M = int(cert['budget_units'])
    try:
        P = parse(cert)
        c2 = copy.deepcopy(cert)
        c2['minimum_units'] = c2['budget_units']
        static_checks(c2, P)
    except (Bad, KeyError, ValueError) as e:
        fail('static: ' + str(e))
    if P['budget'] != M or int(tb['M']) != M:
        fail('budget mismatch')
    n = a.n
    t = tb['n%d' % n]
    per = {int(k): v for k, v in t['per_interval'].items()}
    ent = cert['entries']
    degs = [(math.degrees(2 * math.atan(float(Fr(e[0])))), math.degrees(2 * math.atan(float(Fr(e[1]))))) for e in ent]
    h = n // 2
    Qc = [(i, j) for j in range(h) for i in range(h)]
    classes = [int(v) for v in a.classes.split(',')]
    Is = sorted({I for kap in classes for I, (d0, d1) in enumerate(degs) if d1 >= CL[kap][0] and d0 <= CL[kap][1]})
    dc = DirectChecker(P)
    E = [fmpq(1, 2) + (Q(cert['L']) - 1) * fmpq(k, n) for k in range(n + 1)]
    Tq = Q(cert['L'])
    half = Tq / 2
    lab = os.path.basename(a.bundle).replace('_bundle.json', '')
    ck = os.path.join(here, 'out', 'verify_full_%s_n%d.json' % (lab, n))
    done = {}
    if os.path.exists(ck):
        prev = json.load(open(ck))
        if prev.get('sha') == sha:
            done = {tuple(map(int, k.split(':'))): v for k, v in prev['values'].items()}
    t0 = time.time()
    cnt = 0
    for I in Is:
        if I not in per:
            fail('interval %d missing in table' % I)
        av, bv, tv, Bv = map(Q, ent[I])
        ca, sa = (1 - av * av) / (1 + av * av), 2 * av / (1 + av * av)
        cb, sb = (1 - bv * bv) / (1 + bv * bv), 2 * bv / (1 + bv * bv)
        r = min(ca + sa, cb + sb) / 2
        for q, (i, j) in enumerate(Qc):
            if (I, q) in done:
                mB = done[(I, q)]
            else:
                x0 = max(E[i], r); x1 = min(E[i + 1], Tq - r); y0 = max(E[j], r); y1 = min(E[j + 1], Tq - r)
                if not (x0 < x1 and y0 < y1):
                    mB = None
                else:
                    mB, info = box_min(dc, tv, Bv, x0 - half, x1 - half, y0 - half, y1 - half)
                    mB = int(mB)
                done[(I, q)] = mB
                cnt += 1
            if mB != per[I][q]:
                fail('path B mismatch at interval %d cell %s: B=%s A=%s' % (I, (i, j), mB, per[I][q]))
        if cnt and cnt % 90 < len(Qc):
            json.dump(dict(sha=sha, values={'%d:%d' % k: v for k, v in done.items()}), open(ck, 'w'))
    json.dump(dict(sha=sha, values={'%d:%d' % k: v for k, v in done.items()}), open(ck, 'w'))
    rep = dict(bundle=os.path.basename(a.bundle), sha=sha, n=n, classes=classes, intervals=len(Is), entries=len(Is) * len(Qc),
               new_pathB=cnt, cpu_s=round(time.process_time(), 1))
    # re-derived class minima (path B values) and optional min17 claim
    for kap in classes:
        Ik = [I for I, (d0, d1) in enumerate(degs) if d1 >= CL[kap][0] and d0 <= CL[kap][1]]
        mins = [min((0 if done[(I, q)] is None else done[(I, q)]) for I in Ik) for q in range(len(Qc))]
        rep['class%d_min17_rel' % kap] = 17 * min(mins) / M
        rep['class%d_min17_minus_M' % kap] = 17 * min(mins) - M
        if a.min17 and not 17 * min(mins) > M:
            fail('min17 claim fails for class %d' % kap, rep)
    rep['status'] = 'PASS'
    print(json.dumps(rep))
    sys.exit(0)


if __name__ == '__main__':
    main()
