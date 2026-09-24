"""Master's own rational geometry and conditional counting checks.

No team checker is imported. Does not replay SI20, H16W or EXT461 certificates.
"""
from pathlib import Path
from fractions import Fraction as F
from itertools import combinations, combinations_with_replacement, product
import json

HERE = Path(__file__).resolve().parent
V = F(11689, 2500)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def square(x, y, m):
    c, s = (1-m*m)/(1+m*m), 2*m/(1+m*m)
    require(c*c+s*s == 1, 'unit frame')
    return ((x, y), ((c, s), (-s, c)))


def validate(squares):
    wall = []
    for z, frame in squares:
        for k in (0, 1):
            h = sum(abs(u[k]) for u in frame)/2
            wall.extend((z[k]-h, V-z[k]-h))
    require(min(wall) >= 0, 'wall containment')
    gaps = []
    for (z, frame), (w, other) in combinations(squares, 2):
        delta = tuple(a-b for a, b in zip(z, w))
        margins = [abs(dot(n, delta)) - sum(abs(dot(n, u)) for u in frame+other)/2
                   for n in frame+other]
        gaps.append(max(margins))
    require(min(gaps) >= 0, 'interior overlap')
    return min(wall), min(gaps), len(gaps)


def main():
    records = []
    for path in sorted((HERE/'inputs/pack16').glob('*.json')):
        d = json.loads(path.read_text())
        require(len(d['A']) == 14 and len(d['T']) == 2, 'sixteen squares')
        squares = []
        for row in d['A'].values():
            require(len(row) == 3 and abs(F(row[2])) <= F(1, 128), 'near-axis A data')
            squares.append(square(F(row[0]), F(row[1]), F(row[2])))
        for z, m, sign in zip(d['T'], d['m'], d['signs']):
            require(sign in (-1, 1), 'orientation sign')
            squares.append(square(F(z[0]), F(z[1]), sign*F(m)))
        wall, gap, pairs = validate(squares)
        bad = list(squares)
        bad[-1] = bad[0]
        try:
            validate(bad)
        except ValueError:
            pass
        else:
            raise ValueError('duplicated-square negative control accepted')
        records.append(dict(file=path.name, squares=16, pairs=pairs,
                            minimum_wall_margin=str(wall), minimum_SAT_gap=str(gap),
                            signs=d['signs'], duplicate_control='REJECTED'))
    require(len(records) == 9 and all(r['pairs'] == 120 for r in records), 'input count')

    # Pure implication from advertised excluded type sets. No box or leaf is verified here.
    cover = json.loads((HERE/'inputs/a-wip/si20-cover.json').read_text())
    singles, pairs = set(), set()
    for row in cover.values():
        require(row['complete'] is True, 'advertised closure flag')
        types = tuple(sorted(tuple(t) for t in row['types']))
        if len(types) == 1:
            singles.add(types[0])
        elif len(types) == 2:
            pairs.add(types)
        else:
            raise ValueError('type arity')
    types = [(f'0{x}0{y}', s) for x, y, s in product('12B', '12B', (-1, 1))]
    triples = list(combinations_with_replacement(sorted(types), 3))
    def residual(excluded_pairs):
        return [t for t in triples if not any(v in singles for v in t)
                and not any(tuple(sorted(p)) in excluded_pairs for p in combinations(t, 2))]
    require(len(singles) == 14 and len(pairs) == 6 and len(triples) == 1140, 'type census')
    require(not residual(pairs), 'conditional pigeonhole closure')
    require(all(residual(pairs-{p}) for p in pairs), 'dropped-pair negative controls')

    r = F(110276394, 2**32)
    width = lambda m: (1+2*m-m*m)/(1+m*m)
    require(width(r) < F(21, 20) < width(r+F(1, 2**32)), 'H16W reported rational threshold')
    result = dict(status='EXACT_GEOMETRY_AND_CONDITIONAL_COUNTING_PASS', pack16=records,
                  actual_17_square_packing_found=False,
                  si20_counting=dict(single_type_premises=14, pair_type_premises=6,
                                    triples=1140, remaining=0, removed_pair_controls=6,
                                    continuum_certificate_premises_reverified=False),
                  h16w_rational_threshold=str(r), h16w_full_certificate_reverified=False,
                  ext461_full_replay_completed_by_master=False,
                  global_lower_bound_changed=False)
    (HERE/'MASTER_CHECKS.json').write_text(json.dumps(result, indent=2)+'\n')
    print('PASS: 9 actual 16-square packings, 1080 pair checks and duplicate controls.')
    print('PASS: conditional 1140-triple counting and 6 dropped-pair controls.')
    print('Scope: SI20 coverage, H16W and EXT461 full certificates are NOT verified by this script.')


if __name__ == '__main__':
    main()
