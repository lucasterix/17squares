"""Full 17-square NLPs around M2 with one hypothesis violated (FLOAT; SLSQP with separating-line variables, nlpcore =
own copy of p2-s4-burns-scout/code/burns_nlp.py; every endpoint re-checked by an independent SAT overlap test;
feasible endpoints with L < U - 1e-9 trigger the ALERT rule inside nlpcore.run).
Parts:
  A  frozen: square q frozen at its M2 angle + delta (all else free)
  D  block profile: the four block squares 3, 8, 0, 13 frozen at a common angle b (block rotated rigidly about its
     centroid), all else free, several perturbed starts; compare L(b) with F(b)
  R  relative: one block square rotated against the block (relative angle fixed), all else free
  B  type-violating starts (all angles free)
Writes runs/m2_nlp_<part>.jsonl.  Usage: m2_nlp.py <part> [from to]"""
import sys, json, math, time
import numpy as np
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2/code')
from nlpcore import run, check, U
from m2word import F_chain

ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2'
D2R = math.pi / 180
LM2 = 4.678926432077857
part = sys.argv[1] if len(sys.argv) > 1 else 'A'
sl = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else None
out = open(ME + '/runs/m2_nlp_%s.jsonl' % part, 'a')
t_cpu0 = time.process_time()
B = json.load(open(ME + '/data/basins_all.json'))
X0 = np.array([b for b in B if abs(b['L'] - LM2) < 1e-8][0]['sq'], float)
L0 = LM2
BLOCK = [3, 8, 0, 13]


def pattern(X):
    a = np.degrees(X[:, 2]) % 90
    a = np.where(a > 45, a - 90, a)
    return [round(float(v), 3) for v in a]


def hword_tight(X, L):
    """is the M2 forked chain tight at the endpoint? (block angle of square 3 -> F(b) vs L)"""
    b = X[3, 2] % (math.pi / 2)
    return float(L - F_chain(b)), float(b / D2R)


def record(d):
    out.write(json.dumps(d) + '\n'); out.flush()


def rot_block(X, db):
    X = X.copy()
    c = X[BLOCK, :2].mean(0)
    R = np.array([[math.cos(db), -math.sin(db)], [math.sin(db), math.cos(db)]])
    for q in BLOCK:
        X[q, :2] = c + R @ (X[q, :2] - c)
        X[q, 2] += db
    return X


rng = np.random.default_rng(17)
if part == 'A':
    todo = [(q, dd) for q in (3, 8, 0, 13, 15, 14, 12, 11, 4, 7, 16, 1, 2, 9) for dd in (1.0, -1.0)]
    if sl: todo = todo[sl[0]:sl[1]]
    for (q, dd) in todo:
        X = X0.copy(); X[q, 2] += dd * D2R
        X1, L1, info = run(X, L0 + 0.02, frozen=(q,), tag='frozen %d %+g' % (q, dd))
        ht, bb = hword_tight(X1, L1)
        record(dict(test='frozen', square=q, delta_deg=dd, L=float(L1), L_minus_LM2=float(L1 - LM2), L_minus_U=float(L1 - U),
                    feasible=info['feasible'], gmin=info['gmin'], secs=info['secs'], pattern=pattern(X1), hword_gap=ht, b_deg=bb))
        print('frozen sq %2d %+5.2f: L=%.10f L-LM2=%+.3e L-U=%+.3e feas=%s  L-F(b)=%+.1e b=%.3f (%.0fs)' %
              (q, dd, L1, L1 - LM2, L1 - U, info['feasible'], ht, bb, info['secs']), flush=True)
elif part == 'D':
    todo = [(bd, rep) for bd in (34.0, 35.5, 36.5746, 37.5, 38.5, 39.5, 40.0, 40.5007603, 41.0, 42.0) for rep in range(3)]
    if sl: todo = todo[sl[0]:sl[1]]
    for (bd, rep) in todo:
        db = bd * D2R - X0[3, 2] % (math.pi / 2)
        X = rot_block(X0, db)
        if rep > 0:
            X[:, :2] += rng.normal(0, 0.03, size=(17, 2))
            others = [q for q in range(17) if q not in BLOCK]
            X[others, 2] += rng.normal(0, 0.02, size=len(others))
        X[:, :2] *= 1.02
        X1, L1, info = run(X, L0 * 1.02 + 0.05, frozen=tuple(BLOCK), tag='blockprofile %.4f %d' % (bd, rep), rounds=5)
        ht, bb = hword_tight(X1, L1)
        record(dict(test='blockprofile', b_deg=bd, rep=rep, L=float(L1), F=F_chain(bd * D2R), L_minus_F=float(L1 - F_chain(bd * D2R)),
                    L_minus_U=float(L1 - U), feasible=info['feasible'], gmin=info['gmin'], secs=info['secs'], pattern=pattern(X1),
                    X=X1.tolist()))
        print('block b=%8.4f rep %d: L=%.10f  F(b)=%.10f  L-F=%+.3e L-U=%+.3e feas=%s (%.0fs)' %
              (bd, rep, L1, F_chain(bd * D2R), L1 - F_chain(bd * D2R), L1 - U, info['feasible'], info['secs']), flush=True)
elif part == 'R':
    todo = [(q, dd) for q in (3, 8, 0, 13) for dd in (0.5, -0.5)]
    if sl: todo = todo[sl[0]:sl[1]]
    for (q, dd) in todo:
        ref = 8 if q != 8 else 3
        X = X0.copy(); X[q, 2] += dd * D2R
        X1, L1, info = run(X, L0 + 0.02, rel=((q, ref, X0[q, 2] - X0[ref, 2] + dd * D2R),), tag='rel %d %+g' % (q, dd))
        record(dict(test='relative', square=q, ref=ref, delta_deg=dd, L=float(L1), L_minus_LM2=float(L1 - LM2), L_minus_U=float(L1 - U),
                    feasible=info['feasible'], gmin=info['gmin'], secs=info['secs'], pattern=pattern(X1)))
        print('relative sq %2d (ref %d) %+5.2f: L=%.10f L-LM2=%+.3e feas=%s (%.0fs)' % (q, ref, dd, L1, L1 - LM2, info['feasible'], info['secs']), flush=True)
elif part == 'B':
    starts = []
    X = X0.copy(); X[15, 2] += 20 * D2R; starts.append(('15_rot20', X))           # left-wall feeder tilted
    X = X0.copy(); X[15, 2] += 40 * D2R; starts.append(('15_rot40', X))
    X = X0.copy(); X[12, 2] += 25 * D2R; starts.append(('12_rot25', X))           # floor square of the v-feed tilted
    X = X0.copy(); X[12, 2] = X0[13, 2]; starts.append(('12_blockangle', X))
    X = X0.copy(); X[11, 2] += 25 * D2R; starts.append(('11_rot25', X))           # BR corner square tilted
    X = X0.copy(); X[14, 2] = X0[3, 2]; starts.append(('14_blockangle', X))       # TR corner square joins the block (cf. Burns S16)
    X = X0.copy(); X[14, 2] += 20 * D2R; starts.append(('14_rot20', X))
    X = X0.copy(); X[13, 2] = 0.0; starts.append(('13_axis', X))                  # fork square 13 axis-parallel
    X = X0.copy(); X[13, 2] += 20 * D2R; starts.append(('13_rot20', X))
    X = X0.copy(); X[13, :2] += (0.25, -0.35); starts.append(('13_off', X))       # fork square displaced off 3
    X = X0.copy(); X[4, 2] = X0[3, 2]; starts.append(('4_blockangle', X))         # pocket square 4 joins the block
    X = X0.copy(); X[7, 2] = X0[3, 2]; starts.append(('7_blockangle', X))
    X = X0.copy(); X[7, 2] = 0.0; starts.append(('7_axis', X))
    X = X0.copy(); X[4, 2] = 0.0; starts.append(('4_axis', X))
    X = X0.copy(); X[6, 2] = X0[3, 2]; X[6, :2] += (0.1, 0.05); starts.append(('6_blockangle', X))  # rattler 6 tilted
    if sl: starts = starts[sl[0]:sl[1]]
    for (name, X) in starts:
        for rep in range(2):
            Xs = X.copy()
            if rep == 1:
                Xs[:, :2] += rng.normal(0, 0.02, size=(17, 2)); Xs[:, 2] += rng.normal(0, 0.01, size=17)
            Xs[:, :2] *= 1.03
            X1, L1, info = run(Xs, L0 * 1.03 + 0.1, tag='typeviol %s %d' % (name, rep), rounds=5)
            ht, bb = hword_tight(X1, L1)
            record(dict(test='typeviol', start=name, rep=rep, L=float(L1), L_minus_LM2=float(L1 - LM2), L_minus_U=float(L1 - U),
                        feasible=info['feasible'], gmin=info['gmin'], secs=info['secs'], pattern=pattern(X1), hword_gap=ht, X=X1.tolist()))
            print('start %-15s rep %d: L=%.10f L-LM2=%+.3e L-U=%+.3e feas=%s L-F(b3)=%+.1e pattern=%s (%.0fs)' %
                  (name, rep, L1, L1 - LM2, L1 - U, info['feasible'], ht, sorted(abs(v) for v in pattern(X1) if abs(v) > 1), info['secs']), flush=True)
print('cpu %.1f s' % (time.process_time() - t_cpu0))
