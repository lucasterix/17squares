"""label every path record with its MBH chain's endpoint (polished side Lpol, tilts, graph) from the C chain files."""
import json
import numpy as np
ROOT = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C/runs/'
DIR = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage'
d = np.load(DIR + '/data/paths.npz')
files = list(d['files'])
lab = {}
for fi, f in enumerate(files):
    cf = ROOT + f.replace('_path.jsonl', '.jsonl')
    for line in open(cf):
        e = json.loads(line)
        lab[(fi, e['seed'])] = (e.get('Lpol', e.get('Lsq')), e.get('graph', ''), json.dumps(e.get('tilts', [])))
Lpol = np.array([lab.get((int(a), int(b)), (np.nan, '', ''))[0] or np.nan for a, b in zip(d['fidx'], d['seed'])], float)
graph = np.array([lab.get((int(a), int(b)), (np.nan, '', ''))[1] for a, b in zip(d['fidx'], d['seed'])])
tl = np.array([lab.get((int(a), int(b)), (np.nan, '', ''))[2] for a, b in zip(d['fidx'], d['seed'])])
np.savez_compressed(DIR + '/data/path_labels.npz', Lpol=Lpol, graph=graph, tilts=tl)
U = 4.675530093604550951634
print('labelled', np.isfinite(Lpol).sum(), 'of', len(Lpol))
vals, cnt = np.unique(np.round(Lpol[np.isfinite(Lpol)], 6), return_counts=True)
o = np.argsort(-cnt)[:12]
print('endpoint levels (records):', [(float(vals[i]), int(cnt[i])) for i in o])
