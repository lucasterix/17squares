"""residual_sim.py -- acceptance of realistic (off-centre, grid-aligned) residual nodes around typed basins.
For each basin variant (le4 embedding as proposal) and each resolution (res_pos, res_deg) we draw N random nodes in bnb2
format that CONTAIN the scaled basin: every square gets a centre box of full width res_pos aligned to the 1/512 grid
(the B&B's cut grid) at a random offset, and an angle class of floor(res_deg/0.0169) >= 1 consecutive chain intervals
at a random offset containing the basin angle (both signs from index 0 if the range reaches 0).
The exact primary test decides; the arb checker replays every node (runs/residual_sim_cases.json).
Output: acceptance counts per (basin, type/domain, res_pos, res_deg)."""
import sys, os, json, math, random, time
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from types_def import make_types
from handover import check_node, T_SIDE, NFULL
from nodes import load_polished, load_embeddings, norm45, ref_angles

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASINS = [(6, 'POCKET8', 'h-word w=0.15 [10,50.5]', 'Burns'), (66, 'POCKET8', 'h-word w=0.15 [10,50.5]', 'M2'),
          (95, 'POCKET8', 'h-word w=0.15 [10,50.5]', '4.683028'), (76, 'ARCH', 'g4b Thm A', 'Cantrell'),
          (84, 'ARCH', 'g4b Thm A-ext', '4.681980'), (63, 'L3P', 'g4b Thm B', 'L3'), (89, 'E1OPEN', 'S1.6 W* (cells)', 'X000/C425'),
          (0, 'E1OPEN', 'S1.6 W* (cells)', 'E1')]
RES = [(F(1, 50), F(1, 20)), (F(1, 50), F(1, 10)), (F(1, 50), F(3, 20)), (F(1, 100), F(1, 20)), (F(1, 20), F(1, 20)),
       (F(1, 50), F(1, 50)), (F(1, 50), F(1))]
N = int(sys.argv[1]) if len(sys.argv) > 1 else 40


def rand_box(c, w):
    """box of width w on the 1/512 grid containing c (w multiple of 1/512 is not required: lo on the grid)"""
    lo_min = c - w; lo_max = c
    g = F(1, 512)
    lo = F(math.floor(random.uniform(float(lo_min), float(lo_max)) * 512), 512)
    while lo + w < c:
        lo += g
    while lo > c:
        lo -= g
    return lo, lo + w


def rand_class(th_deg, res_deg):
    nint = max(1, int(float(res_deg) / 0.0169))
    t = math.tan(math.radians(abs(th_deg)) / 2)
    k = min(int(t * 6000), NFULL - 1)
    k0 = k - random.randint(0, nint - 1)
    k0 = max(0, min(k0, NFULL - nint))
    k1 = k0 + nint
    if abs(th_deg) < 1e-6:                     # basin tilt ~0: the B&B splits signs; both halves contain theta=0
        return k0, k1, [random.choice([1, -1])]
    return k0, k1, ([1] if th_deg > 0 else [-1])


def main():
    t0 = time.process_time()
    random.seed(29092026)
    TY = make_types(load_cells=True)
    pol = load_polished(); embs = load_embeddings()
    rows = []; cases = []
    for idx, typ, dom, nm in BASINS:
        rec = [r for r in embs if r['idx'] == idx][0]
        e = [e for e in rec['emb'] if e['type'] == typ][0]
        X = [tuple(F(v) for v in row) for row in pol[idx]['X']]; L = F(pol[idx]['L'])
        roles = {int(k): v for k, v in e['roles'].items()}; g = tuple(e['g'])
        ref = ref_angles(TY[typ], X, g, roles)
        s = T_SIDE / L
        for rp, rd in RES:
            acc = 0
            for trial in range(N):
                cls = []
                for i, (x, y, th) in enumerate(X):
                    bx = rand_box(x * s, rp); by = rand_box(y * s, rp)
                    k0, k1, sg = rand_class(norm45(float(th)), rd)
                    cls.append(dict(name='q%d' % i, n=1, box=[str(bx[0]), str(bx[1]), str(by[0]), str(by[1])], k0=k0, k1=k1, signs=sg))
                cert = dict(type=typ, domain=dom, g=list(g), labels={q: roles[q] for q in TY[typ]['squares']}, ref=ref)
                ok = check_node(TY, cert, cls)['ok']
                acc += ok
                cases.append(dict(name='%s %s rp=%s rd=%s #%d' % (nm, dom, rp, rd, trial), cls=cls, cert=cert, patch=None, s_hi='1', s_lo='1', expect=ok))
            rows.append(dict(basin=nm, idx=idx, type=typ, domain=dom, res_pos=str(rp), res_deg=str(rd), accepted=acc, trials=N))
            print(nm, dom, 'res_pos', rp, 'res_deg', float(rd), 'accepted %d/%d' % (acc, N), flush=True)
    json.dump(dict(rows=rows, cpu_s=time.process_time() - t0), open(HERE + '/runs/residual_sim.json', 'w'), indent=1)
    json.dump(cases, open(HERE + '/runs/residual_sim_cases.json', 'w'), default=str)
    print('cpu %.1f s' % (time.process_time() - t0))


if __name__ == '__main__':
    main()
