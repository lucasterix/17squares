"""queue helper: python qedit.py add < tasks.jsonl   |   python qedit.py drop '<python predicate on t>'
Writes queue/tasks.jsonl atomically (tmp file in the same dir + os.replace)."""
import os, sys, json
Q = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'queue', 'tasks.jsonl')
L = [json.loads(l) for l in open(Q) if l.strip()]
if sys.argv[1] == 'add':
    new = [json.loads(l) for l in sys.stdin if l.strip()]
    L += new
    print('added', len(new))
elif sys.argv[1] == 'drop':
    pred = eval('lambda t: ' + sys.argv[2])
    n0 = len(L); L = [t for t in L if not pred(t)]
    print('dropped', n0 - len(L))
tmp = Q + '.tmp'
open(tmp, 'w').write(''.join(json.dumps(t) + '\n' for t in L))
os.replace(tmp, Q)
print('tasks', len(L))
