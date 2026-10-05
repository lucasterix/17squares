"""Grid LP (fast) -> fine interval LP (width 1/6000, strided sweeps) -> exact certificate.
Usage: python3 run_classprofile2.py spec.json [width] [scale]"""
import sys, os, json, time, pickle, math
from fractions import Fraction as F
import numpy as np
from kopt import scaled_system
from interval_lp import make_intervals
from interval_class_lp import IntervalClassLP
from capclass_lp import CapClassLP, seed
import run_classprofile as rc

T = F(4675530093604551, 10**15)

def main():
    spec = json.load(open(sys.argv[1]))
    width = F(sys.argv[2]) if len(sys.argv) > 2 else F(1, 6000)
    scale = int(float(sys.argv[3])) if len(sys.argv) > 3 else 10**9
    stem = sys.argv[1].replace('.json', '')
    L = float(T)
    osys, orbs = scaled_system(L)
    t0 = time.time()
    # phase 1: grid LP on the same classes (b = 0.4999, 0.5 deg grid inside each tilt chain)
    gcl = []
    for c in spec['classes']:
        a0 = 2 * math.degrees(math.atan(float(F(c['t0'])))); a1 = min(45.0, 2 * math.degrees(math.atan(float(F(c['t1'])))))
        n = max(3, int((a1 - a0) * 2) + 1)
        gcl.append(dict(n=c['n'], thetas=np.radians(np.linspace(a0, a1, n)), box=tuple(float(F(v)) for v in c['box'])))
    glp = CapClassLP(osys, L, gcl, [])
    seed(glp, L)
    Mg = glp.loop(price_on=False, verbose=False)
    need = spec['classes'][0]['n']
    print(f'GRID {stem} max class0 mass {Mg:.6f} need {need} margin {Mg-need:+.6f} rows {len(glp.P)} time {time.time()-t0:.0f}', flush=True)
    if Mg >= need:
        print('RESULT', stem, 'grid not excluded', flush=True); return
    # phase 2: fine intervals seeded with grid rows
    classes = rc.build_classes(spec, width)
    lp = IntervalClassLP(osys, L, classes)
    ths = [np.array([iv['theta'] for iv in cl['intervals']]) for cl in classes]
    for ci, p in zip(glp.PC, glp.P):
        x, y, t = p
        k = int(np.argmin(np.abs(ths[ci] - t))); iv = classes[ci]['intervals'][k]
        lp.add_row(ci, (x, y, iv['theta']), iv['b'])
    M = lp.loop_strided()
    print(f'FINE {stem} width {width} max class0 mass {M:.6f} need {need} margin {M-need:+.6f} G {np.round(lp.G,5)} rows {lp.nrows} time {time.time()-t0:.0f}', flush=True)
    pickle.dump({'w': lp.w, 'G': lp.G, 'M': M, 'width': width}, open(stem + '_lp.pkl', 'wb'))
    print('RESULT', stem, 'max class0 mass %.6f need %d margin %+.6f' % (M, need, M - need), flush=True)
    if M < need:
        out = rc.export(spec, lp, width, scale, stem + '_cert.json')
        import subprocess
        base = os.path.join(os.environ['KLEDDAMAG_SRC'], '..', 'certificate.json')
        r = subprocess.run([sys.executable, 'verify_classprofile.py', out, base], capture_output=True, text=True)
        open(stem + '_verify.json', 'w').write(r.stdout + r.stderr[-2000:])
        try:
            st = json.loads(r.stdout)['status']; sp = json.loads(r.stdout)['surplus']
        except Exception:
            st = 'ERROR ' + r.stderr[-300:]; sp = None
        print('EXACT', stem, st, 'surplus', sp, 'time', round(time.time() - t0), flush=True)

main()
