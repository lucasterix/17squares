"""Baumverzeichnis mit einer Wurzel-Rundenkette füllen (F/schranke, 03.10.2026).
Kopiert s0 und die Rundenzustände in Reihenfolge als <FAM>_<RID>_PR1..PRk.pkl nach DIR/state (der Baumtreiber übernimmt
vorhandene Runden und rechnet ab PR(k+1) weiter).  usage: python3 tools/ft_seed.py FAM RID DIR S0.pkl PR_a.pkl PR_b.pkl ..."""
import os, sys, shutil, pickle
fam, rid, d, s0 = sys.argv[1:5]; chain = sys.argv[5:]
os.makedirs(os.path.join(d, 'state'), exist_ok=True)
shutil.copy2(s0, os.path.join(d, 'state', '%s_%s_s0.pkl' % (fam, rid)))
for k, f in enumerate(chain, 1):
    st = pickle.load(open(f, 'rb'))
    assert st['meta']['fam'] == fam and st['meta']['id'] == rid, (f, st['meta'].get('fam'), st['meta'].get('id'))
    shutil.copy2(f, os.path.join(d, 'state', '%s_%s_PR%d.pkl' % (fam, rid, k)))
    print('PR%d <- %s (Lücke %+.4f)' % (k, f, st['vertex']['M'] - st['meta']['need']))
