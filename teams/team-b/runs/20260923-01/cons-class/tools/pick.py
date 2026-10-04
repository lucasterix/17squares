"""Pick the best (lowest L_best) feasible record from starts.jsonl files, optionally filtered.
Usage: python tools/pick.py OUT.json [--demoted 5,7] [--n 12] FILE [FILE ...]"""
import json, sys
args = sys.argv[1:]; out = args.pop(0); dem = None; n = None
if '--demoted' in args:
    k = args.index('--demoted'); dem = [int(x) for x in args[k + 1].split(',')]; del args[k:k + 2]
if '--n' in args:
    k = args.index('--n'); n = int(args[k + 1]); del args[k:k + 2]
best = None; src = None
for f in args:
    for line in open(f):
        r = json.loads(line)
        if not r.get('ok'): continue
        if dem is not None and r['meta'].get('demoted') != dem: continue
        if n is not None and r['n_class'] != n: continue
        if best is None or r['L_best'] < best['L_best']: best, src = r, f
best['picked_from'] = src
json.dump(best, open(out, 'w', newline='\n'), indent=1)
print(src, best['start'], repr(best['L_best']))
