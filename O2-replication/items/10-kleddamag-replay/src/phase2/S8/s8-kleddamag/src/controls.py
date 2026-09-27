# controls.py -- negative controls for the S8 re-check (own code).
# Data: Kleddamag v1.1.0 certificate (MIT, Copyright (c) 2026 Kleddamag and contributors).
# Builds tampered copies of the certificate and runs BOTH verifiers (path A: verify_a.py,
# path B: pathb.py --static) on each as subprocesses; records exit codes and reasons.
import sys, os, json, copy, subprocess, hashlib
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cert_a import load, expand_sites, parse_rules, budget_and_d4, interval_rows, d4_images
from engine_a import Engine, envelope_poly

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = sys.executable
OUT = os.path.join(HERE, 'out', 'controls')
os.makedirs(OUT, exist_ok=True)


def active_images_at_argmin(eng, S, images, row, L):
    mins, info = eng.min_over_polys(row['t'], row['B'], [envelope_poly(row['r'], L)])
    slab, cell = info['argmin'][0]
    xg, yg, G = info['xg'], info['yg'], info['G']
    uc2 = xg[slab] + xg[slab + 1]
    vc2 = yg[cell] + yg[cell + 1]
    half = G['half']
    cap = set()
    for i, (u, v) in enumerate(zip(G['U'], G['V'])):
        if abs(2 * u - uc2) <= 2 * half and abs(2 * v - vc2) <= 2 * half:
            cap.add(eng.used[i])
    tot = 0
    act = []
    for n_, rec in enumerate(images):
        oi, sites, kind, coeff, k, winsets, w = rec
        X = sum(1 << j for j, s in enumerate(sites) if s in cap)
        if kind == 'win':
            f = any(all(X >> j & 1 for j in W) for W in winsets)
        else:
            f = sum(coeff[j] for j in range(len(sites)) if X >> j & 1) >= k
        if f:
            tot += w
            act.append((oi, n_, w, kind))
    return mins[0], tot, act, cap


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=470)
    last = p.stdout.strip().splitlines()[-1] if p.stdout.strip() else p.stderr.strip()[-300:]
    return p.returncode, last


def main():
    cert_path = os.path.join(HERE, 'data', 'certificate.json')
    cert, sha = load(cert_path)
    S = expand_sites(cert)
    images = parse_rules(cert, S)
    L = Fr(cert['L'])
    rows = interval_rows(cert)
    full = [json.loads(l) for l in open(os.path.join(HERE, 'out', 'pathA_full_T464002.jsonl')) if '"interval"' in l]
    gamma = min(r['min'] for r in full)
    kb = min(r['idx'] for r in full if r['min'] == gamma)
    eng = Engine(S, images)
    m, tot, act, cap = active_images_at_argmin(eng, S, images, rows[kb], L)
    assert m == gamma == tot, (m, gamma, tot)
    act_orbits = sorted({a[0] for a in act if a[2] > 0})
    report = dict(binding_interval=kb, gamma=gamma, charge_at_argmin=tot, n_active_images=len(act),
                  active_orbits=act_orbits, n_captured=len(cap))
    ctrl = []

    def emit(name, c, expect_reject=True, extra_intervals=None, note=''):
        path = os.path.join(OUT, 'tampered_' + name + '.json')
        raw = json.dumps(c).encode()
        open(path, 'wb').write(raw)
        cmdA = [PY, os.path.join(HERE, 'src', 'verify_a.py'), '--cert', path]
        cmdA += ['--intervals', extra_intervals] if extra_intervals else ['--static-only']
        ea, ra = run(cmdA)
        eb, rb = run([PY, os.path.join(HERE, 'src', 'pathb.py'), '--static', '--cert', path])
        rec = dict(name=name, sha256=hashlib.sha256(raw).hexdigest(), note=note, pathA_exit=ea, pathA=ra,
                   pathB_static_exit=eb, pathB=rb, expect_reject=expect_reject)
        ctrl.append(rec)
        print(json.dumps(rec), flush=True)

    # (0) untampered copy must pass both
    emit('none_control', copy.deepcopy(cert), expect_reject=False, note='unmodified certificate (positive control)')
    # (a) weight +1 in an orbit active at the binding interval minimiser
    oa = act_orbits[0]
    c = copy.deepcopy(cert)
    c['threshold_orbits'][oa]['weight'] += 1
    emit('weight_plus1', c, note='orbit %d weight +1 (active at binding interval %d); declared budget unchanged' % (oa, kb))
    # (a2) consistent variant: budget_units updated -> static checks must PASS (it is a legal certificate);
    #      we then report its binding-interval minimum (sensitivity of the sweep)
    S2 = expand_sites(c)
    im2 = parse_rules(c, S2)
    M2 = budget_and_d4(c, S2, im2)['M']
    c2 = copy.deepcopy(c)
    c2['budget_units'] = M2
    eng2 = Engine(S2, im2)
    m2, info2 = eng2.min_over_polys(rows[kb]['t'], rows[kb]['B'], [envelope_poly(rows[kb]['r'], L)])
    report['weight_plus1_consistent'] = dict(orbit=oa, M_new=M2, dM=M2 - cert['budget_units'],
                                             binding_min_new=m2[0], dmin=m2[0] - gamma,
                                             surplus_on_this_interval=17 * m2[0] - M2)
    emit('weight_plus1_consistent_budget', c2, expect_reject=False,
         note='same as weight_plus1 but budget_units = recomputed M (legal certificate; static pass expected)')
    # (b) delete one site: remove the point orbit of a site used by the active orbit
    site0 = images[[a[1] for a in act if a[0] == oa][0]][1][0]
    porb = S['orbit_of_site'][site0]
    c = copy.deepcopy(cert)
    del c['point_orbits'][porb]
    emit('delete_site', c, note='point orbit %d (site %d of orbit %d) deleted' % (porb, site0, oa))
    # (c) break one winning-subset intersection
    win_orbits = [i for i, e in enumerate(cert['threshold_orbits']) if 'winning_masks' in e]
    wo = [o for o in act_orbits if o in win_orbits]
    wo = wo[0] if wo else win_orbits[0]
    e = cert['threshold_orbits'][wo]
    n = len(e['sets'][0])
    masks = list(e['winning_masks'])
    done = False
    for i1 in range(len(masks)):
        for i2 in range(len(masks)):
            if i1 == i2:
                continue
            comp = [j for j in range(n) if not masks[i2] >> j & 1]
            for size in range(1, len(comp) + 1):
                cand = sum(1 << j for j in comp[:size])
                if cand not in masks:
                    masks2 = list(masks)
                    masks2[i1] = cand
                    done = True
                    break
            if done:
                break
        if done:
            break
    c = copy.deepcopy(cert)
    c['threshold_orbits'][wo]['winning_masks'] = masks2
    emit('break_intersection', c, note='orbit %d: mask #%d replaced by %d, disjoint from mask #%d' % (wo, i1, cand, i2))
    # (d) drop one D4 image (and a variant with consistent budget so only the D4 check can catch it)
    c = copy.deepcopy(cert)
    dropped = c['threshold_orbits'][oa]['sets'].pop()
    emit('drop_d4_image', c, note='orbit %d: image %s dropped' % (oa, dropped))
    S3 = expand_sites(c)
    try:
        im3 = parse_rules(c, S3)
        M3 = sum(r[6] * (1 if r[2] == 'win' else sum(r[3]) // r[4]) for r in im3)
        c3 = copy.deepcopy(c)
        c3['budget_units'] = M3
        emit('drop_d4_image_consistent_budget', c3, note='as drop_d4_image, budget_units recomputed (only D4 check can reject)')
    except Exception as ex:
        report['drop_d4_consistent_error'] = repr(ex)
    # (e) remove one interval (the binding one; if it is the last, the previous one)
    c = copy.deepcopy(cert)
    kk = kb if kb < len(c['entries']) - 1 else kb - 1
    del c['entries'][kk]
    emit('remove_interval', c, note='entry %d removed' % kk)
    c = copy.deepcopy(cert)
    del c['entries'][-1]
    emit('remove_last_interval', c, note='last entry removed (coverage short of sqrt2-1)')
    # (f) core not strict: enlarge B of the binding interval to A
    c = copy.deepcopy(cert)
    c['entries'][kb][3] = cert['A']
    emit('core_not_strict', c, note='entry %d: B := A' % kb)
    # (g) declared minimum above the true binding minimum -> only the sweep can reject
    c = copy.deepcopy(cert)
    c['minimum_units'] = gamma + 1
    emit('declared_min_too_high', c, extra_intervals=str(kb),
         note='minimum_units := Gamma+1; verify_a sweeps interval %d and must reject' % kb)
    report['controls'] = ctrl
    report['all_expected'] = all(((r['pathA_exit'] != 0) == r['expect_reject']) for r in ctrl) and \
        all(((r['pathB_static_exit'] != 0) == r['expect_reject']) for r in ctrl if r['name'] != 'declared_min_too_high')
    json.dump(report, open(os.path.join(OUT, 'controls_report.json'), 'w'), indent=1)
    print(json.dumps({k: v for k, v in report.items() if k != 'controls'}))


if __name__ == '__main__':
    main()
