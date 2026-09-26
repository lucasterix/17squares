"""Recompute framework statistics and canonical hashes of stored samples with the fixed frame.py
(contact grouping by parallel normals; the v1 grouping split edge-edge contacts of near-axis squares).
Usage: python rehash.py n   (reads samp_n{n}_v1buggy.jsonl, writes samp_n{n}.jsonl)"""
import sys, json, time
import numpy as np
import frame
n = int(sys.argv[1])
src = '../out/samp_n%d_v1buggy.jsonl' % n
dst = open('../out/samp_n%d.jsonl' % n, 'w')
keep = ('kkt', 'kkt_all_selections', 'n_vv_pairs', 'n_stressed', 'n_rattler', 'm_support', 'rank_support',
        'dim_stress', 'dim_flex1', 'vertex_m', 'vertex_s', 'vertex_indep', 'Fx', 'Fy', 'contact_types',
        'n_contacts', 'max_deg', 'sq_two_contacts', 'sq_all_lines_concurrent', 'n_components',
        'component_wall_pairing_ok', 'square_cut_vertices', 'virtual_work_err')
t0 = time.process_time()
for l in open(src):
    r = json.loads(l)
    if r.get('ok') and 'X' in r:
        X = np.array(r['X'])
        P = np.stack([X[:n], X[n:2 * n], X[2 * n:3 * n]], 1)
        a = frame.analyse(P, r['L'], tol=1e-7, want_hash=False)
        for k in keep:
            r.pop(k, None)
            if k in a:
                r[k] = a[k]
        r.pop('canon', None)
        if a.get('kkt'):
            r['canon'] = frame.canonical_hashes(P, r['L'], tol=1e-7)
        r['rehashed'] = True
    dst.write(json.dumps(r) + '\n')
dst.close()
print('rehash n=%d cpu=%.1f' % (n, time.process_time() - t0))
