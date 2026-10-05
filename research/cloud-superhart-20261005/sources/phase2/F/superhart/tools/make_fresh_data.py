"""Wurzeldaten für fresh_root/restore_root aus einem Produktions-Laufverzeichnis kopieren (nur lesen) (F/schranke, 01.10.2026).

usage: source env.sh; python3 tools/make_fresh_data.py FAM ID QUELLVERZEICHNIS
Legt $S/data/tbnb_<FAM>/ an bzw. ergänzt es:
  root.json (kopiert; existiert er schon, muss er bytegleich sein),
  events_roots.jsonl: Knotenzeilen r und ID, dazu die LETZTE Ergebniszeile von r und ID (falls vorhanden),
  rows/<ID>.pkl (Warmzeilen der Produktion, falls vorhanden), lib/<ID>.{cg.json,npy} (falls vorhanden; nur für restore_root).
Gibt die Klassen der Wurzel und die Produktionswerte aus.
"""
import os, sys, json, shutil, filecmp
SDIR = os.environ['S']


def main():
    fam, nid, src = sys.argv[1], sys.argv[2], os.path.realpath(sys.argv[3])
    dst = os.path.join(SDIR, 'data', 'tbnb_' + fam)
    os.makedirs(os.path.join(dst, 'rows'), exist_ok=True); os.makedirs(os.path.join(dst, 'lib'), exist_ok=True)
    rj_s, rj_d = os.path.join(src, 'root.json'), os.path.join(dst, 'root.json')
    if os.path.exists(rj_d):
        assert filecmp.cmp(rj_s, rj_d, shallow=False), 'root.json weicht ab: %s' % rj_s
    else:
        shutil.copy2(rj_s, rj_d)
    nodes, ress = {}, {}
    for line in open(os.path.join(src, 'events.jsonl')):
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if d.get('kind') == 'node' and d['node']['id'] in ('r', nid):
            nodes[d['node']['id']] = line.rstrip('\n')
        if d.get('kind') == 'result' and d['res']['id'] in ('r', nid):
            ress[d['res']['id']] = line.rstrip('\n')
    assert nid in nodes, 'Knoten %s fehlt in %s' % (nid, src)
    evf = os.path.join(dst, 'events_roots.jsonl')
    have = set()
    if os.path.exists(evf):
        for line in open(evf):
            d = json.loads(line)
            have.add((d['kind'], (d.get('node') or d.get('res'))['id']))
            if d['kind'] == 'node' and d['node']['id'] == nid:
                old = d['node']['classes']; new = json.loads(nodes[nid])['node']['classes']
                assert old == new, 'Klassen von %s weichen ab' % nid
    n = 0
    with open(evf, 'a') as fh:
        for i in ('r', nid):
            for kind, dd in (('node', nodes), ('result', ress)):
                if i in dd and (kind, i) not in have:
                    fh.write(dd[i] + '\n'); n += 1
    copied = []
    for sub, names in (('rows', [nid + '.pkl']), ('lib', [nid + '.cg.json', nid + '.npy', 'MT23.npy', 'TT14.npy'])):
        for nm in names:
            p = os.path.join(src, sub, nm)
            if os.path.exists(p) and not os.path.exists(os.path.join(dst, sub, nm)):
                shutil.copy2(p, os.path.join(dst, sub, nm)); copied.append(sub + '/' + nm)
    nd = json.loads(nodes[nid])['node']; rs = json.loads(ress[nid])['res'] if nid in ress else {}
    print('%s %s: %d Zeilen ergänzt; kopiert %s; Klassen %s; Produktion status=%s M=%s need=%s' % (
        fam, nid, n, copied or '-', [(c['name'], c['n']) for c in nd['classes']], rs.get('status'), rs.get('M'), rs.get('need')))


if __name__ == '__main__':
    main()
