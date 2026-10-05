"""G3-Hochrechnung (Cloud-Lauf 05.10.2026) – grobes NUMERISCHES Modell, keine Garantie.

Für jede offene Verpflichtung der drei Wurzeln (eingefrorener Snapshot aus P/sources, optional ersetzt durch die Pilotkopie)
wird die erwartete Zahl weiterer Baumknoten mit dem Teilbaummodell der Quelle geschätzt:
    S(g) = exp(1,52 + 42,3 g)      (tools/tree_driver.py worth_round; Anpassung an 89 aufgelöste Teilbäume, NUMERISCH)
mit g = eigene gespeicherte Lücke des Knotens, sonst die Endlücke des nächsten Vorfahren mit LP-Wert; dessen Teilbaum
zählt dann genau einmal (nicht je offenem Kind).  g wird bei 0,15 gekappt (Kalibrierbereich).  Für exakt entartete
Äste (M = need) ist das Modell nicht kalibriert.  Kosten je Knoten = gemessene Mittel dieses
Laufs (Start-LP, Runden, Blattprüfung Python+JS) und, getrennt ausgewiesen, die s17-Werte der Quelle.
usage: source work/env.sh; $PY results/tools/g3_estimate.py COSTS.json [PILOT_TREE_JSON]
COSTS.json: {"node_cpu_s_here": ..., "leaf_check_cpu_s_here": ..., "node_cpu_s_s17": ..., "leaf_check_cpu_s_s17": ...,
             "leaf_fraction": ...}"""
import os, sys, json, math
P = os.environ['CLOUD_PACKAGE']
man = json.load(open(os.path.join(P, 'SNAPSHOT_MANIFEST.json')))
costs = json.load(open(sys.argv[1]))
override = {}
if len(sys.argv) > 2:
    t = json.load(open(sys.argv[2])); override[(t['fam'], t['root'])] = t
S_of = lambda g: math.exp(1.52 + 42.3 * max(g, 0.0))
out = []
for item in man['targets']:
    fam, rid = item['family'], item['root']
    tree = override.get((fam, rid)) or json.load(open(os.path.join(P, 'sources', item['path'])))
    nodes = tree['nodes']
    def gap_of(n):
        while n in nodes:
            g = nodes[n].get('gap')
            if g is None and nodes[n].get('steps'):
                gs = [s.get('gap') for s in nodes[n]['steps'] if s.get('gap') is not None]
                g = gs[-1] if gs else None
            if g is not None: return g, n
            n = nodes[n]['parent']
        return None, None
    open_ = [n for n, nd in nodes.items() if nd['status'] in ('pending', 'running') and (n == rid or n.startswith(rid + '.'))]
    est = 0.0; rows = []; seen = set()
    GCAP = 0.15        # Modell nur bis etwa 0,15 angepasst; größere Werte (frühe Start-LPs) werden gekappt und markiert
    for n in open_:
        g, src = gap_of(n)
        if src in seen: continue          # mehrere offene Kinder desselben Vorfahren: dessen Teilbaum zählt nur einmal
        seen.add(src)
        gg = min(g if g is not None else GCAP, GCAP); s = S_of(gg); est += s
        rows.append([src, None if g is None else round(g, 4), 'gekappt' if g is not None and g > GCAP else '', round(s, 1)])
    leaves = est * costs['leaf_fraction']
    out.append(dict(family=fam, root=rid, open=len(open_), model_nodes=round(est), model_leaves=round(leaves),
                    cpu_h_here=round((est * costs['node_cpu_s_here'] + leaves * costs['leaf_check_cpu_s_here']) / 3600, 1),
                    cpu_h_s17=round((est * costs['node_cpu_s_s17'] + leaves * costs['leaf_check_cpu_s_s17']) / 3600, 1),
                    largest=sorted(rows, key=lambda r: -r[3])[:8]))
print(json.dumps(dict(model='S(g)=exp(1.52+42.3 g) (Quelle, NUMERISCH)', costs=costs, roots=out), indent=1))
