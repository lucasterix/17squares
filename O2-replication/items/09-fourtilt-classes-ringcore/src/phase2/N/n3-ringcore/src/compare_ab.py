# compare_ab.py -- path A (jsonl: idx,min,minR) vs path B parts (jsonl: kind=interval, idx, min, minR): all equal?
import sys, json
A = {}
for l in open(sys.argv[1]):
    d = json.loads(l); A[d['idx']] = (d['min'], d.get('minR'))
B = {}
for fn in sys.argv[2].split(','):
    for l in open(fn):
        d = json.loads(l)
        if d.get('kind') == 'interval':
            B[d['idx']] = (d['min'], d.get('minR'))
diff = [k for k in A if A[k] != B.get(k)]
nR = sum(1 for k in A if A[k][1] is not None)
print(json.dumps(dict(n_A=len(A), n_B=len(B), n_region=nR, n_diff=len(diff), diff=diff[:10])))
sys.exit(0 if (len(A) == len(B) == 2048 and not diff) else 3)
