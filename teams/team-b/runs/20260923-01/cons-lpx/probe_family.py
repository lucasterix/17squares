"""Probe a recorded float configuration as an angle stratum (discovery): narrow squares (|theta|<2 deg mod 90)
set to exactly 0, tilted squares clustered by folded angle; branches from positions; LP; SLP refinement.
python probe_family.py NUMERIC.json OUTNAME [merge_tol_deg]"""
import json, math, sys, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
def fold(d):
    return ((d + 45) % 90) - 45
def main():
    src, name = sys.argv[1], sys.argv[2]
    tol = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5
    d = json.load(open(src, encoding='utf-8'))
    cfg = d.get('config', d)
    xs = [float(q['x']) for q in cfg['squares']]; ys = [float(q['y']) for q in cfg['squares']]
    ang = [fold(math.degrees(float(q['theta']))) for q in cfg['squares']]
    classes = [0.0]; cls = []
    for a in ang:
        if abs(a) < 2.0:
            cls.append(0); continue
        for k in range(1, len(classes)):
            if abs(classes[k] - a) < tol:
                cls.append(k); break
        else:
            classes.append(a); cls.append(len(classes) - 1)
    # class angle = mean of members
    for k in range(1, len(classes)):
        mem = [ang[i] for i in range(17) if cls[i] == k]
        classes[k] = sum(mem) / len(mem)
    inp = {'cls': cls, 'angs_deg': classes, 'x_float': xs, 'y_float': ys}
    os.makedirs(os.path.join(HERE, 'probe'), exist_ok=True)
    ip = os.path.join(HERE, 'probe', name + '.in.json'); op = os.path.join(HERE, 'probe', name + '.out.json')
    json.dump(inp, open(ip, 'w', encoding='utf-8', newline='\n'))
    pr = subprocess.run(['node', os.path.join(HERE, 'lpx_cli.js'), 'refine', ip, op], capture_output=True, text=True)
    print('source', src, 'L', cfg['L'], 'classes', [round(c, 4) for c in classes], 'counts', [cls.count(k) for k in range(len(classes))])
    print(pr.stdout.strip(), pr.stderr.strip()[:500])
if __name__ == '__main__':
    main()
