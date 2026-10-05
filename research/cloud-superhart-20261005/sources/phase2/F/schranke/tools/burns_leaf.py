"""SEMI-Burns / g10-Blatt für einen gebundenen Knoten der Burns-Äste (F/schranke/burns, 02.10.2026).

usage: source env.sh; python3 tools/burns_leaf.py --fam FAM --id NID --classes NODE.json [--total_t 300]
Ablauf (Auftrag 02.10., Stufe 2; Reihenfolge je Knoten: leer -> SEMI-Burns gebunden -> g10 -> Regel-CG/LP):
  1. Lokalisierungs-Gate: mindestens 8 Klassen (n >= 1) mit Positionsbreite <= 0,12 (max. Boxkante) und Winkelbreite
     <= 8° (bnb.k_to_deg(k1) - k_to_deg(k0)).  Sonst Status 'gate'.
  2. Erzeuger: burns/src/g1/code/leaf_cli.py (Kopie des g1-Piloten; gebundene Bildaufzählung mit n2-Nogoods, jeder
     Überlebende per SEMI-Burns-Zeuge oder SEMI-zuerst-g10-Stückbaum; Grenzen G1L_*).  Python mit python-flint/mpmath:
     $PYF (Standard: $PY).
  3. Prüfer: burns/src/sb3_bundle/code/check_tsb.py (Kopie mit den Review-Reparaturen; check_tg10 v1.1 + Pfad B) auf
     Zertifikat + Knoten, --chains-root = Erzeugerverzeichnis.  Ein Blatt gilt nur bei Exit 0 UND status PASS.
Ausgabe: Zeile 'RESULT {...}' mit status 'excluded_semiburns_tied' | 'gate' | 'leaf_fail' | 'check_fail', Pfaden,
SHA-256 von Zertifikat und Bindung, Prüferausgabe, CPU.  Dateien unter burns/certs/leaf_<FAM>_<sha16(NID)>/.
"""
import os, sys, json, time, hashlib, argparse, subprocess, resource
from fractions import Fraction as F
SDIR = os.environ['S']
B = os.path.join(SDIR, 'burns')
sys.path.insert(0, os.path.join(SDIR, 'code'))


def gate(classes):
    from bnb import k_to_deg
    pos_max = F(os.environ.get('BL_POS', '3/25'))          # 0,12
    ang_max = float(os.environ.get('BL_ANG', '8'))
    good = 0
    for c in classes:
        if int(c['n']) < 1:
            continue
        x0, x1, y0, y1 = (F(str(v)) for v in c['box'])
        if max(x1 - x0, y1 - y0) <= pos_max and k_to_deg(int(c['k1'])) - k_to_deg(int(c['k0'])) <= ang_max:
            good += 1
    return good


def cpu():
    a = resource.getrusage(resource.RUSAGE_SELF); b = resource.getrusage(resource.RUSAGE_CHILDREN)
    return a.ru_utime + a.ru_stime + b.ru_utime + b.ru_stime


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--fam', required=True); ap.add_argument('--id', required=True); ap.add_argument('--classes', required=True)
    ap.add_argument('--total_t', type=float, default=float(os.environ.get('G1L_TOTAL_T', '300')))
    a = ap.parse_args()
    c0 = cpu(); t0 = time.time()
    classes = json.load(open(a.classes))
    rec = dict(fam=a.fam, id=a.id)
    g = gate(classes)
    rec['gate_classes'] = g
    if g < int(os.environ.get('BL_MINCLS', '8')):
        rec.update(status='gate', cpu=round(cpu() - c0, 2))
        print('RESULT ' + json.dumps(rec), flush=True); return
    tag = hashlib.sha256(a.id.encode()).hexdigest()[:16]
    od = os.path.join(B, 'certs', 'leaf_%s_%s' % (a.fam, tag)); os.makedirs(od, exist_ok=True)
    nf = os.path.join(od, 'node.json'); cf = os.path.join(od, 'cert.json')
    json.dump(dict(classes=classes, id=a.id, fam=a.fam), open(nf, 'w'))
    pyf = os.environ.get('PYF', os.environ['PY'])
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', G1L_TOTAL_T=str(a.total_t))
    try:
        p = subprocess.run([pyf, os.path.join(B, 'src', 'g1', 'code', 'leaf_cli.py'), nf, cf, a.id, os.path.join(od, 'work')],
                           capture_output=True, text=True, timeout=a.total_t + 120, env=env)
        r = json.loads(p.stdout.strip().splitlines()[-1])
    except Exception as e:
        r = dict(ok=False, reason='leaf_cli: ' + repr(e)[:160])
    rec['leaf'] = {k: r.get(k) for k in ('ok', 'reason', 'nsurv', 'done', 'cpu', 'nsemi', 'ng10', 'members_in_chart', 'members_out_of_chart')}
    if not r.get('ok') or not os.path.exists(cf):
        rec.update(status='leaf_fail', cpu=round(cpu() - c0, 2), wall=round(time.time() - t0, 1))
        print('RESULT ' + json.dumps(rec), flush=True); return
    # unabhängige Prüfung (nie dem Erzeuger trauen): check_tsb mit Pfad A + B
    try:
        q = subprocess.run([pyf, os.path.join(B, 'src', 'sb3_bundle', 'code', 'check_tsb.py'), cf, nf, '--chains-root', os.path.join(od, 'work')],
                           capture_output=True, text=True, timeout=float(os.environ.get('TSB_TIMEOUT', '1800')), env=env)
        chk = json.loads(q.stdout.strip().splitlines()[-1]); rc = q.returncode
    except Exception as e:
        chk = dict(status='ERROR', err=repr(e)[:160]); rc = -1
    json.dump(dict(check=chk, exit=rc), open(os.path.join(od, 'check_out.json'), 'w'))
    sha_c = hashlib.sha256(open(cf, 'rb').read()).hexdigest()
    rec.update(cert=os.path.relpath(cf, SDIR), node=os.path.relpath(nf, SDIR), cert_sha256=sha_c, binding_sha256=r.get('binding_sha256'),
               check=dict(exit=rc, status=chk.get('status'), nogoods=chk.get('nogoods'), semi=chk.get('semi'), chains=chk.get('chains')))
    ok = rc == 0 and chk.get('status') == 'PASS' and chk.get('cert_sha256', sha_c) == sha_c
    rec.update(status='excluded_semiburns_tied' if ok else 'check_fail', cpu=round(cpu() - c0, 2), wall=round(time.time() - t0, 1))
    print('RESULT ' + json.dumps(rec), flush=True)


if __name__ == '__main__':
    main()
