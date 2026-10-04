"""cf_retention.py -- rules-v2 retention audit of the cons-frame run records (floats; discovery data only).

usage: python cf_retention.py > logs/retention.json
Reads every starts.jsonl under calibration/, census1/, smoke/ of the object directory and the
retained NEAR_U / FROZEN records, and reports:
  * per batch: starts, ok, min L at each stage (mbh, numeric, repaired, slp), dilation k > 1 counts;
  * every start whose L_mbh / L_numeric / L_repaired / L_slp is < U_float or in [U_float, U_float+1e-6],
    or whose numeric / slp residual is in (-1e-9, 0), and whether a retained file exists for it;
  * starts where the numeric (pre-repair) side is below U_float but the repaired side is not (a
    lost apparent improvement under rules v2), and retained records whose numeric original was
    dilated (numeric original not kept as a configuration).
Own reimplementation of the classification rule of CONSTRUCTION_RULES_v2 section 1.
"""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OBJ = os.path.normpath(os.path.join(HERE, '..', 'cons-frame'))
U_FLOAT = 4.675530093604551


def cls(L, wall, pair):
    if L is None:
        return None
    if L < U_FLOAT:
        return 'FROZEN'
    if L <= U_FLOAT + 1e-6:
        return 'NEAR_U'
    if wall is not None and -1e-9 < wall < 0:
        return 'NEAR_U'
    if pair is not None and -1e-9 < pair < 0:
        return 'NEAR_U'
    return None


def main():
    retained = {}
    for d in glob.glob(os.path.join(OBJ, '**', 'NEAR_U'), recursive=True) + \
            glob.glob(os.path.join(OBJ, '**', 'FROZEN'), recursive=True):
        for f in glob.glob(os.path.join(d, '*.json')):
            retained[os.path.relpath(f, OBJ).replace('\\', '/')] = True
    out = {'U_float': U_FLOAT, 'batches': {}, 'flags': [], 'retained_files': len(retained)}
    for sj in sorted(glob.glob(os.path.join(OBJ, '**', 'starts.jsonl'), recursive=True)):
        rel = os.path.relpath(sj, OBJ).replace('\\', '/')
        b = {'starts': 0, 'ok': 0, 'min': {}, 'dilated': 0, 'dilated_retained': 0, 'expected_retained': 0,
             'expected_retained_missing': 0, 'versions': set(), 'strata': set(), 'numeric_below_U_repaired_not': 0,
             'mbh_below_U': 0}
        for line in open(sj, encoding='utf-8'):
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            b['starts'] += 1
            b['versions'].add(r.get('version'))
            b['strata'].add(r.get('stratum'))
            if not r.get('ok'):
                continue
            b['ok'] += 1
            for st in ('L_mbh', 'L_numeric', 'L_repaired', 'L_slp'):
                v = r.get(st)
                if v is not None and (st not in b['min'] or v < b['min'][st]):
                    b['min'][st] = v
            k = r.get('dilation_k', 1)
            if k is not None and k > 1:
                b['dilated'] += 1
            if r.get('L_mbh') is not None and r['L_mbh'] < U_FLOAT:
                b['mbh_below_U'] += 1
            rn = r.get('res_numeric') or {}
            c_num = cls(r.get('L_numeric'), rn.get('wall'), rn.get('pair'))
            rr = r.get('res_repaired') or {}
            c_rep = cls(r.get('L_repaired'), rr.get('wall'), rr.get('pair'))
            rs = r.get('res_slp') or {}
            c_slp = cls(r.get('L_slp'), rs.get('wall'), rs.get('pair'))
            if c_num == 'FROZEN' and c_rep != 'FROZEN':
                b['numeric_below_U_repaired_not'] += 1
                out['flags'].append({'batch': rel, 'start': r.get('start'), 'seed': r.get('seed'),
                                     'issue': 'numeric side < U_float, repaired side not', 'L_numeric': r.get('L_numeric'),
                                     'L_repaired': r.get('L_repaired')})
            for stage, c, key in (('repaired', c_rep, 'retained_repaired'), ('slp', c_slp, 'retained_slp')):
                if c is None:
                    continue
                b['expected_retained'] += 1
                if k is not None and k > 1 and stage == 'repaired':
                    b['dilated_retained'] += 1
                a = r.get(key)
                ok = False
                if a and a.get('cls') == c:
                    # file path is relative to the retainBase used; search for it
                    fn = a.get('file', '').split('/')[-1]
                    ok = any(p.endswith('/' + c + '/' + fn) for p in retained)
                if not ok:
                    b['expected_retained_missing'] += 1
                    out['flags'].append({'batch': rel, 'start': r.get('start'), 'stage': stage, 'expected': c,
                                         'record_says': a, 'issue': 'expected retention not found'})
            if c_num is not None and k is not None and k > 1:
                out['flags'].append({'batch': rel, 'start': r.get('start'), 'issue':
                                     'numeric (pre-repair) state retention-eligible but only the dilated repair is kept',
                                     'numeric_class': c_num, 'L_numeric': r.get('L_numeric'), 'res_numeric': rn,
                                     'dilation_k': k})
        b['versions'] = sorted(x for x in b['versions'] if x)
        b['strata'] = sorted(x for x in b['strata'] if x)
        out['batches'][rel] = b
    json.dump(out, sys.stdout, indent=1)
    sys.stdout.write('\n')


if __name__ == '__main__':
    main()
