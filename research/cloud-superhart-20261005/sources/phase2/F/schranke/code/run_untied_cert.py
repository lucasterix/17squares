"""Interval-consistent UNTIED pattern LP (progressive widths), export and exact verification.

Pattern spec JSON: {"name", "classes": [{"name", "n", "boxes": [[x0,x1,y0,y1] rational strings, T-units]}]}
class 0 is maximised.  Usage:
  KEEP=keep_orbits.pkl python3 run_untied_cert.py spec.json 1/300,1/1500 [scale]
"""
import sys, os, json, time, pickle
from fractions import Fraction as F
import numpy as np
from interval_lp import make_intervals
from untied_lp import untied_systems, UntiedClassLP

T = F(4675530093604551, 10**15)
LNAT = F(4613, 1000)
THI = F(20711, 50000)


def float_classes(spec):
    return [dict(n=c['n'], boxes=[tuple(float(F(v)) for v in b) for b in c['boxes']]) for c in spec['classes']]


def run(spec, widths, keep=None, verbose=True, seed_rows=None):
    L = float(T)
    S, Sm, parent = untied_systems(L, keep)
    classes = float_classes(spec)
    rows = list(seed_rows or [])
    rng = np.random.default_rng(0)
    lp = None
    for stage, width in enumerate(widths):
        ivs = make_intervals(0, THI, width)
        lp = UntiedClassLP(S, Sm, L, classes, ivs)
        th = np.array([iv['theta'] for iv in lp.ivs])
        if not rows:
            for ci, cl in enumerate(classes):
                for box in cl['boxes']:
                    for _ in range(150):
                        k = rng.integers(len(lp.ivs)); iv = lp.ivs[k]; r = iv['rf']
                        sgn = 1 if rng.random() < 0.5 else -1
                        x0, x1, y0, y1 = max(r, box[0]), min(L - r, box[1]), max(r, box[2]), min(L - r, box[3])
                        if x0 <= x1 and y0 <= y1:
                            rows.append((ci, (rng.uniform(x0, x1), rng.uniform(y0, y1), sgn * iv['theta'])))
        for ci, (x, y, t) in rows:
            k = int(np.argmin(np.abs(th - abs(t))))
            iv = lp.ivs[k]
            lp.add_row(ci, (x, y, np.sign(t) * iv['theta'] if t != 0 else iv['theta']), iv['b'])
        t0 = time.time()
        M = lp.loop(verbose=verbose, K=3, every=5)
        print(f'STAGE {stage} width {width} max class0 mass {M:.6f} need {spec["classes"][0]["n"]} G {np.round(lp.G, 4)} rows {lp.nrows} time {time.time()-t0:.0f}', flush=True)
        rows = [(ci, p) for (ci, p, b) in lp.placements]
    return S, lp, M, rows


def export(spec, S, lp, width, scale, out):
    A = LNAT / T
    ws = [0] * S.nsites; wr = [0] * S.ntrig
    for u, (kind, gi) in enumerate(S.gidx):
        v = int(np.floor(max(lp.w[u], 0.0) * scale))
        if kind == 'pt':
            ws[gi] = v
        else:
            wr[gi] = v
    import exact_class_verify as ev
    base = json.load(open(os.path.join(ev.KSRC, '..', 'certificate.json')))
    import verify_untied as vu
    data, mdata, M = vu.untied_data(base, ws, wr)
    entries = []
    for iv in make_intervals(0, THI, width):
        t, B, H = ev.native_interval(iv['a'], iv['b'], A)
        entries.append([str(iv['a']), str(iv['b']), str(t), str(B)])
    cert = dict(description=spec.get('description', ''), target=str(T), A=str(A), r_denominator=10**10, weight_scale=scale,
                base_certificate_sha256='280af3d46150ca990917d714d83ee73baf4e6c45a0563090bf35588fb22de6e5',
                site_weights=ws, rule_weights=wr, budget_units=M, chain_end=str(THI), entries=entries,
                classes=[dict(name=c['name'], boxes=c['boxes']) for c in spec['classes']],
                profile=[c['n'] for c in spec['classes']])
    json.dump(cert, open(out, 'w'))
    return out


if __name__ == '__main__':
    spec = json.load(open(sys.argv[1]))
    widths = [F(s) for s in sys.argv[2].split(',')]
    scale = int(float(sys.argv[3])) if len(sys.argv) > 3 else 10**9
    keep = set(pickle.load(open(os.environ['KEEP'], 'rb'))) if os.environ.get('KEEP') else None
    S, lp, M, rows = run(spec, widths, keep)
    stem = sys.argv[1].replace('.json', '')
    need = spec['classes'][0]['n']
    pickle.dump({'w': lp.w, 'G': lp.G, 'M': M, 'gidx': S.gidx, 'rows': rows}, open(stem + '_ulp.pkl', 'wb'))
    print('RESULT', stem, 'max class0 mass %.6f need %d margin %+.6f' % (M, need, M - need), flush=True)
    if M < need:
        out = export(spec, S, lp, widths[-1], scale, stem + '_ucert.json')
        import subprocess
        base = os.path.join(os.environ['KLEDDAMAG_SRC'], '..', 'certificate.json')
        r = subprocess.run([sys.executable, 'verify_untied.py', out, base], capture_output=True, text=True)
        open(stem + '_uverify.json', 'w').write(r.stdout + r.stderr[-2000:])
        try:
            st = json.loads(r.stdout)['status']
        except Exception:
            st = 'ERROR ' + r.stderr[-300:]
        print('EXACT', stem, st, flush=True)
