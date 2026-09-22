# DISCOVERY ONLY: show where the load exceeds V for a saved SA configuration
import json, sys, math
from sa_line_relaxation import profile, V
d = json.load(open(sys.argv[1]))
sq = d['squares']
N = 46756
prev = False
for i in range(N + 1):
    s = i * V / N
    L = sum(profile(t, s - x) for (_, t, x, _) in sq)
    over = L > V + 1e-12
    if over and not prev:
        start = s; mx = L
    if over:
        mx = max(mx, L)
    if not over and prev:
        print('excess on [%.4f, %.4f] max load %.4f' % (start, s, mx))
    prev = over
