# export_g8.py -- g9: write g8-format per-tile weights {"w": [n*n ints, k=j*n+i], "M": int} from a table file.
import sys, json, os
tab = sys.argv[1]; n = int(sys.argv[2]); out = sys.argv[3]
d = json.load(open(tab))
t = d['n%d' % n]
w = [int(v) for v in t['all']]
json.dump(dict(w=w, M=int(d['M']), n=n, T=d['T'], mode='orientation-unknown (all)', k='j*n+i (i=x-index, j=y-index)',
               bundle_sha256=d['bundle_sha256'], source=os.path.basename(tab),
               test='pattern killed iff sum of w over its tiles > M (exact integers)'), open(out, 'w'))
print(out, 'M', d['M'], 'min', min(w), 'max', max(w))
