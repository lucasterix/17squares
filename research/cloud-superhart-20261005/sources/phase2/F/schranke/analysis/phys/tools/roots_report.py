"""Prüfung aller offenen Wurzelbäume wie die Einzelanalyse von f10_c3 r.2 (F/schranke, 02.10.2026).  Nur lesend.

usage: python3 tools/roots_report.py [--json out.json]
Quellen: state/tree_*.json und logs_s17/, logs_s18/, logs/ (vom Mac-Abgleich, tools/ui_sync.sh).
Je Baum:
  - Knoten, offen, Blätter zu, CPU aus den /usr/bin/time-Zeilen aller Schrittlogs des Baums;
  - Konvergenz: größte und mittlere Endlücke nicht ausgeschlossener ausgewerteter Knoten je Tiefe;
  - offene Knoten mit erwarteter Startlücke (eigene Lücke, sonst Endlücke der Eltern minus 0,0115 = Median der
    Startverbesserung der Kinder in f10_c3 r.2) und geschätzter Teilbaumgröße S(g) = exp(1,52 + 42,3 g) aus 89 aufgelösten
    Teilbäumen (NUMERISCH; unterschätzt bei großen Lücken, nur zur Einordnung);
  - Stagnation: offene Knoten, deren letzte 3 geteilte Vorfahren zusammen weniger als 0,006 Lücke verloren haben;
  - flache unbewertete Knoten (Tiefe <= 4).
"""
import os, sys, json, glob, math, re, argparse
from collections import defaultdict, Counter

ROOTS = "f9_c2 r.3;f9_c3 r.0;f9_c3 r.1;f9_c3 r.2;f9_c4 r.0;f10_c2 r.2;f10_c2 r.3;f10_c2 r.4;f10_c2 r.5;f10_c3 r.0;f10_c3 r.1;" \
        "f10_c3 r.2;f11_c2 r.2;f11_c2 r.4;f11_c2 r.5;f11_c3 r.0".split(';')
OPEN = ('pending', 'running', 'error', 'open_budget', 'residual')
LEAF = ('excluded', 'empty', 'excluded_semiburns_tied')
SA, SB = 1.52, 42.3


def lg(n):
    if n.get('gap') is not None:
        return n['gap']
    for s in reversed(n.get('steps') or []):
        if s.get('gap') is not None:
            return s['gap']
    return None


def cpu_of(path):
    u = s = None
    try:
        for line in open(path, errors='replace'):
            if 'User time (seconds)' in line:
                u = float(line.split(':')[-1])
            elif 'System time (seconds)' in line:
                s = float(line.split(':')[-1])
            elif line.startswith('\tuser') or ' user ' in line and 'real' in line:
                pass
    except OSError:
        return 0.0
    return (u or 0.0) + (s or 0.0)


def tree_cpu(fam, rid):
    tot = 0.0; seen = set()
    for d in ('logs_s17', 'logs_s18', 'logs'):
        for p in glob.glob(os.path.join(d, '*_%s_%s*' % (fam, rid))):
            b = os.path.basename(p)
            m = re.search(r'_%s_(%s(?:\.[0-9]+)*)[._]' % (re.escape(fam), re.escape(rid)), b)
            if not m or b in seen or not b.endswith('.log') or b.startswith(('tree_', 'treedrv_')):
                continue
            seen.add(b); tot += cpu_of(p)
    return tot / 3600.0


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--json')
    a = ap.parse_args()
    out = {}
    for key in ROOTS:
        fam, rid = key.split()
        p = 'state/tree_%s_%s.json' % (fam, rid)
        if not os.path.exists(p):
            print('%s: kein Baum' % key); continue
        N = json.load(open(p))['nodes']
        st = Counter(n['status'] for n in N.values())
        nopen = sum(st[s] for s in OPEN); nleaf = sum(st[s] for s in LEAF)
        cpu = tree_cpu(fam, rid)
        # Konvergenz je Tiefe
        byd = defaultdict(list)
        for n in N.values():
            g = lg(n)
            if g is not None and n['status'] != 'excluded':
                byd[n['depth']].append(g)
        conv = {d: (max(v), sorted(v)[len(v) // 2], len(v)) for d, v in byd.items()}
        # offene Knoten
        est = []; stag = []; shallow = []
        for n in N.values():
            if n['status'] not in OPEN:
                continue
            g = lg(n); par = N.get(n.get('parent'))
            while par is not None and par.get('why') == 'quadrant' and lg(par) is None:
                par = N.get(par.get('parent'))
            gp = lg(par) if par else None
            ge = g if g is not None else (gp - 0.0115 if gp is not None else None)
            S = math.exp(SA + SB * max(0.0, ge)) if ge is not None else None
            est.append((ge, S, n['id'], n['depth'], n['status'], gp))
            # Stagnation: letzte 3 ausgewertete geteilte Vorfahren
            anc = []; q = par
            while q is not None and len(anc) < 4:
                if lg(q) is not None:
                    anc.append(lg(q))
                q = N.get(q.get('parent'))
            if len(anc) == 4 and anc[3] - anc[0] < 0.006 and anc[0] > 0:
                stag.append((n['id'], [round(x, 4) for x in anc]))
            if n['depth'] <= 4 and g is None:
                shallow.append((n['id'], n['depth'], gp))
        Ssum = sum(S for ge, S, *_ in est if S is not None)
        unk = sum(1 for ge, S, *_ in est if S is None)
        maxdepth = max(n['depth'] for n in N.values())
        out[key] = dict(nodes=len(N), open=nopen, leaves=nleaf, cpu_h=round(cpu, 1), conv={str(d): v for d, v in sorted(conv.items())},
                        est_nodes=round(Ssum), est_unknown=unk, stagnant=stag, shallow=shallow,
                        worst_open=sorted([e for e in est if e[0] is not None], key=lambda e: -e[0])[:6], maxdepth=maxdepth)
        # Ausgabe
        print('=' * 100)
        print('%s: Knoten %d, offen %d, Blätter zu %d, Tiefe bis %d, CPU %.1f h (Logs), Rest geschätzt ≈ %d Knoten (%d ohne Schätzung) ≈ %.0f CPU-h' % (
            key, len(N), nopen, nleaf, maxdepth, cpu, Ssum, unk, Ssum * 10 / 60))
        print('  Konvergenz (Tiefe: max / median offene-oder-geteilte Endlücke, n):  ' + '  '.join(
            '%d: %+.3f/%+.3f (%d)' % (d, v[0], v[1], v[2]) for d, v in sorted(conv.items())))
        wo = out[key]['worst_open']
        print('  größte erwartete Lücken offener Knoten: ' + ', '.join('%s d%d %+.3f (S≈%.0f)' % (i, d, ge, S) for ge, S, i, d, s, gp in wo))
        if shallow:
            print('  flache unbewertete Knoten: ' + ', '.join('%s (Eltern %s)' % (i, ('%+.3f' % gp) if gp is not None else '?') for i, d, gp in sorted(shallow)))
        if stag:
            print('  STAGNATION (%d offene Knoten): z. B. %s' % (len(stag), '; '.join('%s %s' % s for s in stag[:3])))
    if a.json:
        json.dump(out, open(a.json, 'w'), indent=1, default=str)


if __name__ == '__main__':
    main()
