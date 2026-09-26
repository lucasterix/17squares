# verify.py -- g9: independent verification of a bundle + its exact tables (separate checker).
#   1. PATH B static checks (S8 pathb.parse/static_checks, unmodified): D4 closure of sites and rule orbits,
#      budget = declared, chain contiguous, strict cores (half-angle subtraction formula), coverage.
#      (pathb's last check '17*minimum_units > budget' belongs to universal certificates; we set
#       minimum_units := budget for this call, i.e. the check is vacuous here -- documented.)
#   2. PATH B per-cell minima (pathb_box.box_min: FLINT rationals, direct rule evaluation, event sweep) on a
#      sample of (interval, quadrant cell) pairs, compared with the PATH A values stored in the table file.
#   3. Own re-assembly of class / unsigned / orientation-unknown tables from the per-interval data (different
#      code from tables.assemble: explicit D4 cell maps) and comparison with the stored tables.
#   4. E1 control (exact integer sums) if T >= T_U.
# Exit 0 = all pass; 3 = a check failed.
import sys, os, json, math, argparse, random, hashlib, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 's8copy'))
from fractions import Fraction as Fr
from flint import fmpq
from pathb import parse, static_checks, DirectChecker, Q, Bad
from pathb_box import box_min
from stats import e1_poses, pose_cells

TU = Fr(4675530093604551, 10 ** 15)
CL = [(0.0, 5.0), (5.0, 20.0), (20.0, 34.0), (34.0, 45.0)]


def fail(msg):
    print(json.dumps(dict(status='FAIL', reason=msg)))
    sys.exit(3)


def interval_degs(ent):
    out = []
    for e in ent:
        a, b = Fr(e[0]), Fr(e[1])
        out.append((math.degrees(2 * math.atan(float(a))), math.degrees(2 * math.atan(float(b)))))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--bundle', required=True)
    ap.add_argument('--tables', required=True)
    ap.add_argument('--n', type=int, required=True)
    ap.add_argument('--nsample', type=int, default=12)
    ap.add_argument('--seed', type=int, default=7)
    ap.add_argument('--skip_b', action='store_true')
    a = ap.parse_args()
    raw = open(a.bundle, 'rb').read()
    sha = hashlib.sha256(raw).hexdigest()
    cert = json.loads(raw)
    tb = json.load(open(a.tables))
    if tb['bundle_sha256'] != sha:
        fail('table file refers to a different bundle')
    n = a.n
    T = Fr(cert['L'])
    M = int(cert['budget_units'])
    rep = dict(bundle=os.path.basename(a.bundle), sha=sha, n=n)
    # 1. static checks (path B)
    try:
        P = parse(cert)
        c2 = copy.deepcopy(cert)
        c2['minimum_units'] = c2['budget_units']
        static_checks(c2, P)
    except (Bad, KeyError, ValueError) as e:
        fail('static: ' + str(e))
    if P['budget'] != M or int(tb['M']) != M:
        fail('budget mismatch')
    rep['static'] = 'pass'
    t = tb['n%d' % n]
    per = {int(k): v for k, v in t['per_interval'].items()}
    ent = cert['entries']
    degs = interval_degs(ent)
    h = n // 2
    Qc = [(i, j) for j in range(h) for i in range(h)]
    # 3. own re-assembly
    computed = t.get('classes_computed', [0, 1, 2, 3])

    def rep_cell(i, j):          # quadrant representative via explicit rotation list
        for (x, y) in [(i, j), (j, n - 1 - i), (n - 1 - i, n - 1 - j), (n - 1 - j, i)]:
            if x < h and y < h:
                return (x, y)
        fail('no quadrant rep')
    for kap, (lo, hi) in enumerate(CL):
        Is = [I for I, (d0, d1) in enumerate(degs) if d1 >= lo and d0 <= hi]
        for j in range(n):
            for i in range(n):
                q = Qc.index(rep_cell(i, j))
                if kap in computed:
                    vals = [per[I][q] for I in Is if per[I][q] is not None]
                    want = min(vals) if vals else None
                else:
                    want = 0
                if t['cls'][kap][j * n + i] != want:
                    fail('class table mismatch k=%d cell %d,%d' % (kap, i, j))
                wu = [t['cls'][kap][j * n + i], t['cls'][kap][i * n + j]]
                wu = [v for v in wu if v is not None]
                if t['uns'][kap][j * n + i] != (min(wu) if wu else None):
                    fail('unsigned table mismatch')
    for k in range(n * n):
        vv = [t['uns'][kap][k] for kap in range(4) if t['uns'][kap][k] is not None]
        if t['all'][k] != (min(vv) if vv else None):
            fail('all table mismatch')
    rep['reassembly'] = 'pass'
    # 2. path B on a sample: binding (argmin) entries of the class tables + random entries
    samp = set()
    for kap in computed:
        lo, hi = CL[kap]
        Is = [I for I, (d0, d1) in enumerate(degs) if d1 >= lo and d0 <= hi]
        for q in range(len(Qc)):
            vals = [(per[I][q], I) for I in Is if per[I][q] is not None]
            if vals:
                samp.add((min(vals)[1], q))
    rnd = random.Random(a.seed)
    samp = sorted(samp)
    rnd.shuffle(samp)
    samp = samp[:a.nsample]
    allI = sorted(per)
    for _ in range(max(2, a.nsample // 3)):
        samp.append((rnd.choice(allI), rnd.randrange(len(Qc))))
    if not a.skip_b:
        dc = DirectChecker(P)
        E = [fmpq(1, 2) + (Q(cert['L']) - 1) * fmpq(k, n) for k in range(n + 1)]
        Tq = Q(cert['L'])
        agree = 0
        for (I, q) in samp:
            i, j = Qc[q]
            av, bv, tv, Bv = map(Q, ent[I])
            ca, sa = (1 - av * av) / (1 + av * av), 2 * av / (1 + av * av)
            cb, sb = (1 - bv * bv) / (1 + bv * bv), 2 * bv / (1 + bv * bv)
            r = min(ca + sa, cb + sb) / 2
            x0 = max(E[i], r); x1 = min(E[i + 1], Tq - r); y0 = max(E[j], r); y1 = min(E[j + 1], Tq - r)
            if not (x0 < x1 and y0 < y1):
                mB = None
            else:
                half = Tq / 2
                mB, info = box_min(dc, tv, Bv, x0 - half, x1 - half, y0 - half, y1 - half)
            if mB != per[I][q]:
                fail('path B mismatch at interval %d cell %s: B=%s A=%s' % (I, (i, j), mB, per[I][q]))
            agree += 1
        rep['pathB'] = '%d/%d agree' % (agree, len(samp))
        rep['pathB_sample'] = [[I, list(Qc[q])] for I, q in samp]
    # 4. E1 control
    if T >= TU:
        e1, U = e1_poses()
        cc = pose_cells(e1, U, T, n)
        s_signed = sum(int(t['cls'][c][k]) for k, c in cc)
        s_all = sum(int(t['all'][k]) for k, c in cc)
        rep['E1'] = dict(sum_signed=s_signed, sum_all=s_all, M=M, ok=bool(s_signed <= M and s_all <= M))
        if not rep['E1']['ok']:
            fail('E1 tuple killed -- tables or bundle invalid')
    rep['status'] = 'PASS'
    print(json.dumps(rep))
    sys.exit(0)


if __name__ == '__main__':
    main()
