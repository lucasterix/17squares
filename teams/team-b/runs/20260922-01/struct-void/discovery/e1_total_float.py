"""DISCOVERY ONLY (floats): total LB = sum_w MW_w(h_w) + sum_clean max(0,|D^- minus T| - beta) over per-wall h_w grid."""
import os, sys, itertools
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import e1_budget_float as B
    import e1_mw_float as M
L = B.L
cl = [t for t in B.tri if t['clean']]
def traps(hb, ht, hl, hr):
    return [[(0, 0), (L, 0), (L - hb, hb), (hb, hb)], [(0, L), (ht, L - ht), (L - ht, L - ht), (L, L)],
            [(0, 0), (hl, hl), (hl, L - hl), (0, L)], [(L, 0), (L, L), (L - hr, L - hr), (L - hr, hr)]]
grid = [0.6686, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95, 0.99]
mwv = {}
for w in ('bottom', 'top', 'left', 'right'):
    for h in grid:
        try: mwv[(w, h)] = M.mw(w, h)[0]
        except AssertionError: mwv[(w, h)] = None
best = None
for hs in itertools.product(grid, repeat=4):
    vals = [mwv[(w, h)] for w, h in zip(('bottom', 'top', 'left', 'right'), hs)]
    if None in vals: continue
    T = traps(*hs)
    tl = sum(max(0, t['area'] - sum(B.area(B.clip(t['T'], Tz)) for Tz in T) - t['beta']) for t in cl)
    tot = sum(vals) + tl
    if best is None or tot > best[0]: best = (tot, hs, sum(vals), tl)
print('best total LB', best, ' void', L*L-17)
hs=(0.6686,)*4; T=traps(*hs)
print('at h*: frame', sum(mwv[(w,0.6686)] for w in ('bottom','top','left','right')))
