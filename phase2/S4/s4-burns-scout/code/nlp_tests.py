"""Deliverable (2), full 17-square NLPs from Burns with one hypothesis violated (FLOAT).
(A) frozen relative rotation: square q (block or frame) frozen at its Burns angle + delta, all else free
    (angles of the other 16 squares, all centres, L); compare L_full(delta) with the relaxation bound.
(B) type-violation starts (all angles free): the square carrying a structural hypothesis is displaced so that
    the link is broken, then SLSQP; endpoints classified (L, angle pattern).
Writes runs/nlp_<part>.jsonl (one JSON line per run)."""
import sys, json, math, time
import numpy as np
sys.path.insert(0, '.')
from burns_nlp import burns_state, run, check, U, LB

D2R = math.pi/180
part = sys.argv[1] if len(sys.argv) > 1 else 'A'
out = open('../runs/nlp_%s.jsonl' % part, 'a')
t_cpu0 = time.process_time()
X0, L0 = burns_state()


def pattern(X):
    a = np.degrees(X[:, 2]) % 90
    return [round(float(v), 3) for v in a]


def record(d):
    out.write(json.dumps(d) + '\n'); out.flush()


if part == 'A':
    todo = [(q, dd) for q in (14, 10, 11, 1, 4) for dd in (1.0, -1.0, 3.0, -3.0)]
    todo += [(q, dd) for q in (16, 9, 13) for dd in (2.0, -2.0)] + [(q, 2.0) for q in (3, 6, 8)]
    if len(sys.argv) > 2:
        todo = todo[int(sys.argv[2]):int(sys.argv[3])]
    for (q, dd) in todo:
        X = X0.copy(); X[q, 2] += dd*D2R
        # small push-apart of the rotated square to regain feasibility: start at slightly larger L
        X1, L1, info = run(X, L0 + 0.02, frozen=(q,), tag='frozen %d %+g' % (q, dd))
        d = dict(test='frozen', square=q, delta_deg=dd, L=float(L1), L_minus_LB=float(L1 - LB),
                 L_minus_U=float(L1 - U), feasible=info['feasible'], gmin=info['gmin'], cont=info['cont'],
                 secs=info['secs'], pattern=pattern(X1))
        record(d)
        print("frozen sq %2d %+5.2f deg: L=%.10f  L-LB=%+.3e  L-U=%+.3e feasible=%s (%.0fs)" %
              (q, dd, L1, L1 - LB, L1 - U, info['feasible'], info['secs']), flush=True)
elif part == 'C':
    # relative rotation of one block square against the rest of the block (reference square ref), all else free
    todo = [(q, dd) for q in (14, 10, 11) for dd in (0.5, -0.5, 1.5, -1.5)]
    for (q, dd) in todo:
        ref = 4 if q != 4 else 1
        X = X0.copy(); X[q, 2] += dd*D2R
        X1, L1, info = run(X, L0 + 0.02, rel=((q, ref, X0[q, 2] - X0[ref, 2] + dd*D2R),), tag='rel %d %+g' % (q, dd))
        d = dict(test='relative', square=q, ref=ref, delta_deg=dd, L=float(L1), L_minus_LB=float(L1 - LB),
                 L_minus_U=float(L1 - U), feasible=info['feasible'], gmin=info['gmin'], cont=info['cont'],
                 secs=info['secs'], pattern=pattern(X1))
        record(d)
        print("relative sq %2d (ref %d) %+5.2f deg: L=%.10f  L-LB=%+.3e  L-U=%+.3e feasible=%s (%.0fs)" %
              (q, ref, dd, L1, L1 - LB, L1 - U, info['feasible'], info['secs']), flush=True)
elif part == 'B':
    rng = np.random.default_rng(7)
    starts = []
    # strut 9 broken: 9 pushed down/left so that it no longer supports 4 at the right wall
    X = X0.copy(); X[9, 0] -= 0.35; X[9, 1] -= 0.3; starts.append(('strut9_off', X))
    X = X0.copy(); X[9, 2] += 25*D2R; starts.append(('strut9_rot25', X))
    X = X0.copy(); X[9, 2] = X0[4, 2]; starts.append(('strut9_blockangle', X))
    # 10 not stacked on 4: 10 shifted along u off 4 (onto 11's far side) / lifted
    X = X0.copy(); X[10, 0] -= 0.35; X[10, 1] += 0.25; starts.append(('10_off4', X))
    X = X0.copy(); X[10, 2] = 0.0; starts.append(('10_axis', X))
    # 10 not below the top row: 10 pushed up into the gap between 16 and 0, 16 slid left
    X = X0.copy(); X[10, 1] += 0.45; X[16, 0] -= 0.5; X[15, 0] += 0.0; starts.append(('10_intotop', X))
    X = X0.copy(); X[16, 0] -= 0.7; X[10, 1] += 0.3; starts.append(('10_intotop2', X))
    # common block angle broken for the chain squares: 14 / 1 axis-parallel
    X = X0.copy(); X[14, 2] = 0.0; starts.append(('14_axis', X))
    X = X0.copy(); X[1, 2] = 0.0; starts.append(('1_axis', X))
    X = X0.copy(); X[11, 2] = 0.0; starts.append(('11_axis', X))
    # frame squares at the block angle
    X = X0.copy(); X[16, 2] = X0[4, 2]; starts.append(('16_blockangle', X))
    X = X0.copy(); X[3, 2] = X0[4, 2]; starts.append(('3_blockangle', X))
    if len(sys.argv) > 2:
        starts = starts[int(sys.argv[2]):int(sys.argv[3])]
    for (name, X) in starts:
        for rep in range(1):
            Xs = X.copy()
            if rep == 1:
                Xs[:, :2] += rng.normal(0, 0.02, size=(17, 2)); Xs[:, 2] += rng.normal(0, 0.01, size=17)
            X1, L1, info = run(Xs, L0 + 0.08, tag='typeviol %s %d' % (name, rep), rounds=5)
            d = dict(test='typeviol', start=name, rep=rep, L=float(L1), L_minus_LB=float(L1 - LB),
                     L_minus_U=float(L1 - U), feasible=info['feasible'], gmin=info['gmin'], cont=info['cont'],
                     secs=info['secs'], pattern=pattern(X1), X=X1.tolist())
            record(d)
            print("start %-18s rep %d: L=%.10f  L-LB=%+.3e  L-U=%+.3e feasible=%s pattern=%s (%.0fs)" %
                  (name, rep, L1, L1 - LB, L1 - U, info['feasible'], pattern(X1), info['secs']), flush=True)
print("cpu %.1f s" % (time.process_time() - t_cpu0))
