"""Progressive interval LP for a D4-invariant class profile, export of an exact certificate
and exact verification (verify_classprofile.py).

spec JSON: {"name":..., "classes":[{"name","n","box":[x0,x1,y0,y1] (rational strings, T-units),
            "t0","t1" (half-angle tangent chain, rational strings), "coverage": text}], ...}
Class 0 is maximised.  Usage:
  python3 run_classprofile.py spec.json 1/300,1/1500 [scale]
"""
import sys, os, json, time, pickle
from fractions import Fraction as F
import numpy as np
from kopt import scaled_system
from interval_lp import make_intervals
from interval_class_lp import IntervalClassLP

T = F(4675530093604551, 10**15)
LNAT = F(4613, 1000)


def build_classes(spec, width):
    out = []
    for c in spec['classes']:
        box = [float(F(v)) for v in c['box']]
        ivs = make_intervals(F(c['t0']), F(c['t1']), width)
        out.append(dict(n=c['n'], box=tuple(box), intervals=ivs))
    return out


def run(spec, widths, verbose=True):
    osys, orbs = scaled_system(float(T))
    rows = []
    rng = np.random.default_rng(0)
    lp = None
    for stage, width in enumerate(widths):
        classes = build_classes(spec, width)
        lp = IntervalClassLP(osys, float(T), classes)
        thetas = [np.array([iv['theta'] for iv in cl['intervals']]) for cl in classes]
        if not rows:
            for ci, cl in enumerate(classes):
                x0, x1, y0, y1 = cl['box']
                for _ in range(300):
                    iv = cl['intervals'][rng.integers(len(cl['intervals']))]; r = iv['rf']
                    lo_x, hi_x = max(r, x0), min(float(T) - r, x1); lo_y, hi_y = max(r, y0), min(float(T) - r, y1)
                    if lo_x <= hi_x and lo_y <= hi_y:
                        rows.append((ci, (rng.uniform(lo_x, hi_x), rng.uniform(lo_y, hi_y), iv['theta'])))
        for ci, (x, y, t) in rows:
            k = int(np.argmin(np.abs(thetas[ci] - t)))
            iv = classes[ci]['intervals'][k]
            lp.add_row(ci, (x, y, iv['theta']), iv['b'])
        t0 = time.time()
        M = lp.loop(verbose=verbose, K=3)
        print(f'STAGE {stage} width {width} max class0 mass {M:.6f} need {spec["classes"][0]["n"]} G {np.round(lp.G, 5)} rows {lp.nrows} time {time.time()-t0:.0f}', flush=True)
        rows = [(ci, p) for (ci, p, b) in lp.placements]
    return lp, M


def export(spec, lp, width, scale, out, extra=None):
    """extra: None (base orbit system) or the representatives (X, Y) of the extra CG point orbits (native integers,
    cg_cert.check_doc), whose weights are lp.w[NB:] (NB = number of base orbits): they are appended AFTER the base
    point orbits (the threshold orbits keep their site indices) and counted in 'extra_point_orbits'."""
    import exact_class_verify as ev
    base = json.load(open(os.path.join(ev.KSRC, '..', 'certificate.json')))
    cc = ev.integer_weights_from_orbits(base, lp.w, scale)
    if extra is not None:
        nb = len(base['point_orbits']) + len(base['threshold_orbits'])
        assert len(extra) >= 1 and len(lp.w) == nb + len(extra), 'extra orbits / weight vector length'
        for j, (X, Y) in enumerate(extra):
            cc['point_orbits'].append([int(X), int(Y), int(np.floor(max(lp.w[nb + j], 0.0) * scale))])
    points, pw, triggers, tw, D = ev.expand_noassert(cc)
    M = ev.budget_of(points, pw, triggers, tw)
    A = LNAT / T
    classes = []
    for c in spec['classes']:
        entries = []
        for iv in make_intervals(F(c['t0']), F(c['t1']), width):
            t, B, H = ev.native_interval(iv['a'], iv['b'], A)
            entries.append([str(iv['a']), str(iv['b']), str(t), str(B)])
        classes.append(dict(name=c['name'], box=c['box'], chain_start=c['t0'], chain_end=c['t1'], entries=entries,
                            coverage=c.get('coverage', '')))
    cert = dict(description=spec.get('description', ''), target=str(T), A=str(A), r_denominator=10**10, weight_scale=scale,
                base_certificate_sha256='280af3d46150ca990917d714d83ee73baf4e6c45a0563090bf35588fb22de6e5',
                coordinate_denominator=cc['coordinate_denominator'], L=cc['L'],
                point_orbits=cc['point_orbits'], threshold_orbits=cc['threshold_orbits'], budget_units=M,
                classes=classes, profile=[c['n'] for c in spec['classes']])
    if extra is not None:
        cert['extra_point_orbits'] = len(extra)
    json.dump(cert, open(out, 'w'))
    return out


if __name__ == '__main__':
    spec = json.load(open(sys.argv[1]))
    widths = [F(s) for s in sys.argv[2].split(',')]
    scale = int(float(sys.argv[3])) if len(sys.argv) > 3 else 10**9
    lp, M = run(spec, widths)
    stem = sys.argv[1].replace('.json', '')
    pickle.dump({'w': lp.w, 'G': lp.G, 'M': M}, open(stem + '_lp.pkl', 'wb'))
    need = spec['classes'][0]['n']
    print('RESULT', stem, 'max class0 mass %.6f need %d margin %+.6f' % (M, need, M - need), flush=True)
    if M < need:
        out = export(spec, lp, widths[-1], scale, stem + '_cert.json')
        import subprocess
        base = os.path.join(os.environ['KLEDDAMAG_SRC'], '..', 'certificate.json')
        r = subprocess.run([sys.executable, 'verify_classprofile.py', out, base], capture_output=True, text=True)
        open(stem + '_verify.json', 'w').write(r.stdout)
        st = json.loads(r.stdout)['status'] if r.stdout.strip().startswith('{') else 'ERROR ' + r.stderr[-300:]
        print('EXACT', stem, st, flush=True)
