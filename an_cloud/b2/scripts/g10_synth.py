import sys; sys.path.insert(0, 'scripts')
import g10_node_check as g, nodes_b2 as nb
B = nb.load_basins()
for bn, cert in [('M2', 'chain_B5s_r1_20_w1_30.json'), ('Cantrell', 'chain_B6s_r1_20_w1_30.json'), ('4.683014', 'chain_B13s_r1_20_w1_50.json'),
                 ('4.683507', 'chain_B17s_r1_20_w1_50.json'), ('4.685293', 'chain_B19s_r1_20_w1_50.json'), ('L3', 'chain_B4s_r1_20_w1_50.json'),
                 ('4.683018', 'chain_B13s_r1_20_w1_50.json')]:
    line = []
    for p, a in [(0.05, 1.0), (0.03, 1.0), (0.02, 1.0), (0.02, 0.5), (0.01, 0.5)]:
        for sh in [None, 'half']:
            r = g.check(nb.build_classes(B[bn], p, a, sh, 1), cert)
            line.append('%g/%g%s:%s' % (p, a, 'h' if sh else 'c', 'IN' if r['inside'] else 'no(%d,%.3f)' % (r['n_bad'], r['worst_excess'])))
    print(bn, ' '.join(line))
