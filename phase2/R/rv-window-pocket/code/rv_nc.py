"""rv_nc.py -- reviewer's own NEGATIVE CONTROLS for rv_spot / rv_geom.
 (a) PERTURBED relaxation (strut bounds P3, P8, P0 shifted by PZ = -0.08): S1.5 reports a FLOAT-feasible pose at
     theta = 0.64: phi 0.78196, C = (1.42939, 3.37464), slacks (0.14665, 0.14665, 0.14665), margin +0.016.
     With the reviewer's own float geometry: every obstacle must be NON-overlapping there and the W test must not
     certify (BV fails or W1, W2 >= 0), i.e. the reviewer's claims are all FALSE at this configuration; and the
     leaf of treeWIN containing the pose must NOT be verifiable by rv_spot in perturbed mode.
 (b) The E1 configuration itself (theta0, slacks 0) at L = U must not be certified by any claim (unperturbed).
 (c) Flipped obstacle codes (rv_spot --fake-flip) on random K leaves must be REFUTED by the float point test.
"""
import sys, os, json, subprocess, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rv_geom as G
import rv_spot as RS
PY = sys.executable
D = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/R/rv-window-pocket'

def claims_at_point(th, phi, cx, cy, a, b, d, pz):
    RS.PZ[0] = pz
    pt = ((th, th), (phi, phi), (cx, cx), (cy, cy), (a, a), (b, b), (d, d))
    out = {}
    for nm in ('C', 'O1', 'O15', 'O10', 'H3', 'H8', 'H0', 'BL', 'BH', 'W'):
        kind = (nm, None) if nm in ('C', 'O1', 'W') else (nm, {'O15': 'a', 'H3': 'a', 'BL': 'a', 'H8': 'b'}.get(nm, 'd'))
        out[nm] = RS.eval_claim(kind, pt, 'float')
    RS.PZ[0] = 0.0
    return out

def main():
    ok_all = True
    T = json.load(open(RS.TREE)); leaves = RS.replay(T['tokens'], RS.DOM)
    # (a) perturbed feasible pose
    th, phi, cx, cy = 0.64, 0.78196, 1.42939, 3.37464; a = b = d = 0.14665
    cl = claims_at_point(th, phi, cx, cy, a, b, d, -0.08)
    print("(a) perturbed (-0.08) FLOAT-feasible configuration: claims true =", [k for k, v in cl.items() if v], "(must be none)")
    ok_all &= not any(cl.values())
    li = next(i for i, (bx, t) in enumerate(leaves) if all(bx[2*k] <= v <= bx[2*k+1] for k, v in enumerate((th, phi, cx, cy))))
    print(f"    leaf containing the pose: {li} box {[leaves[li][0][2*k:2*k+2] for k in range(4)]} cert {leaves[li][1] if isinstance(leaves[li][1], str) else leaves[li][1][:6]}")
    r = subprocess.run([PY, os.path.join(D, 'code', 'rv_spot.py'), os.path.join(D, 'runs', 'rv_nc_perturb_leaf.json'),
                        '--leaf-ids', str(li), '--perturb', '-0.08', '--budget', '20000'], capture_output=True, text=True)
    tail = [l for l in r.stdout.splitlines() if 'claims' in l or 'RV-SPOT' in l or 'REFUTED' in l or 'INCONCLUSIVE' in l]
    print("    rv_spot --perturb -0.08 on that leaf: exit", r.returncode, tail[-3:])
    ok_all &= (r.returncode == 1)
    # (b) E1 itself: rigorous arb evaluation on a box of radius 1e-9 around E1 (slacks [0, 1e-9]); at an exact
    #     tangency a FLOAT point test is meaningless (rounding gives +-1e-16), the ball test must return False.
    sq = {s['i']: s['float'] for s in G.E1['squares']}
    th0 = math.atan2(sq[3][3], sq[3][2]); phi0 = math.atan2(sq[7][3], sq[7][2])
    eps = 1e-9
    box = ((th0 - eps, th0 + eps), (phi0 - eps, phi0 + eps), (sq[7][0] - eps, sq[7][0] + eps), (sq[7][1] - eps, sq[7][1] + eps),
           (0.0, eps), (0.0, eps), (0.0, eps))
    cl = {}
    for nm in ('C', 'O1', 'O15', 'O10', 'H3', 'H8', 'H0', 'BL', 'BH', 'W'):
        kind = (nm, None) if nm in ('C', 'O1', 'W') else (nm, {'O15': 'a', 'H3': 'a', 'BL': 'a', 'H8': 'b'}.get(nm, 'd'))
        cl[nm] = RS.eval_claim(kind, box, 'arb')
    print("(b) box of radius 1e-9 around E1 (unperturbed, L = U): claims certified =", [k for k, v in cl.items() if v], "(must be none)")
    ok_all &= not any(cl.values())
    # (c) FALSE claims are never VERIFIED: for random K leaves take every obstacle NOT named in the certificate for
    #     which a FLOAT search (300 random points of box x [0,S]) finds a violation, and run the rigorous checker
    #     on it with a small budget: the outcome must be REFUTED or INCONCLUSIVE, never VERIFIED.
    import random
    rng = random.Random(7)
    Kl = [i for i, (bx, t) in enumerate(leaves) if isinstance(t, list) and t[1] == 1]
    ids = rng.sample(Kl, 12)
    nfalse = 0; nver = 0; nref = 0
    for li in ids:
        bx, t = leaves[li]; S = t[2]
        present = set(RS.AC.get(ch) for ch in t[3]) | set(RS.BC.get(ch) for ch in t[4]) | set(RS.DC.get(ch) for ch in t[5])
        for nm in ('O1', 'O15', 'O10', 'H3', 'H8', 'H0', 'BL', 'BH'):
            if nm in present: continue
            kind = (nm, None) if nm == 'O1' else (nm, {'O15': 'a', 'H3': 'a', 'BL': 'a', 'H8': 'b'}.get(nm, 'd'))
            viol = False
            for _ in range(300):
                pt = [(bx[2*k] + rng.random()*(bx[2*k+1] - bx[2*k]),)*2 for k in range(4)] + [(rng.random()*S,)*2 for _ in range(3)]
                if not RS.eval_claim(kind, pt, 'float'): viol = True; break
            if not viol: continue
            nfalse += 1
            sub0 = tuple(bx[2*k:2*k+2] for k in range(4)) + ((0.0, S),)*3
            st, n, md, wit = RS.verify_claim(kind, sub0, 3000, rng)
            nver += (st == 'VERIFIED'); nref += (st == 'REFUTED')
    print(f"(c) {nfalse} FLOAT-false claims (obstacles not in the certificate) on {len(ids)} random K1 leaves: "
          f"REFUTED {nref}, INCONCLUSIVE {nfalse - nref - nver}, VERIFIED {nver} (must be 0)")
    ok_all &= (nver == 0 and nfalse > 0)
    print("RV NEGATIVE CONTROLS AS REQUIRED" if ok_all else "RV NEGATIVE CONTROL FAILURE")
    sys.exit(0 if ok_all else 1)

main()
