"""frame census of the KKT basins: orientation classes (angles mod 90 deg, clustered within TOL deg) define frames;
for every subset S of frames, the best certificate confined to relations along S (fixed-angle LP over the relations
admitted in the basin, tau=1e-7 with exact correction) is computed.  Reported per basin:
  k_all   number of frames present
  k_U     minimal |S| whose class value >= U - 1e-9   (frames needed to certify L >= U at this packing)
  k_tight minimal |S| whose class value >= L - 1e-7   (frames needed for a tight certificate)
FLOAT.  usage: python frame_census.py OUT.jsonl LMAX"""
import sys, json, math, itertools
import numpy as np
from g11core import relations_dirs, lp_bound, wax_of
from data import load_basins, U

TOL = 0.5


def classes(P):
    angs = sorted((math.degrees(a) % 90.0) for a in P[:, 2])
    cl = []
    for a in angs:
        placed = False
        for c in cl:
            d = min(abs(a - c[0]), 90 - abs(a - c[0]))
            if d < TOL:
                c.append(a); placed = True; break
        if not placed:
            cl.append([a])
    # representative: circular mean of the members (mod 90)
    reps = []
    for c in cl:
        z = np.mean([np.exp(1j * math.radians(4 * a)) for a in c])
        reps.append((math.degrees(np.angle(z)) / 4) % 90.0)
    return reps, [len(c) for c in cl]


def frame_dirs_deg(a):
    r = math.radians(a)
    out = []
    for m in range(4):
        x, y = math.cos(r + m * math.pi / 2), math.sin(r + m * math.pi / 2)
        out.append((0.0 if abs(x) < 1e-15 else x, 0.0 if abs(y) < 1e-15 else y))
    return out


def main(out, LMAX):
    basins = load_basins()
    with open(out, 'w') as fo:
        for k, (P, L) in enumerate(basins):
            if L > LMAX:
                continue
            reps, sizes = classes(P)
            # use the squares' exact angles for their own frame (members of a class may differ slightly): add all
            # member face normals of the class to the frame's direction set
            members = [[] for _ in reps]
            for a in P[:, 2]:
                ad = math.degrees(a) % 90.0
                j = min(range(len(reps)), key=lambda t: min(abs(ad - reps[t]), 90 - abs(ad - reps[t])))
                members[j].append(ad)
            fdirs = []
            for j in range(len(reps)):
                ds = []
                for a in sorted(set(round(m, 12) for m in members[j])):
                    ds += frame_dirs_deg(a)
                fdirs.append(ds)
            wax = wax_of(P)
            best_U = None; best_T = None; vals = {}
            nfr = len(reps)
            for size in range(1, (nfr if nfr <= 7 else 3) + 1):
                for S in itertools.combinations(range(nfr), size):
                    dirs = [d for j in S for d in fdirs[j]]
                    R = relations_dirs(P, dirs, 1e-7)
                    v = lp_bound(wax, R) if R else 0.0
                    vals[str(S)] = v
                    if best_U is None and v >= U - 1e-9:
                        best_U = (size, S, v)
                    if best_T is None and v >= L - 1e-7:
                        best_T = (size, S, v)
                if best_U is not None and best_T is not None:
                    break
            rec = {'k': k, 'L': L, 'frames_deg': [round(r, 4) for r in reps], 'sizes': sizes, 'k_all': nfr,
                   'k_U': best_U[0] if best_U else None, 'S_U': [round(reps[j], 3) for j in best_U[1]] if best_U else None,
                   'k_tight': best_T[0] if best_T else None,
                   'S_tight': [round(reps[j], 3) for j in best_T[1]] if best_T else None}
            fo.write(json.dumps(rec) + '\n'); fo.flush()


if __name__ == '__main__':
    main(sys.argv[1], float(sys.argv[2]))
