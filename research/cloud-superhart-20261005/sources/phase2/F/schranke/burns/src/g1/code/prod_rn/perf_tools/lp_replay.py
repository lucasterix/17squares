"""Spielt eine aufgezeichnete LP-Folge mit einem Löser nach und misst jede Lösung.
python3 lp_replay.py REC.pkl SOLVER [key=value ...]   SOLVER: highs | gurobi
highs: Optionen als HiGHS-Optionen (z. B. solver=simplex simplex_strategy=4);  gurobi: Parameter (z. B. Method=0)."""
import sys, pickle, time, json
import numpy as np
rec = pickle.load(open(sys.argv[1], 'rb')); solver = sys.argv[2]
kv = {}
for a in sys.argv[3:]:
    k, v = a.split('='); 
    try: v = int(v)
    except ValueError:
        try: v = float(v)
        except ValueError: pass
    kv[k] = v
if solver == 'gurobi':
    import grb_highs
    Cls = grb_highs.GrbHighs
else:
    import highspy
    Cls = highspy.Highs
objs = {}; res = []
for ev in rec['log']:
    kind, mid = ev[0], ev[1]
    if kind == 'new':
        h = Cls(); objs[mid] = h
        if solver == 'gurobi':
            for k, v in kv.items(): h.m.setParam(k, v)
        continue
    h = objs[mid]
    if kind == 'setOptionValue':
        if solver == 'highs':
            k, v = ev[2]
            if k in kv: continue            # Benchmark-Option hat Vorrang
            h.setOptionValue(k, v)
            for k2, v2 in kv.items(): h.setOptionValue(k2, v2)
        continue
    if kind == 'run':
        t = time.perf_counter(); h.run(); dt = time.perf_counter() - t
        st = h.modelStatusToString(h.getModelStatus())
        o = h.getInfo().objective_function_value
        res.append((dt, o, st, ev[2]))
        continue
    getattr(h, kind)(*ev[2])
tot = sum(r[0] for r in res); ref = sum(r[3][0] for r in res)
agree = sum(1 for r in res if r[2] == 'Optimal' and r[3][2] == 'Optimal' and abs(r[1] - r[3][1]) <= 1e-6 * max(1, abs(r[3][1])))
both = sum(1 for r in res if r[2] == 'Optimal' and r[3][2] == 'Optimal')
print(json.dumps(dict(rec=sys.argv[1].split('/')[-1], solver=solver, opts=kv, solves=len(res), total_s=round(tot, 2), recorded_highs_s=round(ref, 2),
                      max_s=round(max(r[0] for r in res), 2), optimal=sum(1 for r in res if r[2] == 'Optimal'),
                      obj_agree=f'{agree}/{both}', last_obj=res[-1][1], last_ref=res[-1][3][1])), flush=True)
