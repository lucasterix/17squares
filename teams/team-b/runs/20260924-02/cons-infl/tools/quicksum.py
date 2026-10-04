"""Quick discovery summary of one or more starts.jsonl files (floats; not a certificate).
Usage: python tools/quicksum.py DIR [DIR ...]"""
import json, sys, os
for d in sys.argv[1:]:
    p = os.path.join(d, 'starts.jsonl')
    if not os.path.exists(p):
        print(d, 'no starts.jsonl'); continue
    R = [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()]
    if not R:
        print(d, 'empty'); continue
    key = 'L_final_raw' if 'L_final_raw' in R[0] else 'L_repaired'
    xs = sorted(r.get(key, float('inf')) or float('inf') for r in R)
    ms = sum(r.get('ms', 0) for r in R) / len(R)
    extra = ''
    if 'wp' in R[0] and R[0]['wp']:
        extra = ' wpcap=%d rwcap=%d' % (sum(1 for r in R if r['wp'] and r['wp']['cap_hit']), sum(r['counters']['rw_cap_hits'] for r in R))
    print('%s n=%d best=%s  first12=%s  mean_ms=%d%s' % (d, len(R), repr(xs[0]), [round(x, 6) for x in xs[:12]], ms, extra))
