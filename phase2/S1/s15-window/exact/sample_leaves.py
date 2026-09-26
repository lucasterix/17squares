"""FLOAT sanity check of a window tree (NOT a proof): replay the token list, rebuild every leaf, draw random points
(pose in the leaf box, ordered slacks 0 <= a <= b <= d <= Sigma(theta)) and check with the independent FLOAT
model (float/model_float.py) that the certificate claimed for that point really shows a negative gap:
  'C'  -> container margin < 0 ;  'O1' -> gap(O1) < 0 ;
  'K'  -> the point's slack cell (i, j, k): claimed obstacle of a-piece i, b-piece j or d-piece k has gap < 0,
          or (W cell) the FLOAT margin < 0.
Usage: python sample_leaves.py TREE.json [points_per_leaf] [seed]"""
import sys, os, json, math
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'float'))
import model_float as mf

CODE = {'3': 'H3', 'L': 'BL', 'Q': 'O15', '8': 'H8', '0': 'H0', 'H': 'BH', 'R': 'O10'}

def replay(tokens, domain):
    stack = [tuple(tuple(x) for x in domain)]
    leaves = []
    for tok in tokens:
        box = stack.pop()
        if isinstance(tok, int):
            lo, hi = box[tok]; m = (lo + hi)/2
            left = list(box); right = list(box); left[tok] = (lo, m); right[tok] = (m, hi)
            stack.append(tuple(right)); stack.append(tuple(left))
        else:
            leaves.append((box, tok))
    assert not stack, "tree not closed"
    return leaves

def main():
    T = json.load(open(sys.argv[1]))
    K = int(sys.argv[2]) if len(sys.argv) > 2 else 20
    rng = np.random.default_rng(int(sys.argv[3]) if len(sys.argv) > 3 else 0)
    leaves = replay(T['tokens'], T['domain'])
    bad = 0; npts = 0; worst = -np.inf
    for box, tok in leaves:
        th = rng.uniform(box[0][0], box[0][1], K)
        phi = rng.uniform(box[1][0], box[1][1], K)
        cx = rng.uniform(box[2][0], box[2][1], K); cy = rng.uniform(box[3][0], box[3][1], K)
        for q in range(K):
            Sig = mf.Sigma(th[q])
            a, b, d = np.sort(rng.uniform(0, Sig, 3))
            m, parts, p = mf.margin(th[q], np.array([phi[q]]), np.array([cx[q]]), np.array([cy[q]]), a, b, d, detail=True)
            npts += 1
            if isinstance(tok, str):
                g = float(parts['C' if tok == 'C' else tok][0])
            else:
                _, N, S, A, B, D, cells = tok
                i = min(int(a/S*N), N - 1); j = min(int(b/S*N), N - 1); k = min(int(d/S*N), N - 1)
                if A[i] != '-': g = float(parts[CODE[A[i]]][0])
                elif B[j] != '-': g = float(parts[CODE[B[j]]][0])
                elif D[k] != '-': g = float(parts[CODE[D[k]]][0])
                else:
                    assert (i*N*N + j*N + k) in cells, "uncovered cell"
                    g = float(m[0])
            worst = max(worst, g)
            if g >= 0:
                bad += 1
                print("BAD", box, tok if isinstance(tok, str) else tok[:6], th[q], phi[q], cx[q], cy[q], a, b, d, g)
    print(f"leaves {len(leaves)} points {npts} bad {bad} worst claimed gap {worst:.3e}")
    sys.exit(0 if bad == 0 else 1)

if __name__ == '__main__':
    main()
