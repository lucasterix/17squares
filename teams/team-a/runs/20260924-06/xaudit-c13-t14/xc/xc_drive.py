"""xc_drive.py -- bookkeeping driver: runs xc_cert.py on the listed roots, each invocation limited to
BUDGET seconds (checkpoint + resume), until every listed root is CLOSED or OPEN.  Appends to LOG.
usage: python3 xc_drive.py BOXSPEC ROOTS(comma) OUTDIR LOG [mode] [grid] [budget]"""
import sys, os, json, subprocess, time
HERE = os.path.dirname(os.path.abspath(__file__))
spec, roots, outdir, log = sys.argv[1], [int(x) for x in sys.argv[2].split(',')], sys.argv[3], sys.argv[4]
mode = sys.argv[5] if len(sys.argv) > 5 else 'fold'
grid = sys.argv[6] if len(sys.argv) > 6 else 'A'
budget = sys.argv[7] if len(sys.argv) > 7 else '900'
os.makedirs(outdir, exist_ok=True)
tag = spec.replace('/', 'o').replace(':', '-').replace(',', '_')
def say(m):
    with open(log, 'a') as f:
        f.write(time.strftime('%H:%M:%S ') + m + '\n')
for r in roots:
    out = os.path.join(outdir, '%s__%s_%s_r%02d.json' % (tag, mode, grid, r))
    while True:
        p = subprocess.run(['/opt/homebrew/bin/python3', os.path.join(HERE, 'xc_cert.py'), spec, str(r), out, budget, mode, grid],
                           capture_output=True, text=True)
        line = (p.stdout.strip().splitlines() or ['(no output) ' + p.stderr[-500:]])[-1]
        say(line)
        try:
            st = json.load(open(out))['status']
        except Exception:
            say('ERROR reading ' + out); st = 'ERROR'
        if st != 'CHECKPOINT':
            break
say('DRIVER DONE %s roots %s' % (spec, roots))
