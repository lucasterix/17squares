"""Task (d), DISCOVERY ONLY (floats, HEURISTIC label). Tries to pack thirteen
near-axis squares (|tilt| <= delta) and four tilted squares (delta < |tilt| <= beta)
into the smallest square container it can find, by simulated annealing from
structured seeds. Writes near_miss_candidates.json (float data). The exact
certification is done separately by near_miss_check.py with rational rotations.
Replay: /opt/homebrew/bin/python3 near_miss_search.py <row F1|F13> <seconds> <seed>
"""
import math, random, json, sys, time

V = 11689/2500
ROWS = {'F13': (4.7*math.pi/180, 7.76*math.pi/180), 'F1': (1/64, 8.28*math.pi/180)}

def verts(x, y, t):
    c, s = math.cos(t), math.sin(t)
    return [(x + c*dx - s*dy, y + s*dx + c*dy) for dx, dy in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))]

def penetration(sq1, sq2):
    """SAT penetration depth between two unit squares (x,y,t); 0 if disjoint interiors."""
    (x1,y1,t1),(x2,y2,t2) = sq1, sq2
    if (x1-x2)**2 + (y1-y2)**2 >= 2.0: return 0.0
    v1, v2 = verts(*sq1), verts(*sq2)
    best = float('inf')
    for t in (t1, t2):
        for ax in ((math.cos(t), math.sin(t)), (-math.sin(t), math.cos(t))):
            p1 = [ax[0]*px + ax[1]*py for px,py in v1]; p2 = [ax[0]*px + ax[1]*py for px,py in v2]
            ov = min(max(p1), max(p2)) - max(min(p1), min(p2))
            if ov <= 0: return 0.0
            best = min(best, ov)
    return best

def containment(sq, L):
    v = 0.0
    for px, py in verts(*sq):
        v += max(0.0, -px)**2 + max(0.0, px-L)**2 + max(0.0, -py)**2 + max(0.0, py-L)**2
    return v

def energy(sqs, L):
    e = 0.0
    for i in range(17):
        e += containment(sqs[i], L)
        for j in range(i+1, 17):
            e += penetration(sqs[i], sqs[j])**2
    return e

def clamp_tilt(t, is_T, delta, beta, eps=1e-4):
    if is_T:
        s = 1 if t >= 0 else -1
        return s*min(max(abs(t), delta+eps), beta-eps)
    return min(max(t, -delta+eps), delta-eps)

def seed_config(kind, L, delta, beta, rng):
    """structured seeds: 13 A + 4 T"""
    A, T = [], []
    tT = beta - 2e-3
    if kind == 0:   # four columns 4,3,3,3 of A's; three T's in the 3-columns' gaps; 4th T squeezed right
        xs = [0.5, 1.5, 2.5, 3.5]
        for k in range(4): A.append((xs[0], 0.5 + k*1.0, 0.0))
        for col in (1,2,3):
            for k in range(3): A.append((xs[col], 0.5 + k*1.0, 0.0))
            T.append((xs[col], 3.5 + 0.57, tT*(1 if col%2 else -1)))
        T.append((L-0.6, L/2, tT))
    elif kind == 1:  # chain row A T T T A in the middle (y ~ L/2), T's staggered; A's above and below
        y0 = L/2; b = 1/(math.cos(tT)+math.sin(tT))
        A.append((0.5, y0, 0.0)); A.append((L-0.5, y0, 0.0))
        xs = [0.5 + 0.5 + b/2 + k*b for k in range(3)]
        for k in range(3): T.append((xs[k], y0 + (0.45 if k%2 else -0.45), tT))
        for k, x in enumerate([0.5, 1.5, 2.5, 3.5, L-0.5][:5]):
            A.append((x, 0.5, 0.0))
        for k, x in enumerate([0.5, 1.5, 2.5, 3.5, L-0.5][:5]):
            A.append((x, L-0.5, 0.0))
        A.append((1.5, y0-1.0, 0.0))
        T.append((3.6, y0+1.0, -tT))
    elif kind == 3:  # feasible at L=5: three A columns (4 each), 13th A on top, one T column
        for col in range(3):
            for k in range(4): A.append((0.5+col, 0.5+k, 0.0))
        A.append((0.5, 4.5, 0.0))
        wT = math.cos(tT)+math.sin(tT)
        for k in range(4): T.append((3.0 + wT/2 + 0.001, wT/2 + 0.001 + k*(wT+0.002), tT))
    else:            # random
        for i in range(13): A.append((rng.uniform(.6, L-.6), rng.uniform(.6, L-.6), rng.uniform(-delta, delta)))
        for i in range(4): T.append((rng.uniform(.6, L-.6), rng.uniform(.6, L-.6), rng.choice([-1,1])*rng.uniform(delta, beta)))
    A = A[:13]
    while len(A) < 13: A.append((rng.uniform(.6, L-.6), rng.uniform(.6, L-.6), 0.0))
    return [(x, y, clamp_tilt(t, False, delta, beta)) for x,y,t in A] + [(x, y, clamp_tilt(t, True, delta, beta)) for x,y,t in T]

def pair_energy(sqs, i, j):
    return penetration(sqs[i], sqs[j])**2

def anneal(sqs, L, delta, beta, rng, iters, T0=2e-4):
    n = 17
    P = [[0.0]*n for _ in range(n)]
    C = [containment(sqs[i], L) for i in range(n)]
    for i in range(n):
        for j in range(i+1, n):
            P[i][j] = P[j][i] = pair_energy(sqs, i, j)
    e = sum(C) + sum(P[i][j] for i in range(n) for j in range(i+1, n))
    for it in range(iters):
        if e < 1e-16: break
        temp = T0 * max(0.0, 1 - 1.25*it/iters) + 1e-12
        i = rng.randrange(n); x, y, t = sqs[i]
        r = rng.random()
        scale = 0.2 if r < 0.3 else (0.05 if r < 0.8 else 0.005)
        nx = x + rng.gauss(0, scale); ny = y + rng.gauss(0, scale)
        nt = clamp_tilt(t + rng.gauss(0, 0.01), i >= 13, delta, beta) if rng.random() < 0.3 else t
        old = sqs[i]; sqs[i] = (nx, ny, nt)
        newC = containment(sqs[i], L); newP = [pair_energy(sqs, i, j) if j != i else 0.0 for j in range(n)]
        de = (newC - C[i]) + sum(newP[j] - P[i][j] for j in range(n))
        if de <= 0 or rng.random() < math.exp(-de/temp):
            e += de; C[i] = newC
            for j in range(n):
                P[i][j] = P[j][i] = newP[j]
        else:
            sqs[i] = old
        if e < 1e-16: break
    return sqs, max(e, 0.0)

def shrink_run(row, seconds, seed):
    delta, beta = ROWS[row]; rng = random.Random(seed)
    t_end = time.time() + seconds
    best = None
    L = 5.0
    kinds = [3, 0, 1, 2]
    while time.time() < t_end:
        for kind in kinds:
            sqs = seed_config(kind, L, delta, beta, rng)
            sqs, e = anneal(sqs, L, delta, beta, rng, 60000)
            if e < 1e-12:
                # feasible at L: try shrinking greedily
                Lc = L
                while time.time() < t_end:
                    Lt = Lc - 0.005
                    trial = [(x*Lt/Lc, y*Lt/Lc, t) for x,y,t in sqs]
                    trial, e2 = anneal(trial, Lt, delta, beta, rng, 40000)
                    if e2 < 1e-12: sqs, Lc = trial, Lt
                    else: break
                if best is None or Lc < best['L']:
                    best = {'row': row, 'L': Lc, 'squares': sqs, 'kind': kind}
                    print(f'[{row}] feasible at L={Lc:.4f} (seed kind {kind})', flush=True)
            if time.time() >= t_end: break
    return best

def probe(row, L, seconds, seed):
    """fixed-L probe: repeated restarts from every seed kind; reports min energy reached."""
    delta, beta = ROWS[row]; rng = random.Random(seed); t_end = time.time() + seconds
    best = (float('inf'), None); n = 0
    while time.time() < t_end:
        kind = [0, 1, 2, 3][n % 4]; n += 1
        sqs = seed_config(kind, L, delta, beta, rng)
        sqs, e = anneal(sqs, L, delta, beta, rng, 150000, T0=1e-3)
        if e < best[0]: best = (e, {'kind': kind, 'squares': sqs}); print(f'[{row} L={L}] restart {n} kind {kind} energy {e:.3e}', flush=True)
        if e < 1e-16: break
    return {'row': row, 'L': L, 'restarts': n, 'min_energy': best[0], 'config': best[1]}


if __name__ == '__main__' and 'probe' in sys.argv:
    row, L, seconds, seed = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[5])
    res = probe(row, L, seconds, seed)
    json.dump({'label': 'HEURISTIC float probe only', 'result': res}, open(f'near_miss_probe_{row}_{L}.json', 'w'), indent=1)
    print('probe done', row, L, 'min energy', res['min_energy'], 'restarts', res['restarts'])
elif __name__ == '__main__':
    row = sys.argv[1] if len(sys.argv) > 1 else 'F13'
    seconds = float(sys.argv[2]) if len(sys.argv) > 2 else 300
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    best = shrink_run(row, seconds, seed)
    out = f'near_miss_candidates_{row}.json'
    json.dump({'label': 'HEURISTIC float discovery only', 'best': best}, open(out, 'w'), indent=1)
    print('written', out, 'best L', None if best is None else best['L'])
