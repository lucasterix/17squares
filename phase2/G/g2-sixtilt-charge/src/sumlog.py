import sys, json
for f in sys.argv[1:]:
    print('#', f)
    for l in open(f):
        l = l.strip()
        if l.startswith('{'):
            d = json.loads(l)
            if 'UB' in d:
                print(' ', d.get('outer', ''), d['it'], 'UB %.5f LB %.5f 17gs %.4f 17ga %.4f Gs %s Gl %.4f new %s rows %s t %s' % (d['UB'], d['LB'], d['gs'], d['ga'], d['Gs'], d['Gl'], d['new'], d['rows'], d['t']))
            else:
                print(' ', l[:200])
        elif not l.startswith('== cp2') and not l.startswith('== cg'):
            print(' ', l[:200])
