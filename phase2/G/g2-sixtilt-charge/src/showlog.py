import sys, json
for l in open(sys.argv[1]):
    try:
        d = json.loads(l)
        print(d['it'], 'UB %.5f LB %.5f 17gs %.4f 17ga %.4f Gs %.4f Gl %.4f' % (d['UB'], d['LB'], d['gs'], d['ga'], d['Gs'], d['Gl']), d['argS'], d['argL'], d['newS'], d['newL'], d['rows'], d['t'])
    except Exception:
        print(l.strip()[:160])
