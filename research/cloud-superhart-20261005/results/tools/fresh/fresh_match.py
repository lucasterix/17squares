"""Abgleich einer frischen Blattprüfung (Cloud-Lauf 05.10.2026): Python- und JS-Prüfer PASS, gleicher Überschuss, gleiche
Klassenminima, SHA-256 der JS-Eingabe, Ziel T exakt, und die Zertifikatsklassen stimmen EXAKT mit den Klassen des Knotens im
Baum überein (dieselbe Bindung wie tools/tree_certify.cert_ok).  Schreibt <b>_fresh.json; liest keine historischen Quittungen.
usage: python fresh_match.py TREE FAM NID TAG"""
import os, sys, json, hashlib
from fractions import Fraction as F
tree_dir, fam, nid, tag = sys.argv[1:5]
W = os.environ['CLOUD_WORK']; S = os.path.join(os.environ['CLOUD_RUNTIME'], 'phase2/F/schranke', tree_dir)
sys.path.insert(0, os.path.join(S, 'code'))
import tbnb_certify as tc
chain = tc.full_chain()
OUT = os.path.join(W, 'fresh', tree_dir); b = '%s_%s_%s' % (fam, nid, tag)
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def tsec(p):
    try:
        u, s = open(p).read().split(); return round(float(u) + float(s), 1)
    except Exception: return None
rep = dict(base=b, tree=tree_dir, node=nid, tag=tag, kind='fresh_charge_leaf_check')
try:
    v = json.load(open(os.path.join(OUT, b + '_verify.json'))); j = json.load(open(os.path.join(OUT, b + '_js_out.json')))
    c = json.load(open(os.path.join(OUT, b + '_cert.json')))
    tree = json.load(open(os.path.join(S, 'state', 'tree_%s_%s.json' % (fam, '.'.join(nid.split('.')[:2])))))
    nd = tree['nodes'][nid]
    want = sorted((tuple(str(F(x)) for x in k['box']), str(chain[k['k0']][0]), str(chain[k['k1'] - 1][1]), k['n'])
                  for k in nd['classes'] if k['n'] >= 1)
    got = sorted((tuple(str(F(x)) for x in k['box']), str(F(k['chain_start'])), str(F(k['chain_end'])), int(n))
                 for k, n in zip(c['classes'], c['profile']))
    rep.update(python=v.get('status'), js=j.get('status'), surplus=v.get('surplus'), js_surplus=j.get('surplus'),
               class_minima_equal=[int(x) for x in j['class_minima']] == [x['gamma'] for x in v['classes']],
               js_input_sha_ok=j.get('certificate_sha256') == sha(os.path.join(OUT, b + '_cert_js.json')),
               target_ok=F(c['target']) == F(4675530093604551, 10 ** 15), classes_bind_node=(want == got),
               tree_status=nd['status'], tree_final_tag=nd.get('final_tag'),
               cert_sha256=sha(os.path.join(OUT, b + '_cert.json')), state_sha256=sha(os.path.join(S, 'state', b + '.pkl')),
               cpu_s=dict(compact=tsec(os.path.join(OUT, b + '_t_compact')), export=tsec(os.path.join(OUT, b + '_t_export')),
                          python=tsec(os.path.join(OUT, b + '_t_py')), js=tsec(os.path.join(OUT, b + '_t_js'))))
    hist = os.path.join(S, 'certs', b + '_cert.json')
    rep['historical_cert_sha256_equal'] = (sha(hist) == rep['cert_sha256']) if os.path.exists(hist) else None
    ok = (rep['python'] == 'PASS' and rep['js'] == 'PASS' and int(rep['surplus']) == int(rep['js_surplus']) and int(rep['surplus']) > 0
          and rep['class_minima_equal'] and rep['js_input_sha_ok'] and rep['target_ok'] and rep['classes_bind_node']
          and rep['tree_status'] == 'excluded' and rep['tree_final_tag'] == tag)
    rep['status'] = 'PASS_FRESH_EXACT' if ok else 'FAIL'
except Exception as e:
    rep['status'] = 'ERROR'; rep['error'] = repr(e)[:400]
json.dump(rep, open(os.path.join(OUT, b + '_fresh.json'), 'w'), indent=1)
print('%-40s %s surplus %s py %s js %s bind %s hist_sha_eq %s cpu %s' % (b, rep['status'], rep.get('surplus'), rep.get('python'), rep.get('js'),
      rep.get('classes_bind_node'), rep.get('historical_cert_sha256_equal'), rep.get('cpu_s')), flush=True)
