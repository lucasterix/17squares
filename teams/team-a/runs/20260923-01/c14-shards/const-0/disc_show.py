import json, sys
for f in sys.argv[1:]:
    print(f)
    agg = {}
    for l in open(f):
        r = json.loads(l)
        code = '-'.join(''.join(map(str, p)) for p in r['pair'])
        sg = ''.join('p' if g > 0 else 'm' for g in r['signs'])
        agg.setdefault(code, []).append(f"{sg}:{len(r['feasible_points'])}/{r['tested']}")
    for k, v in agg.items():
        print('  ', k, ' '.join(v))
