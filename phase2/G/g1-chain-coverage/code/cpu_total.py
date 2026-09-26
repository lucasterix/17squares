"""CPU accounting (seconds of process time): tracked runs from logs + estimates for short untracked jobs."""
import re, glob, json, os
DIR = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage'


def last_cpu(fn):
    try:
        lines = [l for l in open(fn) if 'cpu' in l]
        m = re.search(r'cpu ([0-9.]+)', lines[-1])
        return float(m.group(1))
    except Exception:
        return 0.0


tracked = {
    'paths part1 (logs/paths_all.log, killed after 13500)': 429.8,
    'paths part2': last_cpu(DIR + '/logs/paths_part2.log'),
    'box_driver': last_cpu(DIR + '/logs/box.log'),
    'basins v1 + v2': 5.4 + last_cpu(DIR + '/logs/basins_v2.log'),
    'catalogue v1 + v2': 10.3 + last_cpu(DIR + '/logs/catalogue_v2.log'),
    'b1v2 sample (killed run ~160 s + fixed run 15 s)': 175.0,
    'supp part1': 97.7,
}
est = {
    'validation and tests (val_paths, val_b4, chainlib 92 s, critinf, negctl, check_level0_rev ~180 s, check_rob_rev, dist_e1 x2, forcing x3, '
    'loose/dilate/robx tests, adv_type 1-6, profiling)': 900.0,
    'adversarial rob + robx + gamma sweep (final sequence; estimate from wall time x 0.6)': float(os.environ.get('G1_FINAL_EST', '900')),
}
tot = sum(tracked.values()) + sum(est.values())
json.dump(dict(tracked_s=tracked, estimated_s=est, total_cpu_h=tot / 3600.0), open(DIR + '/runs/cpu_accounting.json', 'w'), indent=1)
open(DIR + '/runs/cpu_total.txt', 'w').write('%.2f\n' % (tot / 3600.0))
print('total CPU-h %.2f' % (tot / 3600.0))
