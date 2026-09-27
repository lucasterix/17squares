"""Reconstruct g1's 663 transit records (analyze2.py logic, read-only inputs) -> data/transit663.npz.  FLOAT bookkeeping."""
import glob, json
import numpy as np
U = 4.675530093604550951634
G1 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage'
ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le7-transit'


def load(fn):
    d = np.load(fn)
    D = d['data']; cols = list(d['cols'])
    out = {c: D[:, i] for i, c in enumerate(cols)}
    return out


parts = [load(f) for f in sorted(glob.glob(G1 + '/runs/paths_part[0-9].npz'))]
keys = set().union(*[set(p) for p in parts])
for p in parts:
    for k in keys:
        if k not in p:
            p[k] = np.full(len(p['idx']), np.nan)
S = {k: np.concatenate([p[k] for p in parts]) for k in keys}
sp = np.load(G1 + '/runs/paths_supp_part1.npz')
pos = {int(i): k for k, i in enumerate(S['idx'])}
for i, cx, cg in sp['data']:
    k = pos.get(int(i))
    if k is not None:
        S['c_robx'][k] = cx; S['c_robg'][k] = cg
_, first = np.unique(S['idx'].astype(int), return_index=True)
keep = np.sort(first)
S = {k: v[keep] for k, v in S.items()}
idx = S['idx'].astype(int)
lab = np.load(G1 + '/data/path_labels.npz')
dist = np.load(G1 + '/data/dist_e1.npz')
dE = dist['paths_e1'][idx]; dB = dist['paths_burns'][idx]
Lpol = lab['Lpol'][idx]
st = (S['L'] - U >= 0.005) & np.isfinite(S['c_rob'])
tdef = st & (S['c_rob'] <= U) & (dE > 0.03)
print('stratum', st.sum(), 'transit', tdef.sum(), 'robg fails', (tdef & (S['c_robg'] <= U)).sum(),
      'robx fails', (tdef & (S['c_robx'] <= U)).sum(), 'endpoint E1', (tdef & (np.abs(Lpol - U) < 1e-5)).sum())
P = np.load(G1 + '/data/paths.npz')
ti = idx[tdef]
np.savez_compressed(ME + '/data/transit663.npz', idx=ti, L=S['L'][tdef], Lsq=P['Lsq'][ti], X=P['X'][ti], seed=P['seed'][ti],
                    fidx=P['fidx'][ti], pos=P['pos'][ti], eng=P['eng'][ti], mode=P['mode'][ti], dE=dE[tdef], dB=dB[tdef],
                    Lpol=Lpol[tdef], c_rob=S['c_rob'][tdef], c_robg=S['c_robg'][tdef], c_robx=S['c_robx'][tdef],
                    ncontact=S['ncontact'][tdef], nwall=S['nwall'][tdef], n_axis=S['n_axis'][tdef], n_tilt=S['n_tilt'][tdef],
                    nblock=S['nblock'][tdef], minsep=S['minsep'][tdef])
# also the whole stratum (for comparison)
si = idx[st]
np.savez_compressed(ME + '/data/stratum.npz', idx=si, L=S['L'][st], dE=dE[st], c_rob=S['c_rob'][st], transit=tdef[st])
LmU = S['L'][tdef] - U
print('L-U range', LmU.min(), LmU.max(), 'below U+0.01:', int((LmU < 0.01).sum()))
print('dE quantiles', np.quantile(dE[tdef], [0, .1, .5, .9, 1]))
print('dB quantiles', np.quantile(dB[tdef], [0, .1, .5, .9, 1]))
