"""Independent finite chain enumeration and exact SI4 typing interface.

Imports no producer or auditor modules; executes no certificate tree. The
only input is the pinned JSON table. All conclusions are necessary structure
or metadata consistency, not exclusion of any packing class.
"""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, combinations_with_replacement, product
from pathlib import Path
import hashlib
import json

HERE = Path(__file__).resolve().parent


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def transform(point, rotations, reflect):
    x, y = point
    if reflect:
        x = 3 - x
    for _ in range(rotations):
        x, y = 3 - y, x
    return x, y


def images(chains, holes):
    return {
        (tuple(sorted(tuple(sorted(transform(p, r, f) for p in ch)) for ch in chains)),
         tuple(sorted(transform(p, r, f) for p in holes)))
        for r in range(4) for f in range(2)
    }


def key_from_record(record):
    chains = []
    for axis, line, start, end in record['chains']:
        need(axis in ('H', 'V') and 0 <= line <= 3 and 0 <= start < end <= 3,
             'bad source chain')
        chains.append(tuple((j, line) if axis == 'H' else (line, j)
                            for j in range(start, end + 1)))
    return tuple(sorted(chains)), tuple(sorted(tuple(p) for p in record['fixed_holes']))


def enumerate_patterns():
    grid = tuple(product(range(4), repeat=2))
    chains = sorted({tuple((j, line) if axis == 0 else (line, j)
                           for j in range(start, end + 1))
                     for axis in range(2) for line in range(4)
                     for start in range(3) for end in range(start + 1, 4)})
    need(len(chains) == 48, 'straight chains')
    raw = {((ch,), (hole,)) for ch in chains for hole in grid if hole not in ch}
    raw.update((tuple(sorted((a, b))), ()) for a, b in combinations(chains, 2)
               if set(a).isdisjoint(b))
    need(len(raw) == 1400, 'raw pattern count')
    groups = {}
    for entry in raw:
        orbit = images(*entry)
        need(orbit <= raw, 'symmetry leaves enumerated universe')
        groups.setdefault(min(orbit), set()).add(entry)
    for canonical, group in groups.items():
        need(group == images(*canonical), 'complete orbit fibre')
    need(len(groups) == 190, 'orbit count')
    need(Counter(len(k[0]) for k in groups) == {1: 80, 2: 110}, 'chain-count split')
    return sorted(groups), {str(k): v for k, v in sorted(Counter(len(v) for v in groups.values()).items())}


V = Q(11689, 2500)
S = Q(3937, 4000)
D = V - 4 * S
GAM = V - 4
IOTA = (1 - S) / 2
SIG = 1 - D / 64


def token_data(key):
    chains, holes = key
    occupied = set(holes)
    tokens = []
    for chain in chains:
        occupied.update(chain)
        axis = 0 if chain[0][1] == chain[-1][1] else 1
        line = chain[0][1 - axis]
        for start in range(chain[0][axis], chain[-1][axis]):
            dims = [('F', line), ('F', line)]
            dims[axis] = ('S', start)
            tokens.append(tuple(dims))
    for point in product(range(4), repeat=2):
        if point not in occupied:
            tokens.append((('F', point[0]), ('F', point[1])))
    need(len(tokens) == 14 and len(set(tokens)) == 14, 'fourteen distinct tokens')
    return tokens


def bounds(tokens):
    ranges = [[(j * S, j * S + D) if kind == 'F' else (j * S + D, (j + 1) * S)
               for kind, j in tok] for tok in tokens]
    lo = [[max(IOTA, a) for a, b in rg] for rg in ranges]
    hi = [[min(V - S - IOTA, b) for a, b in rg] for rg in ranges]
    for ax in (0, 1):
        edges = []
        for i, j in combinations(range(14), 2):
            fixed_i, fixed_j = tokens[i][1 - ax], tokens[j][1 - ax]
            if fixed_i[0] != 'F' or fixed_i != fixed_j:
                continue
            a, b = sorted((i, j), key=lambda k: ranges[k][ax][0])
            need(ranges[a][ax][1] < ranges[b][ax][0], 'ordered disjoint ranges')
            edges.append((a, b))
        # Bounded relaxation of all difference constraints, rather than
        # importing either existing kernel's one-dimensional pass.
        for step in range(15):
            old = ([r[ax] for r in lo], [r[ax] for r in hi])
            for i, j in edges:
                lo[j][ax] = max(lo[j][ax], lo[i][ax] + SIG)
                hi[i][ax] = min(hi[i][ax], hi[j][ax] - SIG)
            if old == ([r[ax] for r in lo], [r[ax] for r in hi]):
                break
        else:
            raise AssertionError('difference constraints did not stabilize')
    need(all(lo[i][a] <= hi[i][a] for i in range(14) for a in (0, 1)), 'nonempty ranges')
    return lo, hi


def covered(intervals):
    # Test all elementary open intervals and every common endpoint.
    events = sorted({Q(0), V} | {x for rg in intervals for x in rg})
    count = lambda x: sum(a < x < b for a, b in intervals)
    answer = []
    for a, b in zip(events, events[1:]):
        if count((a + b) / 2) < 4:
            continue
        if answer and answer[-1][1] == a and count(a) >= 4:
            answer[-1] = (answer[-1][0], b)
        else:
            answer.append((a, b))
    return answer


def components(open_intervals):
    starts = [Q(0)] + [b for a, b in open_intervals]
    ends = [a for a, b in open_intervals] + [V]
    result = []
    for a, b in zip(starts, ends):
        need(a <= b, 'ordered complementary component')
        if (b - a + GAM) ** 2 < 2:
            continue
        bands = [j for j in range(4) if max(a, j * S + D) < min(b, (j + 1) * S)]
        need(bands, 'live component meets an open band')
        result.append((a, b, bands))
    return result


def labels(bands):
    return [f'e{j}{j}' for j in bands] + [f'e{j}{j+1}' for j in bands if j + 1 in bands]


def main():
    raw = (HERE / 'inputs/w14_patterns.json').read_bytes()
    prov = json.loads((HERE / 'PROVENANCE.json').read_text())
    pin = next(r for r in prov['copies'] if r['copy'] == 'inputs/w14_patterns.json')
    need(hashlib.sha256(raw).hexdigest() == pin['sha256'], 'source bytes')
    table = json.loads(raw)
    patterns, sizes = enumerate_patterns()
    need(patterns == [key_from_record(r) for r in table], 'all 190 source keys in order')
    key = patterns[4]
    need(key == ((((0, 0), (0, 1)),), ((1, 2),)), 'SI4 identity')
    tokens = token_data(key)
    serialized_tokens = [[tok[0][0], tok[0][1], tok[1][0], tok[1][1]] for tok in tokens]
    need(serialized_tokens == table[4]['tokens'], 'SI4 token order')
    lo, hi = bounds(tokens)
    cores = {str(i): [str(lo[i][0] + S/2), str(hi[i][0] + S/2),
                      str(lo[i][1] + S/2), str(hi[i][1] + S/2)] for i in range(14)}
    need(cores == table[4]['cores'], 'all SI4 core centre bounds')
    opens = [covered([(hi[i][ax], lo[i][ax] + S) for i in range(14)]) for ax in (0, 1)]
    comps = [components(o) for o in opens]
    for ax in (0, 1):
        need([[str(a), str(b)] for a, b in opens[ax]] == table[4][('X4', 'Y4')[ax]], 'open cover')
        need([[str(a), str(b), band] for a, b, band in comps[ax]] == table[4][('cx', 'cy')[ax]], 'live components')
    cells = [(ix, lx, iy, ly) for ix, cx in enumerate(comps[0]) for lx in labels(cx[2])
             for iy, cy in enumerate(comps[1]) for ly in labels(cy[2])]
    need(len(cells) == len(set(cells)) == 12, 'twelve distinct SI4 types')
    need(len(list(combinations_with_replacement(cells, 3))) == 364, '364 multisets')
    # Threshold comparisons used in the analytic interface proof.
    need((D + GAM) ** 2 < 2 and S + D > 1, 'fat interval label completeness')
    top = Q(20711, 50000)
    need(top * top + 2 * top - 1 > 0, 'closed half-angle upper enclosure')
    output = {'status': 'PASS', 'chain_count': 48, 'raw_patterns': 1400,
              'one_chain_raw': 640, 'two_chain_raw': 760, 'orbits': 190,
              'one_chain_orbits': 80, 'two_chain_orbits': 110,
              'orbit_size_histogram': sizes, 'source_keys_equal': True,
              'SI4_key': key, 'SI4_tokens': serialized_tokens, 'SI4_cores': cores,
              'SI4_X4': table[4]['X4'], 'SI4_Y4': table[4]['Y4'],
              'SI4_cx': table[4]['cx'], 'SI4_cy': table[4]['cy'],
              'SI4_cells': cells, 'three_type_multisets': 364,
              'scope': 'Exhaustive structural model and exact SI4 typing interface only; no certificate-tree execution or packing exclusion.'}
    (HERE / 'INTERFACE_CHECK.json').write_text(json.dumps(output, indent=2) + '\n')
    print('PASS: 48 chains, 1400 raw patterns, 190 canonical keys (80+110), all source IDs match.')
    print('PASS: SI4 token order, 14 exact core boxes, open covers, live components and 12 types (364 multisets).')
    print('No packing exclusion or geometric certificate replay is asserted.')


if __name__ == '__main__':
    main()
