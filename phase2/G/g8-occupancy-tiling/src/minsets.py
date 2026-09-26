# minsets.py -- g8: EXACT search for all minimal infeasible tile sets inside W x H windows (both
# orientations), using tileprove.Prover (exact B&B).  Sets are normalised under translation + D4.
# Output JSON: minimal infeasible sets with certificate sizes, the undecided sets (treated as feasible,
# which is the sound direction), feasible counts per size.
import sys, json, time
from fractions import Fraction as Fr
from tileprove import Prover, encode
from feas_float import maxmin

def exact_witness(T, h, P):
    """round float points to dyadic rationals (2^-40) clamped into the closed tiles; exact check."""
    hn, hd = h.numerator, h.denominator
    Q = []
    for (a, b), (x, y) in zip(T, P):
        fx = Fr(round(float(x) * 2 ** 40), 2 ** 40); fy = Fr(round(float(y) * 2 ** 40), 2 ** 40)
        fx = min(max(fx, Fr(a)), Fr(a + 1)); fy = min(max(fy, Fr(b)), Fr(b + 1))
        Q.append((fx, fy))
    for i in range(len(Q)):
        for j in range(i + 1, len(Q)):
            d2 = (Q[i][0] - Q[j][0]) ** 2 + (Q[i][1] - Q[j][1]) ** 2
            if d2 * hn * hn < hd * hd:      # |q_i - q_j| < 1/h
                return None
    return Q

def decide(T, h, maxn):
    rho = float(1 / h)
    for starts in (6, 24):
        t, P = maxmin(list(T), starts=starts)
        if P is not None and t >= rho * (1 + 1e-9):
            Q = exact_witness(list(T), h, P)
            if Q is not None:
                return 'feasible', [[str(x), str(y)] for x, y in Q], 0, t
    Pv = Prover(list(T), h, max_nodes=maxn)
    st, c, n = Pv.run()
    if st == 'feasible':
        return st, [[str(x), str(y)] for x, y in c], n, t
    return st, c, n, t


def norm(S):
    ma = min(a for a, b in S); mb = min(b for a, b in S)
    return tuple(sorted((a - ma, b - mb) for a, b in S))

MAPS = [lambda a, b: (a, b), lambda a, b: (-a, b), lambda a, b: (a, -b), lambda a, b: (-a, -b),
        lambda a, b: (b, a), lambda a, b: (-b, a), lambda a, b: (b, -a), lambda a, b: (-b, -a)]

def canon(S):
    return min(norm([f(a, b) for a, b in S]) for f in MAPS)

def fits(T, W, H):
    wa = max(x for x, y in T) - min(x for x, y in T) + 1
    hb = max(y for x, y in T) - min(y for x, y in T) + 1
    return (wa <= W and hb <= H) or (wa <= H and hb <= W)

def main():
    W, H = int(sys.argv[1]), int(sys.argv[2])
    h = Fr(sys.argv[3])
    out = sys.argv[4]
    maxn = int(sys.argv[5]) if len(sys.argv) > 5 else 300000
    maxk = int(sys.argv[6]) if len(sys.argv) > 6 else 10 ** 9
    t0 = time.time()
    feasible = {canon([(0, 0)]): 'trivial'}
    minimal = {}
    undecided = {}
    level = {canon([(0, 0)])}
    stats = []
    for k in range(2, min(W * H, maxk) + 1):
        nxt = set()
        for S in level:
            if S not in feasible:
                continue
            for a in range(-W, W + 1):
                for b in range(-H, H + 1):
                    if (a, b) in S:
                        continue
                    T = list(S) + [(a, b)]
                    if fits(T, W, H):
                        nxt.add(canon(T))
        level = set()
        for T in nxt:
            if all(canon([c for c in T if c != x]) in feasible for x in T):
                level.add(T)
        nf = ni = nu = 0
        for T in sorted(level):
            st, c, n, tf = decide(T, h, maxn)
            if st == 'feasible':
                feasible[T] = c; nf += 1
            elif st == 'infeasible':
                minimal[T] = dict(nodes=n, cert=encode(c), float_maxmin=tf); ni += 1
            else:
                undecided[T] = dict(nodes=n, float_maxmin=tf); feasible[T] = 'undecided'; nu += 1
        stats.append(dict(k=k, candidates=len(level), feasible=nf, min_infeasible=ni, undecided=nu))
        print(stats[-1], 'time', round(time.time() - t0, 1), flush=True)
        if nf + nu == 0:
            break
    json.dump(dict(W=W, H=H, h=str(h), stats=stats,
                   minimal=[dict(cells=[list(c) for c in T], **v) for T, v in sorted(minimal.items())],
                   undecided=[dict(cells=[list(c) for c in T], **v) for T, v in sorted(undecided.items())],
                   feasible_witness={json.dumps([list(c) for c in T]): v for T, v in feasible.items()}),
              open(out, 'w'))

if __name__ == '__main__':
    main()
