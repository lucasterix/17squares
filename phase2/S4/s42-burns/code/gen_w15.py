"""numbers_w15.tex for tex/sec_w15.tex: counts of cert_w15/*.jsonl, the check_w15 production log and runs/nc_w15.json."""
import json, os, re
D = os.path.abspath('..')
U = 4.675530093604550951634
FILES = [('pocket', 'cert_w15/pocket.jsonl'), ('chain', 'cert_w15/chain8.jsonl')]
st = {}
for nm, rel in FILES:
    fn = os.path.join(D, rel)
    if not os.path.exists(fn):
        continue
    r = n = c = bad = 0
    cpu = 0.0
    for line in open(fn):
        d = json.loads(line)
        r += 1
        n += len(d['tree'])
        c += sum(len(e[1]) for e in d['tree'])
        cpu += d['stats'].get('cpu_s', 0)
        bad += d['status'] != 'ok'
    st[nm] = dict(roots=r, nodes=n, certs=c, notok=bad, cpu=cpu)
chk = {}
lg = os.path.join(D, 'runs/check_w15_full.log')
if os.path.exists(lg):
    for line in open(lg):
        m = re.match(r'(\w+)\s*: b in \[([\d.]+), ([\d.]+)\] deg, nodes (\d+) leaves (\d+) node-certificates (\d+) failed (\d+) min margin over target ([-\d.e+]+) -> (\w+)', line)
        if m:
            chk[m.group(1)] = dict(nodes=int(m.group(4)), leaves=int(m.group(5)), certs=int(m.group(6)), failed=int(m.group(7)),
                                   margin=float(m.group(8)), verdict=m.group(9))
        if line.startswith('ALL VERIFIED'):
            chk['all'] = True
        m = re.match(r'exit (\d+)', line)
        if m:
            chk['exit'] = int(m.group(1))
        m = re.match(r'user ([\d.]+)', line)
        if m:
            chk['user'] = float(m.group(1))
ok = chk.get('all') and chk.get('exit') == 0 and all(st.get(k, {}).get('notok', 1) == 0 for k in ('pocket', 'chain'))
if ok:
    parts = []
    for nm in ('pocket', 'chain'):
        s, c = st[nm], chk[nm]
        parts.append('%s: %d roots, %d nodes, %d node certificates (checker %d/%d, min margin over $T_2$ %.1e)' %
                     (nm, s['roots'], s['nodes'], s['certs'], c['certs'] - c['failed'], c['certs'], c['margin']))
    txt = ('; '.join(parts) + '; second checker exit code 0, \\texttt{ALL VERIFIED (partial statement)}, %.0f\\,s CPU '
           '(\\texttt{runs/check\\_w15\\_full.log}); primary CPU %.0f\\,s.' % (chk.get('user', 0), sum(s['cpu'] for s in st.values())))
else:
    txt = '\\textbf{[w=0.15 certificate incomplete or not verified: the theorem of this section is OFFEN]}'
nc = os.path.join(D, 'runs/nc_w15.json')
ctl = ''
if os.path.exists(nc):
    r = json.load(open(nc))
    nb = sum(x['behaved'] for x in r)
    ctl = ('\\noindent Controls for the $0.15^\\circ$ certificate (\\texttt{code/nc\\_w15.py}, \\texttt{runs/nc\\_w15.json}): %d of %d '
           'behave: ' % (nb, len(r)) + '; '.join('%s (%s, exit %d)' % (x['name'].replace('_', '\\_').replace('->', '$\\to$')
                                                                     .replace('+', '$+$'), x['expect'], x['exit']) for x in r) + '.')
with open(os.path.join(D, 'tex/numbers_w15.tex'), 'w') as f:
    f.write('\\newcommand{\\WNUMBERS}{%s}\n' % txt)
    f.write('\\newcommand{\\WCONTROLS}{%s}\n' % ctl)
print(json.dumps(st), json.dumps(chk), 'ok' if ok else 'NOT OK')
