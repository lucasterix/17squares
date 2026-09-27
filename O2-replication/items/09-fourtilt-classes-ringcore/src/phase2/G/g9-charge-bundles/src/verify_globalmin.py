# verify_globalmin.py -- g9: path-B re-check of the per-interval GLOBAL minima of a bundle's charge (all 2048 intervals),
# independent of path A.  For each interval I: path B (S8 pathb + pathb_box.box_min, FLINT rationals) computes the exact
# minimum over the quadrant region [r_I, T/2]^2 (= union of the lower-left quadrant cells cap envelope; by C4 invariance
# of the D4-closed bundle this is the minimum over the whole container) and compares it with path A's
# min_q per_interval[I][q].  Reports the global minimum over all intervals (= min of the orientation-unknown table u_*).
# Exit 0 = all agree (and, with --need X, global min >= X); 3 = failure.  Checkpoint: out/verify_gmin_<label>.json.
import sys, os, json, math, argparse, hashlib, copy, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 's8copy'))
from fractions import Fraction as Fr
from pathb import parse, static_checks, DirectChecker, Q, Bad
from pathb_box import box_min


def fail(msg, rep=None):
    print(json.dumps(dict(status='FAIL', reason=msg, **(rep or {}))))
    sys.exit(3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--bundle', required=True)
    ap.add_argument('--tables', required=True)
    ap.add_argument('--n', type=int, default=6)
    ap.add_argument('--need', type=int, default=None, help='required lower bound for the global minimum (integer units)')
    ap.add_argument('--classes', default=None, help='restrict to intervals meeting these classes (e.g. 3); default: all')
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
    per = {int(k): v for k, v in tb['n%d' % a.n]['per_interval'].items()}
    ent = cert['entries']
    CL = [(0.0, 5.0), (5.0, 20.0), (20.0, 34.0), (34.0, 45.0)]
    if a.classes is None:
        Is = list(range(len(ent)))
    else:
        degs = [(math.degrees(2 * math.atan(float(Fr(e[0])))), math.degrees(2 * math.atan(float(Fr(e[1]))))) for e in ent]
        ks = [int(v) for v in a.classes.split(',')]
        Is = sorted({I for k in ks for I, (d0, d1) in enumerate(degs) if d1 >= CL[k][0] and d0 <= CL[k][1]})
    missing = [I for I in Is if I not in per]
    if missing:
        fail('table misses %d required intervals' % len(missing))
    dc = DirectChecker(P)
    Tq = Q(cert['L'])
    half = Tq / 2
    lab = os.path.basename(a.bundle).replace('_bundle.json', '')
    ck = os.path.join(here, 'out', 'verify_gmin_%s.json' % lab)
    done = {}
    if os.path.exists(ck):
        prev = json.load(open(ck))
        if prev.get('sha') == sha:
            done = {int(k): v for k, v in prev['values'].items()}
    gmin = None
    for I in Is:
        if I in done:
            mB = done[I]
        else:
            av, bv, tv, Bv = map(Q, ent[I])
            ca, sa = (1 - av * av) / (1 + av * av), 2 * av / (1 + av * av)
            cb, sb = (1 - bv * bv) / (1 + bv * bv), 2 * bv / (1 + bv * bv)
            r = min(ca + sa, cb + sb) / 2
            if not r < half:
                fail('empty quadrant region at interval %d' % I)
            mB, info = box_min(dc, tv, Bv, r - half, Tq / 2 - half, r - half, Tq / 2 - half)
            mB = int(mB)
            done[I] = mB
            if len(done) % 64 == 63:
                json.dump(dict(sha=sha, values={str(k): v for k, v in done.items()}), open(ck, 'w'))
        vals = [v for v in per[I] if v is not None]
        if not vals or min(vals) != mB:
            fail('path B quadrant minimum %s != path A min over quadrant cells %s at interval %d' % (mB, min(vals) if vals else None, I))
        gmin = mB if gmin is None else min(gmin, mB)
    json.dump(dict(sha=sha, values={str(k): v for k, v in done.items()}), open(ck, 'w'))
    rep = dict(bundle=os.path.basename(a.bundle), sha=sha, intervals=len(Is), classes=a.classes, global_min=gmin, M=M,
               min17_minus_M=17 * gmin - M,
               global_min_rel=gmin / M, cpu_s=round(time.process_time(), 1))
    if a.need is not None:
        rep['need'] = a.need
        if not gmin >= a.need:
            fail('global minimum below the required bound', rep)
    rep['status'] = 'PASS'
    print(json.dumps(rep))
    sys.exit(0)


if __name__ == '__main__':
    main()
