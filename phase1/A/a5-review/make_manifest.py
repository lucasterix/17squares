"""a5: SHA-256 manifest of own files and of the external inputs whose hashes were checked in this review."""
import hashlib, json, os, time
D = os.path.dirname(os.path.abspath(__file__))
A = os.path.dirname(D)
def h(p):
    s = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            s.update(b)
    return s.hexdigest(), os.path.getsize(p)
own = {}
for root, dirs, files in os.walk(D):
    dirs[:] = [d for d in dirs if d != '__pycache__']
    for fn in sorted(files):
        p = os.path.join(root, fn); rel = os.path.relpath(p, D)
        if rel != 'MANIFEST.json' and not fn.endswith('.pyc'):
            hh, n = h(p); own[rel] = dict(sha256=hh, bytes=n)
ext_list = ['a4-lemmas/local_e1.tex', 'a1b-chartBprime/MANIFEST.json', 'a1b-chartBprime/certs_Bprime.json',
            'a1b-chartBprime/CHART_Bprime.md', 'a2-radius/MANIFEST.json', 'a2-radius/a2_radius_Bp.tex',
            'a2-radius/a2common.py', 'a2-radius/bootstrap_eps0_1_d1_100.json',
            'a2-radius/bootstrap_2s_eps6741_1000000_d1_125.json', 'a2-radius/bootstrap_2s_eps6_1000_d1_100.json',
            'a2-radius/check_a2_final.log', 'a4b-slot-exact/MANIFEST.json', 'a4b-slot-exact/slot_exact.tex',
            'a4b-slot-exact/cert_bb_rho0.01_L5.npz', 'a4b-slot-exact/cert_slot_rho0.01_L5.npz',
            'a3-checker/MANIFEST.json', 'a3-checker/STATE.md', 'a3-checker/logs/final/exit_codes.txt',
            'a3-checker/logs/final/slot_rho0.01_L5.log', '../shared/e1_exact.json']
ext = {}
for r in ext_list:
    p = os.path.normpath(os.path.join(A, r))
    hh, n = h(p); ext[p] = dict(sha256=hh, bytes=n)
json.dump(dict(label='a5-adversarial-review', created=time.strftime('%Y-%m-%d %H:%M:%S %Z'), files=own,
               external_inputs=ext), open(os.path.join(D, 'MANIFEST.json'), 'w'), indent=1)
print('own files', len(own), 'external', len(ext))
