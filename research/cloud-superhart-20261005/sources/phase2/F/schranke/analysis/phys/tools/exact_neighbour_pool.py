"""Eigene sequenzielle Prüfkette der neun übrigen Nachbargruppen.

Dies prüft bedingte Gruppenverbote, keinen vollständigen Testknoten.
"""
import json, os, resource, subprocess, sys
from pathlib import Path

S = Path(os.environ['S'])
FREE = '1,6,7,8,9,15,16'

def run(command, logfile):
    subprocess.run(['date'], check=True)
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    with logfile.open('w') as stream:
        child = subprocess.Popen(command, cwd=S, stdout=stream,
                                 stderr=subprocess.STDOUT)
        print(json.dumps({'own_pid': os.getpid(), 'child_pid': child.pid,
                          'log': str(logfile), 'command': command}), flush=True)
        status = child.wait()
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    return {'exit_code': status,
            'cpu': after.ru_utime + after.ru_stime - before.ru_utime - before.ru_stime,
            'log': str(logfile)}

def main():
    records = []
    for label in [2,3,4,5,10,11,12,13,14]:
        tag = f'charge_grid_0_grow{label}_exact'
        source = ('state/charge_grid_0_skeleton11_opt.pkl' if label == 12
                  else f'state/charge_grid_0_grow{label}_union.pkl')
        cert = f'data/{tag}.json'
        record = {'label': label, 'certificate': cert}
        commands = [
            ('export', [sys.executable, 'tools/export_pose_charge_group.py',
             source, 'data/charge_grid_0_allneighbours_cover.json',
             f'data/charge_grid_0_grow{label}_guide.json', '--tag', tag,
             '--free-labels', FREE, '--band-coupled']),
            ('python', [sys.executable, 'tools/verify_pose_charge_group.py', cert]),
            ('js', ['node', 'tools/verify_pose_charge_group.js', cert])]
        for kind, command in commands:
            record[kind] = run(command, Path('logs', tag+'_'+kind+'.log'))
            if record[kind]['exit_code']:
                break
        records.append(record)
        Path('data/charge_grid_0_exact_neighbour_pool.json').write_text(
            json.dumps({'completed': records, 'whole_test_node_closed': False}, indent=2))
        print('GROUP '+json.dumps(record), flush=True)
        if any(v.get('exit_code', 0) for v in record.values() if isinstance(v, dict)):
            break

if __name__ == '__main__':
    main()
