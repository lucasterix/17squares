"""Fine-interval LP + exact certificate for one class node (untied, per-class tilt ranges).

node JSON: {"classes":[{name, n, boxes:[[x0,x1,y0,y1] floats or rational strings (unit units,
side T)], tilt:[t0,t1] deg (optional), signs:[+1,-1] (optional)}], "description": ...}
Tilt bounds are rationalized as half-angle tangents with denominator 10^6 (45 deg -> 20711/50000);
adjacent classes use identical rational boundaries, so their chains meet exactly.
Box coordinates given as floats are rationalized with denominator 10^6 (outward rounding is
NOT needed: the certificate's classes are exactly the rational boxes it states).
Usage: KEEP=... python3 certify_node.py node.json [width]"""
import sys, os, json, time, pickle, math, subprocess
from fractions import Fraction as F
import numpy as np
from interval_lp import make_intervals
from untied_lp import untied_systems, UntiedClassLP

T = F(4675530093604551, 10**15); LNAT = F(4613, 1000); THI = F(20711, 50000)


def tq(deg):
    if deg >= 45:
        return THI
    if deg <= 0:
        return F(0)
    return F(round(math.tan(math.radians(deg) / 2) * 10**6), 10**6)


def rat(v):
    return F(v) if isinstance(v, str) else F(round(v * 10**6), 10**6)


def main():
    spec = json.load(open(sys.argv[1]))
    width = F(sys.argv[2]) if len(sys.argv) > 2 else F(1, 6000)
    stem = sys.argv[1].replace('.json', '')
    keep = set(pickle.load(open(os.environ['KEEP'], 'rb'))) if os.environ.get('KEEP') else None
    Lf = float(T)
    S, Sm, parent = untied_systems(Lf, keep)
    classes = []; cert_classes = []
    for c in spec['classes']:
        t0, t1 = c.get('tilt', [0, 45]); a, b = tq(t0), tq(t1)
        ivs = make_intervals(a, b, width)
        signs = c.get('signs', [1, -1])
        rboxes = [[rat(v) for v in bx] for bx in c['boxes']]
        classes.append(dict(n=c['n'], boxes=[tuple(float(v) for v in bx) for bx in rboxes], ivs=ivs,
                            mirrors=tuple(s < 0 for s in signs)))
        cert_classes.append(dict(name=c['name'], boxes=[[str(v) for v in bx] for bx in rboxes],
                                 tilt_half_tan=[str(a), str(b)], signs=signs))
    lp = UntiedClassLP(S, Sm, Lf, classes, classes[0]['ivs'])
    rng = np.random.default_rng(0)
    for ci, cl in enumerate(classes):
        for box in cl['boxes']:
            for _ in range(100):
                iv = cl['ivs'][rng.integers(len(cl['ivs']))]; r = iv['rf']
                mir = cl['mirrors'][rng.integers(len(cl['mirrors']))]
                x0, x1, y0, y1 = max(r, box[0]), min(Lf - r, box[1]), max(r, box[2]), min(Lf - r, box[3])
                if x0 <= x1 and y0 <= y1:
                    lp.add_row(ci, (rng.uniform(x0, x1), rng.uniform(y0, y1), (-1 if mir else 1) * iv['theta']), iv['b'])
    t0 = time.time()
    M = lp.loop_fast(verbose=True, every=20)
    need = spec['classes'][0]['n']
    print('FINE', stem, 'max class0 mass %.6f need %d margin %+.6f time %.0f' % (M, need, M - need, time.time() - t0), flush=True)
    if M >= need:
        print('RESULT', stem, 'not excluded', flush=True)
        return
    # export
    import exact_class_verify as ev
    A = LNAT / T; scale = 10**9
    ws = [0] * S.nsites; wr = [0] * S.ntrig
    for u, (kind, gi) in enumerate(S.gidx):
        v = int(np.floor(max(lp.w[u], 0.0) * scale))
        if kind == 'pt':
            ws[gi] = v
        else:
            wr[gi] = v
    base = json.load(open(os.path.join(ev.KSRC, '..', 'certificate.json')))
    import verify_untied as vu
    data, mdata, Mb = vu.untied_data(base, ws, wr)
    for cc, c in zip(cert_classes, spec['classes']):
        a, b = F(cc['tilt_half_tan'][0]), F(cc['tilt_half_tan'][1])
        entries = []
        for iv in make_intervals(a, b, width):
            t, B, H = ev.native_interval(iv['a'], iv['b'], A)
            entries.append([str(iv['a']), str(iv['b']), str(t), str(B)])
        cc['chains'] = [dict(mirror=(s < 0), start=str(a), end=str(b), entries=entries) for s in cc['signs']]
    cert = dict(description=spec.get('description', ''), target=str(T), A=str(A), r_denominator=10**10, weight_scale=scale,
                base_certificate_sha256='280af3d46150ca990917d714d83ee73baf4e6c45a0563090bf35588fb22de6e5',
                site_weights=ws, rule_weights=wr, budget_units=Mb, chain_end=str(THI), entries=[],
                classes=cert_classes, profile=[c['n'] for c in spec['classes']])
    out = stem + '_ncert.json'
    json.dump(cert, open(out, 'w'))
    base_path = os.path.join(os.environ['KLEDDAMAG_SRC'], '..', 'certificate.json')
    r = subprocess.run([sys.executable, 'verify_untied2.py', out, base_path], capture_output=True, text=True)
    open(stem + '_nverify.json', 'w').write(r.stdout + r.stderr[-2000:])
    try:
        v = json.loads(r.stdout); st = v['status']; sp = v['surplus']
    except Exception:
        st = 'ERROR ' + r.stderr[-300:]; sp = None
    print('EXACT', stem, st, 'surplus', sp, 'time', round(time.time() - t0), flush=True)


main()
