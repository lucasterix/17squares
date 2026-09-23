"""Rebuild final.json of a pt_runner process from its complete checkpoint file after a crash in the
final checkpoint rename (Windows EPERM).  The result is LABELLED as recovered.
usage: python recover_final_v1.py PROC_DIR STATE_FILE SPEC.json NOTE"""
import json, sys, os, hashlib
pdir, stf, specf, note = sys.argv[1:5]
st = json.load(open(stf)); spec = json.load(open(specf))
tr = [json.loads(l) for l in open(os.path.join(pdir, 'trace.jsonl'))]
fin = {'campaign_id': spec['campaign_id'], 'proc': os.path.basename(pdir.rstrip('/')), 'algo': 'RECOVERED from checkpoint (runner ' + spec.get('runner', 'pt_runner_v1.js') + ')',
       'recovered': True, 'recovery_note': note, 'recovered_from': os.path.basename(stf), 'recovered_from_sha256': hashlib.sha256(open(stf, 'rb').read()).hexdigest(),
       'provenance': {'algo': spec.get('runner'), 'seed': spec['seed'], 'note': 'runner hashes: see pins.json'},
       'sweeps_done': st['sweep'], 'termination_reason': 'sweep_budget (final checkpoint rename failed: EPERM; final.json recovered)',
       'wall_seconds_this_run': None, 'wall_seconds_segments_from_trace': [t['wall_s'] for t in tr if t['sweep'] in (2000, spec['sweeps'])],
       'stats': st['stats'], 'counters': st['counters'], 'retention_counts': tr[-1]['retained'], 'bestE': st['bestE'], 'finalE': [r['E'] for r in st['reps']],
       'rng_state_final': st['rng'], 'final_states': [r['z'] for r in st['reps']], 'best_states': st['bestZ']}
json.dump(fin, open(os.path.join(pdir, 'final.json'), 'w', encoding='utf-8', newline='\n'))
print('recovered', pdir, st['sweep'])
