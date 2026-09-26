"""Split test at the worst vertices (FLOAT): does max(chain sub-LP, pocket sub-LP) (24 branch LPs instead of 128)
keep the common box?  For w in the grid, at the worst sign pattern of runs/common_box_check.json, compute
  min_b G      (full word LP, all 128 branches)   and
  min_b Gsplit (max of the chain sub-LP on L1-L5 and the pocket sub-LP on L1,L6-L11, each branch-minimised)
on a b-grid (step 0.05 deg in [49.9, 50.9]) + local refinement.  Writes runs/split_check.json."""
import sys, json, math, time
import numpy as np
from scipy.optimize import minimize_scalar
sys.path.insert(0, '.')
from word import *
import word
CHAIN = ['L1', 'L2', 'L3', 'L4', 'L5']
POCKET = ['L1', 'L6', 'L7', 'L8', 'L9', 'L10', 'L11']


def sub_G(ang, keep):
    """branch-minimised LP on the sub-word with the links in `keep` (copy of s42_proto.sub_G)."""
    saved = word.LINKS
    word.LINKS = [l for l in saved if l[0] in keep]
    try:
        act = [l[0] for l in word.LINKS if l[3] == 'pp']
        best = math.inf
        for br in word.branches(act):
            best = min(best, word.word_lp(ang, br))
    finally:
        word.LINKS = saved
    return best
from common_box import DIRS

t0 = time.process_time()
chk = json.load(open('../runs/common_box_check.json'))['results']
signs = np.array(chk[0]['signs'])


def Gs(b, dev):
    a = burns_angles(b, dev)
    return max(sub_G(a, CHAIN), sub_G(a, POCKET))


def Gf(b, dev):
    return G(burns_angles(b, dev))


def minb(fun, dev):
    bs = np.arange(49.9, 50.9001, 0.05)*D2R
    vals = [fun(b, dev) for b in bs]
    k = int(np.argmin(vals))
    lo, hi = bs[max(k - 1, 0)], bs[min(k + 1, len(bs) - 1)]
    r = minimize_scalar(lambda b: fun(b, dev), bounds=(lo, hi), method='bounded', options=dict(xatol=1e-9))
    return (r.fun, r.x/D2R) if r.fun < vals[k] else (vals[k], bs[k]/D2R)


out = []
for wdeg in [float(x) for x in sys.argv[1:]] or [0.1, 0.15, 0.2]:
    dev = {q: signs[i]*wdeg*D2R for i, q in enumerate(DIRS)}
    gf, bf = minb(Gf, dev)
    gs, bsplit = minb(Gs, dev)
    out.append(dict(w_deg=wdeg, G_full=gf, b_full=bf, G_split=gs, b_split=bsplit, full_minus_U=gf - U,
                    split_minus_U=gs - U, split_loss=gf - gs))
    print("w=%.3f: min_b G=%.10f (U%+.2e, b=%.3f)  min_b Gsplit=%.10f (U%+.2e, b=%.3f)  split loss %.2e" %
          (wdeg, gf, gf - U, bf, gs, gs - U, bsplit, gf - gs), flush=True)
json.dump(dict(signs=signs.tolist(), results=out, cpu_s=time.process_time() - t0),
          open('../runs/split_check.json', 'w'), indent=1)
print("cpu %.1f" % (time.process_time() - t0))
