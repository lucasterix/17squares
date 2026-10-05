"""Burns-Referenz nur als NUMERISCHE Auswahlhilfe für freie Unterpackungen.

Die ausgegebene Box verwendet ausschließlich die tatsächlichen Klassenboxen,
die notwendige Wandbeschneidung und alle unabhängigen Winkel. Insbesondere
übernimmt sie keine Kontakt-, Starrheits- oder gemeinsame Neigungshypothese.
"""
import argparse, hashlib, json, math
from pathlib import Path
from fractions import Fraction as Q
import numpy as np
from scipy.optimize import linear_sum_assignment
from tied_projection_cover import images, T, THI

K = [3, 14, 11, 10, 16, 13, 9, 4]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('input')
    ap.add_argument('--tag', required=True)
    ap.add_argument('--symmetric-small-angles', action='store_true')
    ap.add_argument('--local-only', action='store_true')
    a = ap.parse_args()
    d = json.loads(Path(a.input).read_text())
    domains = json.loads(Path(d['source']['tied_domains']).read_text())
    selected = d['source']['selected']
    boxes = []
    for i in selected:
        k, rank, g = domains['pose_origin'][i]
        c = dict(domains['original_classes'][k])
        b = list(map(Q, c['box']))
        lo, hi = Q(c['k0'], 6000), min(Q(c['k1'], 6000), THI)
        height = lambda t: (1-t*t+2*t)/(2*(1+t*t))
        m = min(height(lo), height(hi))
        c['box'] = list(map(str, [max(b[0],m), min(b[1],T-m), max(b[2],m), min(b[3],T-m)]))
        boxes.append(images(c)[g])
    refpath = Path('../schranke/burns/src/sb3_bundle/data/burns_F2_exact.json')
    ref = json.loads(refpath.read_text())
    refs = [[Q(s['x']),Q(s['y']),Q(s['sin'])/(1+Q(s['cos']))] for s in ref['squares']]
    centers = np.array([[float(sum(axis)/2) for axis in b] for b in boxes])
    available=[i for i,b in enumerate(boxes) if not a.local_only or (
        max(b[0][1]-b[0][0],b[1][1]-b[1][0])<=Q(3,25) and
        2*(math.atan(float(b[2][1]))-math.atan(float(b[2][0])))<=math.radians(8))]
    assert len(available)>=8
    choices = []
    for g in range(8):
        targets = []
        for j in K:
            x,y,t = refs[j]
            for _ in range(g%4): x,y = T-y,x
            if g>=4: x,y,t = y,x,-t
            targets.append([float(x),float(y),float(t)])
        targets = np.array(targets)
        # Ein Auswahlvorschlag, keine Zertifikatsbedingung.
        eligible=centers[available]
        cost = ((targets[:,None,:2]-eligible[None,:,:2])**2).sum(axis=2)
        # Quadratneigungen sind modulo pi/2 zu vergleichen; +44 und -44 Grad
        # unterscheiden sich geometrisch nur um zwei Grad.
        angle=2*np.arctan(targets[:,None,2])-2*np.arctan(eligible[None,:,2])
        angle=(angle+math.pi/4)%(math.pi/2)-math.pi/4
        cost += 2*angle**2
        rows,cols = linear_sum_assignment(cost)
        choices.append(dict(g=g,rows=[available[i] for i in cols],cost=float(cost[rows,cols].sum())))
    best = min(choices,key=lambda v:v['cost'])
    ids = best['rows']; outer = [boxes[i] for i in ids]
    if a.symmetric_small_angles:
        for b in outer:
            e=max(abs(b[2][0]),abs(b[2][1]))
            if e<=Q(1,100): b[2]=[-e,e]
    out = dict(type='geometric_local_poly_input_v1',wall_contacts=[],labels=list(range(8)),
               center=[str(sum(axis)/2) for b in outer for axis in b],
               radii=[str((axis[1]-axis[0])/2) for b in outer for axis in b],
               source=dict(tied_domains=d['source']['tied_domains'],selected=[selected[i] for i in ids]),
               selection_guidance=dict(evidence='NUMERISCH',reference=str(refpath),
                   reference_sha256=hashlib.sha256(refpath.read_bytes()).hexdigest(),
                   reference_labels=K,source_rows=ids,choices=choices,
                   scope='Nur Auswahl der acht Zeilen; kein geometrischer Beweisschritt'))
    path = Path('data',a.tag+'_input.json')
    path.write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(dict(input=str(path),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),selection=best)))

if __name__ == '__main__': main()
