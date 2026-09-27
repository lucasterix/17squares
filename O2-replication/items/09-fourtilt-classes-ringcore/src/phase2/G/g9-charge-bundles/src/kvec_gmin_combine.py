# kvec_gmin_combine.py -- g9: combine PASSED verify_globalmin reports (path B) into a class-vector exclusion.
# usage: kvec_gmin_combine.py BUNDLE count1:report1.out [count2:report2.out ...]
# Each report is the stdout/log of verify_globalmin.py (last JSON line with status PASS) for the same bundle (sha checked);
# its 'global_min' g_i is the exact minimum core charge over the intervals of its class set.  If sum_i count_i*g_i > M,
# no packing in [0,T]^2 has count_i squares in class set i (disjoint roles) -- every square's core charge is >= the global
# minimum of its class set and the charge inequality gives sum <= M.  Exit 0 = excluded, 1 = not excluded, 3 = input error.
import sys, json, hashlib
bpath = sys.argv[1]
sha = hashlib.sha256(open(bpath, 'rb').read()).hexdigest()
M = int(json.load(open(bpath))['budget_units'])
tot, parts = 0, []
for arg in sys.argv[2:]:
    c, f = arg.split(':', 1)
    rep = None
    for line in open(f):
        line = line.strip()
        if line.startswith('{'):
            rep = json.loads(line)
    if rep is None or rep.get('status') != 'PASS' or rep.get('sha') != sha or int(rep.get('M')) != M:
        print(json.dumps(dict(status='INPUT_ERROR', file=f)))
        sys.exit(3)
    g = int(rep['global_min'])
    tot += int(c) * g
    parts.append(dict(count=int(c), classes=rep.get('classes'), global_min=g, intervals=rep.get('intervals')))
res = dict(bundle=bpath.split('/')[-1], sha=sha, M=M, parts=parts, total=tot, total_minus_M=tot - M, ratio=tot / M,
           excluded=bool(tot > M))
print(json.dumps(res))
sys.exit(0 if tot > M else 1)
