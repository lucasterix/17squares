"""rev-b3: adversarial FLOAT sampling of b3 tree leaves with the referee's own relaxation code (rev_relax_search).
For certified-infeasible leaves (all certificates except R), every sampled point must have margin < 0
(for NONTIGHT trees: for all 8 extreme chain-slack patterns). Any point with margin >= -1e-12 is reported.
Also checks that the named SAT obstacle (O1,O15,...) really overlaps at the sampled points.
Usage: python rev_sample_leaves.py tree.json nleaves_per_cert npts seed"""
import sys, json, math, time
import numpy as np
from rev_relax_search import obstacles, margin, f, U

def replay(tokens, domain):
    stack = [tuple(tuple(x) for x in domain)]
    for tok in tokens:
        box = stack.pop()
        if isinstance(tok, int):
            lo, hi = box[tok]; m = (lo + hi)/2
            L_ = list(box); R_ = list(box); L_[tok] = (lo, m); R_[tok] = (m, hi)
            stack.append(tuple(R_)); stack.append(tuple(L_))
        else:
            yield tok, box
    assert not stack

if __name__ == "__main__":
    fn, K, npts, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    T = json.load(open(fn))
    nt = bool(T.get('nontight')); ext = bool(T.get('ext')); yqg = bool(T.get('yqgen'))
    general = ext or yqg
    rng = np.random.default_rng(seed)
    byc = {}
    for tok, box in replay(T['tokens'], T['domain']):
        byc.setdefault(tok, []).append(box)
    del T
    worst = {}; flagged = []; nchk = 0; t0 = time.time()
    for cert, boxes in byc.items():
        if cert in ('R',): continue
        idx = rng.choice(len(boxes), size=min(K, len(boxes)), replace=False)
        # bias: add the leaves closest to th0 from below
        ths = np.array([b[0][1] for b in boxes])
        near = np.argsort(np.abs(ths - 0.8760687339766656))[:K//4]
        for i in np.concatenate([idx, near]):
            b = np.array(boxes[i])
            for _ in range(npts):
                z = b[:, 0] + (b[:, 1] - b[:, 0])*rng.random(len(b))
                if rng.random() < 0.3:   # corners too
                    z = np.where(rng.random(len(b)) < 0.5, b[:, 0], b[:, 1])
                th, phi, cx, cy = z[:4]
                if nt:
                    c, s = math.cos(th), math.sin(th)
                    Sig = max(0.0, (U - f(th))*(c + s))
                    pats = [(a*Sig, bb*Sig, d*Sig) for a in (0, 1) for bb in (0, 1) for d in (0, 1)]
                    res = []
                    for (a, bb, d) in pats:
                        # tree relaxation: u3,u8,u0 independently in [tight, tight+Sigma]
                        obs, info = obstacles(th, L=U, sig=(a, bb - a + 0.0, d - bb + 0.0), general=general)
                        m, parts = margin(phi, cx, cy, obs, info['L'], detail=True)
                        res.append((float(m[0]), {k: float(v[0]) for k, v in parts.items()}))
                    if cert == 'F':
                        continue
                    m = max(r[0] for r in res); parts = max(res, key=lambda r: r[0])[1]
                else:
                    if cert == 'G': continue
                    obs, info = obstacles(th, general=general)
                    m, parts = margin(phi, cx, cy, obs, info['L'], detail=True)
                    m = float(m[0]); parts = {k: float(v[0]) for k, v in parts.items()}
                nchk += 1
                key = cert
                worst[key] = max(worst.get(key, -np.inf), m)
                if m >= -1e-12:
                    flagged.append((cert, list(map(float, z)), m, parts))
                if cert in parts and parts[cert] >= 1e-12:
                    flagged.append((cert + '-named-obstacle-separated', list(map(float, z)), parts[cert], parts))
    print(fn, "points checked", nchk, "time %.0fs" % (time.time() - t0))
    print("max margin per certificate (must be < 0):", {k: float('%.3e' % v) for k, v in worst.items()})
    print("FLAGGED", len(flagged))
    for fl in flagged[:20]: print("  ", fl)
