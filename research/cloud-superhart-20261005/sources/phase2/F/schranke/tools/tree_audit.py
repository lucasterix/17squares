"""Prüfer für alle laufenden Teilungsbäume (F/schranke, 05.10.2026, 01:40; Übernahme).  Nur lesend.

usage: source env.sh; python3 tools/tree_audit.py [--json] [--host mac|s17] [HOST:FTDIR:FAM:RID ...]
Bäume aus tmp/watch_trees.txt (HOST FTDIR FAM RID); s17-Bäume aus der zurückgeholten Kopie (tools/s17_sync.sh, <= 10 min alt).
Meldet je Baum:
  UNDO   Teilungen mit lauter ungerechneten Kindern, deren Schnitt wirkungslos ist: x/y-Schnitt eines symmetrischen Stücks
         (lo + hi = T: ein Kind enthält alle Packungen des Knotens) oder Neigungsschnitt < 3° vom Rand des Neigungsbereichs.
  STALL  Knoten in Runden, deren letzte zwei Runden zusammen < STALL_SUM (0,004) brachten (Flach-Werte), bei Lücke >= 0,01.
  NEG    Knoten mit Lücke < 0 ohne Ausschluss (der Treiber rechnet weitere Runden, höchstens 2).
  CERT   ausgeschlossene Blätter ohne JS-Ergebnis (Prüfrückstand).
  FRONT  offene Knoten (laufend / wartend) und Tiefe der Front.
"""
import os, sys, json, re, glob, math
from fractions import Fraction as F
M = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke'
T = 4.6755300936045510


def k_deg(k):
    return math.degrees(2 * math.atan(k / 6000.0))


def res(log):
    r = None
    try:
        for l in open(log, errors='replace'):
            if l.startswith('RESULT '):
                try:
                    r = json.loads(l[7:])
                except ValueError:
                    pass
    except OSError:
        pass
    return r


def flach(r):
    if not r:
        return None
    if r.get('refreshes') and r['refreshes'][-1].get('it') == r.get('it'):
        return r['refreshes'][-1]['M_before'] - r['M'] + r['gap']
    return r.get('gap')


def audit(host, ft, fam, rid):
    out = dict(tree='%s %s' % (fam, rid), host=host, undo=[], stall=[], neg=[], cert=0, running=0, pending=0, depth=0)
    p = os.path.join(M, ft, 'state', 'tree_%s_%s.json' % (fam, rid))
    t = json.load(open(p)); N = t['nodes']; L = os.path.join(M, ft, 'logs')
    for nid, nd in N.items():
        st = nd['status']
        if st in ('running', 'pending'):
            out['running' if st == 'running' else 'pending'] += 1
            out['depth'] = max(out['depth'], nd['depth'])
        if st == 'excluded' and nd.get('final_tag'):
            b = '%s_%s_%s' % (fam, nid, nd['final_tag'])
            if not os.path.exists(os.path.join(M, ft, 'certs', b + '_js_out.json')):
                out['cert'] += 1
        if st == 'split' and nd.get('children') and nd.get('split'):
            ch = [N[k] for k in nd['children'] if k in N]
            if ch and all(c['status'] == 'pending' and not c.get('steps') for c in ch):
                i, dim, cut = nd['split'][0], nd['split'][1], nd['split'][2]
                if isinstance(i, int):
                    c = nd['classes'][i]; why = None
                    if dim in ('x', 'y'):
                        b = [float(F(v)) for v in c['box']]
                        lo, hi = (b[0], b[1]) if dim == 'x' else (b[2], b[3])
                        if abs(lo + hi - T) < 1e-3:
                            why = 'symmetrisches Stück (%s %s)' % (c['name'], dim)
                    elif dim == 't':
                        a0, a1, ac = k_deg(c['k0']), k_deg(c['k1']), k_deg(int(cut))
                        if ac - a0 < 3.0 or a1 - ac < 3.0:
                            why = 'Neigungsschnitt am Rand (%s bei %.1f° in [%.1f°, %.1f°])' % (c['name'], ac, a0, a1)
                    if why:
                        out['undo'].append((nid, nd['split'], nd.get('why'), why, len(ch)))
        if st in ('running', 'pending') and nd.get('steps'):
            seq = []
            for s in nd['steps']:
                if str(s.get('tag', '')).startswith('PR'):
                    v = flach(res(os.path.join(L, 'round_%s_%s_%s.log' % (fam, nid, s['tag']))))
                    seq.append(v if v is not None else s.get('gap'))
                elif s.get('gap') is not None:
                    seq.append(s['gap'])
            seq = [v for v in seq if v is not None]
            if len(seq) >= 3 and seq[-1] >= 0.01 and (seq[-3] - seq[-1]) < float(os.environ.get('STALL_SUM', '0.004')):
                out['stall'].append((nid, ['%+.4f' % v for v in seq[-4:]]))
            if seq and seq[-1] < 0:
                out['neg'].append((nid, '%+.4f' % seq[-1]))
    return out


def main():
    rep = []
    # Bäume als Argumente HOST:FTDIR:FAM:RID (auf s17 aufgerufen) oder aus tmp/watch_trees.txt, wahlweise --host HOST
    args = [x for x in sys.argv[1:] if x.count(':') == 3]
    host = sys.argv[sys.argv.index('--host') + 1] if '--host' in sys.argv else None
    if args:
        entries = [x.split(':') for x in args]
    else:
        entries = [l.split() for l in open(os.path.join(M, 'tmp', 'watch_trees.txt')) if len(l.split()) == 4 and not l.startswith('#')]
        entries = [e for e in entries if host is None or e[0] == host]
    for f in entries:
        try:
            rep.append(audit(*f))
        except Exception as e:
            rep.append(dict(tree='%s %s' % (f[2], f[3]), host=f[0], error=repr(e)[:200]))
    if '--json' in sys.argv:
        print(json.dumps(rep, default=str)); return
    for r in rep:
        if r.get('error'):
            print('%-11s %-4s FEHLER %s' % (r['tree'], r['host'], r['error'])); continue
        print('%-11s %-4s FRONT laufend %2d wartend %3d Tiefe %2d | CERT offen %3d' % (r['tree'], r['host'], r['running'], r['pending'], r['depth'], r['cert']))
        for u in r['undo']:
            print('      UNDO  %s %s (%s): %s, %d Kinder' % u)
        for s in r['stall']:
            print('      STALL %s %s' % s)
        for n in r['neg']:
            print('      NEG   %s %s' % n)


if __name__ == '__main__':
    main()
