"""Build scan configs (exact rational stratum grid points) for scan.js.
python make_scan.py CAMPAIGN_PREFIX SPEC.json
SPEC: {"name":..., "counts":[m0,m1,(m2)], "signs":[0,+1,(-1)], "grid":[[deg1 list],[deg2 list]] (one list per free class),
       "max_den":2000, "procs":3, "seed0":..., "seed_time_s":..., "cold_time_s":..., other scan.js keys...}
Grid points are distributed round-robin over processes in snake order (neighbour transfer inside a process)."""
import json, sys, itertools, os
import strata as ST

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    prefix, specp = sys.argv[1], sys.argv[2]
    spec = json.load(open(specp, encoding='utf-8'))
    counts, signs, grid = spec['counts'], spec['signs'], spec['grid']
    pts = []
    if len(grid) == 1:
        for d1 in grid[0]:
            pts.append((d1,))
    else:
        for a, d1 in enumerate(grid[0]):
            row = list(grid[1]) if a % 2 == 0 else list(reversed(grid[1]))
            for d2 in row:
                pts.append((d1, d2))
    procs = spec.get('procs', 3)
    # contiguous blocks keep neighbours together
    per = (len(pts) + procs - 1) // procs
    os.makedirs(os.path.join(HERE, 'configs'), exist_ok=True)
    out = []
    for p in range(procs):
        block = pts[p * per:(p + 1) * per]
        points = []
        for q in block:
            parts = [(counts[0], 0.0)] + [(counts[k + 1], signs[k + 1] * q[k]) for k in range(len(q))]
            st = ST.make_stratum('%s %s' % (spec['name'], q), parts, spec.get('max_den', 2000))
            points.append({'id': '%s@%s' % (spec['name'], ','.join('%.4f' % v for v in q)), 'grid_deg': list(q), 'stratum': st})
        cfg = {k: v for k, v in spec.items() if k not in ('grid', 'counts', 'signs', 'name', 'procs', 'seed0', 'max_den')}
        cfg.update({'campaign_id': '%s-p%d' % (prefix, p), 'seed': spec.get('seed0', 1000) + p, 'points': points,
                    'stratum_family': spec['name'], 'counts': counts, 'signs': signs})
        path = os.path.join(HERE, 'configs', '%s-p%d.json' % (prefix, p))
        json.dump(cfg, open(path, 'w', encoding='utf-8', newline='\n'), indent=1)
        out.append(path)
    print(json.dumps({'points': len(pts), 'configs': out}))


if __name__ == '__main__':
    main()
