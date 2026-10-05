"""Freie Produktkarten über alle Teilmengen gleicher Klassenkopien.

Nur Vorschlagserzeugung: Beide vorhandenen exakten Prüfer prüfen weiterhin
jede Enthaltenheit, die verschiedenen Kopien und den vollständigen Körper.
"""
import itertools

def generate_any_slot(path,digest,windows,raw,slots,g,max_cards=100000):
    """Jede injektive Zeilen-/Kopienzuordnung mit rationaler Enthaltenheit.

    Ein freier Kartenkörper hat keine Klassenrestriktion. Die Klasse der
    Quadratkopie ist daher irrelevant, sobald ihre gesamte Bildbox hineinpasst.
    """
    candidates=[]
    for window in windows:
        options=[]
        for slot,poses in enumerate(slots):
            group=[p for p in poses if all(window[k][0]<=raw[p][k][0]<=raw[p][k][1]<=window[k][1] for k in range(3))]
            if group:options.append((slot,group))
        if not options:return
        candidates.append(options)
    order=sorted(range(len(windows)),key=lambda s:len(candidates[s]));groups=[None]*len(windows);used=set();count=0
    def visit(k):
        nonlocal count
        if k==len(order):
            count+=1
            if count>max_cards:raise RuntimeError('Explizites Kartenvorschlagslimit überschritten')
            card=dict(kind='poly_d4_box_product' if g else 'poly_box_product',path=str(path),sha256=digest,
                      groups=[list(group) for group in groups],poses=[group[0] for group in groups])
            if g:card['g']=g
            yield card;return
        row=order[k]
        for slot,group in candidates[row]:
            if slot in used:continue
            used.add(slot);groups[row]=group
            yield from visit(k+1)
            used.remove(slot)
    yield from visit(0)

def generate(path, digest, windows, asg, raw, slots, origin, image_rank, g):
    pose_slot = {p:s for s,poses in enumerate(slots) for p in poses}
    classes = sorted({origin[p][0] for p in asg})
    choices = []
    for k in classes:
        rows = [s for s,p in enumerate(asg) if origin[p][0]==k]
        destinations = [s for s,poses in enumerate(slots) if origin[poses[0]][0]==k]
        candidates = {}
        for s in rows:
            candidates[s] = [p for p in slots[destinations[0]] if all(
                windows[s][axis][0]<=raw[p][axis][0]<=raw[p][axis][1]<=windows[s][axis][1]
                for axis in range(3))]
        assert all(candidates.values()), 'Keine vollständige geometrische Enthaltenheit'
        rows.sort(key=lambda s:min(image_rank[origin[p][2]] for p in candidates[s]))
        class_choices = []
        for subset in itertools.combinations(destinations,len(rows)):
            mapped = {}
            for s,destination in zip(rows,subset):
                mapped[s] = [slots[destination][origin[p][2]] for p in candidates[s]]
            class_choices.append(mapped)
        choices.append(class_choices)
    for maps in itertools.product(*choices):
        groups = [None]*len(asg)
        for mapping in maps:
            for s,poses in mapping.items(): groups[s]=poses
        mapped = [group[0] for group in groups]
        assert len({pose_slot[p] for p in mapped})==len(mapped)
        card = dict(kind='poly_d4_box_product' if g else 'poly_box_product',
                    path=str(path),sha256=digest,groups=groups,poses=mapped)
        if g: card['g']=g
        yield card
