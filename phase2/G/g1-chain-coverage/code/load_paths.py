"""convert all C path records (read-only) into data/paths.npz: X (N,17,3), Lsq, seed, file index, engine, mode."""
import json, glob, os
import numpy as np
ROOT = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C/runs'
files = sorted(glob.glob(ROOT + '/camp17*_path.jsonl'))
X, Ls, seeds, fidx, eng, mode, pos = [], [], [], [], [], [], []
modes = {}
for fi, f in enumerate(files):
    last = None; cnt = 0
    for line in open(f):
        e = json.loads(line)
        x = np.array(e['X'], float); n = 17
        X.append(np.stack([x[:n], x[n:2 * n], x[2 * n:3 * n]], 1))
        Ls.append(e['Lsq']); seeds.append(e['seed']); fidx.append(fi)
        eng.append(1 if e['engine'] == 'v1' else 2)
        mode.append(modes.setdefault(e['mode'], len(modes)))
        pos.append(cnt if e['seed'] == last else 0)
        cnt = pos[-1] + 1; last = e['seed']
np.savez_compressed('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage/data/paths.npz',
                    X=np.array(X), Lsq=np.array(Ls), seed=np.array(seeds), fidx=np.array(fidx), eng=np.array(eng),
                    mode=np.array(mode), pos=np.array(pos), files=np.array([os.path.basename(f) for f in files]),
                    modes=np.array(sorted(modes, key=modes.get)))
print(len(X), len(files), modes)
