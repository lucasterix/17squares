"""Species statistics of campaign-C chain endpoints at n=17 (read-only input; FLOAT)."""
import json, glob, collections, math
files = sorted(f for f in glob.glob('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C/runs/camp17*_w*.jsonl') if not f.endswith('_path.jsonl'))
recs = []
for f in files:
    for l in open(f):
        try:
            r = json.loads(l)
        except Exception:
            continue
        if r.get('n') == 17 and 'Lpol' in r and r.get('maxover', 1) < 1e-9:
            recs.append(r)
U = 4.675530093604551
def chao1(counts):
    f1 = sum(1 for c in counts.values() if c == 1); f2 = sum(1 for c in counts.values() if c == 2)
    S = len(counts)
    est = S + (f1 * f1 / (2 * f2) if f2 > 0 else f1 * (f1 - 1) / 2)
    return S, f1, f2, est
out = {'n_endpoints': len(recs), 'files': [f.split('/')[-1] for f in files]}
for tag, cut in (('all', 99), ('lt4.75', 4.75), ('lt4.70', 4.70), ('lt4.69', 4.69), ('ltU+0.005', U + 0.005), ('ltU+0.002', U + 0.002)):
    sel = [r for r in recs if r['Lpol'] < cut]
    for key in ('graph', 'Lgraph', 'L'):
        if key == 'graph':
            cnt = collections.Counter(r['graph'] for r in sel)
        elif key == 'Lgraph':
            cnt = collections.Counter((round(r['Lpol'], 6), r['graph']) for r in sel)
        else:
            cnt = collections.Counter(round(r['Lpol'], 6) for r in sel)
        S, f1, f2, est = chao1(cnt)
        out[f'{tag}:{key}'] = dict(samples=len(sel), S_obs=S, f1=f1, f2=f2, chao1=round(est, 1))
json.dump(out, open('../out/c17_species.json', 'w'), indent=1)
for k, v in out.items():
    print(k, v)
