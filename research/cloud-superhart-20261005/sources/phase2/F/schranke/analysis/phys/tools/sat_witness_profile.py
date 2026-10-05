"""Rationale äußere Karte und reines Neigungszählprofil eines SAT-Zeugen.

Beide sind ausdrücklich Teilfälle. Die ursprünglichen Lageboxen werden beim
Profil vollständig beibehalten; nur die gezählte Neigung wird eingeengt.
"""
import argparse, collections, hashlib, json, os, pickle, time
from fractions import Fraction as F
from pathlib import Path

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('assignment'); ap.add_argument('--domains', required=True)
    ap.add_argument('--state', required=True); ap.add_argument('--tag', required=True)
    a = ap.parse_args(); start = time.process_time()
    st = pickle.load(open(a.state, 'rb')); classes = st['classes']
    d = json.load(open(a.domains)); w = json.load(open(a.assignment))
    grid = json.load(open('data/charge_grid_0_exact_full.json'))
    assert w['status'] == 'SATISFIABLE' and w['actual_packing'] is False
    chosen = w['selected']; assert len(chosen) == len(set(chosen)) == 17
    empty = set(d['empty_indices']); assert not empty.intersection(chosen)
    counts = collections.Counter(); slots = []; center = []; radii = []
    for label, pi in enumerate(chosen):
        ci, ab, ix, iy = d['pose_classes'][pi]
        counts[ci, min(ab, 17-ab)] += 1
        parts = [[[F(x) for x in axis] for axis in b] for b in d['pose_pieces'][pi]]
        outer = [[F(x) for x in axis] for axis in d['pose_outer_bounds'][pi]]
        assert parts and len(outer) == 3
        for b in parts:
            assert all(lo <= b[k][0] <= b[k][1] <= hi for k, (lo, hi) in enumerate(outer))
        center.extend(str((lo+hi)/2) for lo, hi in outer)
        radii.extend(str((hi-lo)/2) for lo, hi in outer)
        slots.append(dict(label=label, pose_index=pi, pose=[ci, ab, ix, iy],
                          outer_bounds=[[str(x) for x in axis] for axis in outer],
                          all_pose_pieces_enclosed=True))
    profile = []; bandrecords = []
    for (ci, band), n in sorted(counts.items()):
        aa, bb = map(F, grid['angle_bounds'][band]); lo, hi = abs(bb), abs(aa)
        assert 0 <= lo < hi
        x = lo*6000; y = hi*6000
        k0 = max(classes[ci]['k0'], x.numerator//x.denominator)
        k1 = min(classes[ci]['k1'], -((-y.numerator)//y.denominator))
        assert k0 < k1
        c = dict(classes[ci]); c.update(name=c['name']+'.satband'+str(band), n=n, k0=k0, k1=k1)
        profile.append(c); bandrecords.append(dict(original_class=ci, physical_abs_band=band, n=n,
                                  half_angle_outer=[str(lo), str(hi)], native_chain=[k0, k1]))
    assert [sum(c['n'] for c, r in zip(profile, bandrecords) if r['original_class']==i)
            for i in range(len(classes))] == [c['n'] for c in classes]
    source=dict(pose_domains=a.domains, pose_domains_sha256=sha(a.domains),
                assignment=a.assignment, assignment_sha256=sha(a.assignment))
    chart = dict(type='whole_pose_assignment_outer_geometric_chart_v1', labels=list(range(17)),
                 center=center, radii=radii, source=source, slots=slots, whole_test_node_closed=False)
    cp = Path('data', a.tag+'_chart_input.json'); cp.write_text(json.dumps(chart, indent=2))
    pp = Path('data', a.tag+'_angle_profile_classes.json'); pp.write_text(json.dumps(profile, indent=2))
    rec = dict(type='conditional_sat_witness_angle_count_profile_v1', evidence='RATIONALE TEILFALLDEFINITION',
               source=source, source_state=a.state, source_state_sha256=sha(a.state),
               profile=str(pp), profile_sha256=sha(pp), chart=str(cp), chart_sha256=sha(cp),
               band_counts=bandrecords, cpu=time.process_time()-start, whole_test_node_closed=False)
    Path('data', a.tag+'_profile_definition.json').write_text(json.dumps(rec, indent=2))
    print('RESULT '+json.dumps(rec), flush=True)

if __name__ == '__main__':
    main()
