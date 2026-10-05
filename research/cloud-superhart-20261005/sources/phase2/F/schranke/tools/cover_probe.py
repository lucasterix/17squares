"""Überdeckungs-Probe (F/schranke, 02.10.2026): Kern- und Überdeckungsknoten eines Knotens auswerten.  NUMERISCH.

usage: source env.sh; python3 tools/cover_probe.py --classes NODE.json --fam FAM --from STATE.pkl --specs SPECS.json --out OUT [--par 6]
SPECS: Liste von {"name": .., "narrow": [[KLASSE, d0, d1], ...], "cover": [[KLASSE, d0, d1, m], ...],
                   "bands": [[KLASSE, [g0, g1, ..., gk], [c1, ..., ck]], ...]} (Grad).
  bands:  Klasse in Band-Teilklassen [g_{i-1}, g_i) mit genau c_i Quadraten (Zählkind einer Kette gebundener Neigungsteilungen;
          seit 02.10. 23:45 für die Probe "Bänder zuerst an der Wurzel").
  narrow: ganze Klasse auf die Neigungen [d0, d1) verengen (Kernknoten, z. B. alle Innenquadrate in [41°, 45°]);
  cover:  m Quadrate der Klasse (Standard 1) in [d0, d1), die übrigen n − m unverändert ("mindestens m Quadrate dort").
Gültigkeit der Zerlegung (BEWIESEN, elementar): bei einer gebundenen Neigungsteilung der Klasse (n Quadrate) am Schnitt c
liegt jedes Zählkind (j unten, n − j oben) mit n − j ≥ m im Überdeckungsknoten "m oben, n − m im ganzen Bereich"; mit
denselben Gewichten w gilt Γ_unten ≥ Γ_ganz und Γ_oben = Γ_einzel, also j·Γ_unten + (n−j)·Γ_oben ≥ m·Γ_oben + (n−m)·Γ_ganz
(weil Γ_oben ≥ Γ_ganz und n − j − m ≥ 0): das Blattzertifikat des Überdeckungsknotens ist ein gewöhnliches Blattzertifikat
jedes solchen Zählkinds (exakte Minima über die engeren Klassen sind nicht kleiner).  Ergebnis je Spezifikation: Zeile 'CP {...}'.
"""
import os, sys, json, math, subprocess, argparse
from concurrent.futures import ThreadPoolExecutor
SDIR = os.environ['S']; PY = os.environ['PY']


def kidx(d):
    return 2486 if float(d) >= 45 else int(math.tan(math.radians(float(d)) / 2) * 6000)


def result(log):
    r = None
    if os.path.exists(log):
        for line in open(log):
            if line.startswith('RESULT '):
                r = json.loads(line[7:])
    return r


def build(classes, spec):
    out = []
    byname = {c.get('name'): c for c in classes}
    nar = {x[0]: (kidx(x[1]), kidx(x[2])) for x in spec.get('narrow', [])}
    cov = {}
    for x in spec.get('cover', []):
        cov.setdefault(x[0], []).append((kidx(x[1]), kidx(x[2]), int(x[3]) if len(x) > 3 else 1))
    for name in list(nar) + list(cov):
        assert name in byname, name
    bands = {x[0]: (x[1], x[2]) for x in spec.get('bands', [])}
    for name in bands:
        assert name in byname, name
    for c in classes:
        y = dict(c); nm = c.get('name')
        if nm in bands:
            gs, cs = bands[nm]
            assert len(gs) == len(cs) + 1 and sum(cs) == int(c['n']), (nm, gs, cs)
            for i, cnt in enumerate(cs):
                if cnt <= 0:
                    continue
                z = dict(c); z['k0'] = max(int(c['k0']), kidx(gs[i])); z['k1'] = min(int(c['k1']), kidx(gs[i + 1])); z['n'] = cnt
                assert z['k0'] < z['k1'], (nm, z)
                z['name'] = '%s.b%d' % (nm, i)
                out.append(z)
            continue
        if nm in nar:
            k0, k1 = nar[nm]; y['k0'] = max(int(c['k0']), k0); y['k1'] = min(int(c['k1']), k1)
            assert y['k0'] < y['k1'], (nm, y)
        rest = int(y['n'])
        for j, (k0, k1, m) in enumerate(cov.get(nm, [])):
            z = dict(y); z['k0'] = max(int(y['k0']), k0); z['k1'] = min(int(y['k1']), k1); z['n'] = m
            assert z['k0'] < z['k1'] and m <= rest, (nm, z)
            z['name'] = '%s.c%d' % (nm, j)
            out.append(z); rest -= m
        if rest > 0:
            y['n'] = rest; out.append(y)
    assert sum(c['n'] for c in out) == sum(c['n'] for c in classes)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--classes', required=True); ap.add_argument('--fam', required=True); ap.add_argument('--from', dest='src', required=True)
    ap.add_argument('--specs', required=True); ap.add_argument('--out', required=True); ap.add_argument('--par', type=int, default=6)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    classes = json.load(open(a.classes))
    env = dict(os.environ, NODE_INIT_OUTDIR=a.out)

    def run(spec):
        name = spec['name']; cl = build(classes, spec)
        cf = os.path.join(a.out, '%s.cls.json' % name); json.dump(cl, open(cf, 'w'))
        log = os.path.join(a.out, 'child_%s_%s_I0.log' % (a.fam, name))
        if not result(log):
            with open(log, 'w') as lf:
                subprocess.run(['nice', '-n', '5', '/usr/bin/time', '-v', PY, 'tools/node_init.py', '--fam', a.fam, '--id', name, '--classes', cf,
                                '--from', a.src, '--warm', 'support', '--rss_gb', '10'], stdout=lf, stderr=subprocess.STDOUT, cwd=SDIR, env=env)
        r = result(log) or {}
        rec = dict(name=name, classes=[(c.get('name'), c['n'], c['k0'], c['k1']) for c in cl], status=r.get('status'), I0=r.get('gap'),
                   M_first=r.get('M_first'), cpu=r.get('cpu'), state=r.get('state_out'))
        if r and r.get('status') != 'excluded' and r.get('gap') is not None and abs(r['gap']) < 1e-6:
            rl = os.path.join(a.out, 'renorm_%s_%s.log' % (a.fam, name))
            with open(rl, 'w') as lf:
                subprocess.run(['nice', '-n', '5', '/usr/bin/time', '-v', PY, 'tools/renorm.py', r['state_out'], '--rss_gb', '10'], stdout=lf,
                               stderr=subprocess.STDOUT, cwd=SDIR, env=env)
            rr = result(rl) or {}
            info = rr.get('renorm') or {}
            rec.update(N0=info.get('gap'), N0_status=info.get('lp_status'), N0_cls=info.get('cls'), N0_state=rr.get('state_out'))
        return rec

    with ThreadPoolExecutor(a.par) as ex:
        for rec in ex.map(run, json.load(open(a.specs))):
            print('CP ' + json.dumps(rec), flush=True)


if __name__ == '__main__':
    main()
