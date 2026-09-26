"""Negative control for dualprobe: drop each dual point in turn; the probe must then find a free
square with charge 0 (else that point was redundant).  usage: dropcheck.py cond.json"""
import sys, json, subprocess, os, tempfile
fn = sys.argv[1]
d = json.load(open(fn))
pts = d['dual_points']
out = []
for i in range(len(pts)):
    e = dict(d); e['dual_points'] = [p for j, p in enumerate(pts) if j != i]
    tmp = os.path.join(os.path.dirname(os.path.abspath(fn)), f'_drop_{i}.json')
    json.dump(e, open(tmp, 'w'))
    r = subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), 'dualprobe.py'), tmp, '1e6'],
                       capture_output=True, text=True)
    line = [l for l in r.stdout.splitlines() if 'min_charge' in l][0]
    arg = [l for l in r.stdout.splitlines() if 'min-charge pose' in l][0]
    print(f'drop point {i} {pts[i][:2]}: {line.split("min_charge")[1].strip()} | {arg.strip()}', flush=True)
    os.remove(tmp)
