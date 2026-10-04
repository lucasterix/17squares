"""DISCOVERY ONLY: describe a campaign's best configuration (floats)."""
import json, math, sys
for f in sys.argv[1:]:
    d = json.load(open(f))
    b = d['best']; L = float(b['L'])
    sq = [(float(q['x']), float(q['y']), float(q['theta']), q.get('wide', False)) for q in b['squares']]
    th = [abs(math.degrees(t)) for x, y, t, wd in sq if not wd]
    s = '%s L=%.7f maxtilt(narrow)=%.2f deg, #tilt>0.5deg=%d' % (f.split('/')[-1], L, max(th), sum(1 for t in th if t > 0.5))
    if 'disk' in b:
        dx, dy = float(b['disk']['x']), float(b['disk']['y'])
        s += ' disk=(%.3f,%.3f)' % (dx, dy)
    else:
        w = [q for q in sq if q[3]][0]
        s += ' wide=(%.3f,%.3f,%.2fdeg)' % (w[0], w[1], math.degrees(w[2]))
    xs = sorted(round(x, 2) for x, y, t, wd in sq)
    s += ' res=%s' % {k: ("%.1e" % v if v is not None else None) for k, v in b["residuals"].items()}
    print(s)
