"""Live dashboard for the tied B&B families of this machine.

    python3 dashboard/server.py [PORT]          (default 8717, open http://localhost:8717 in Windows)

Reads tbnb_f*_c*/events.jsonl incrementally (read-only), the queue log and the process table.
A snapshot per minute goes to ~/s17/dash_history.jsonl (outside the repo) for the throughput charts.
Families shown: DASH_QUEUE (default "8:4,8:2,8:3,8:1") plus every tbnb_f*_c* directory that exists.
"""
import os, sys, json, time, glob, threading, re
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

HERE = os.path.dirname(os.path.abspath(__file__))
LOCAL = os.path.dirname(HERE)
HIST = os.path.expanduser(os.environ.get('DASH_HISTORY', '~/s17/dash_history.jsonl'))
QUEUE = [q.strip() for q in os.environ.get('DASH_QUEUE', '8:4,8:2,8:3,8:1').split(',') if q.strip()]
ONLY_QUEUE = os.environ.get('DASH_ONLY_QUEUE', '1') == '1'
LEAF = {'excluded_lp', 'excluded_lib', 'empty', 'thm_MT23', 'thm_TT14', 'thm_FT4', 'residual'}
LOCK = threading.Lock()


class Family:
    """Incremental reader of one events.jsonl (a prune rewrites the file: then read it again from the start)."""

    def __init__(self, name):
        self.name = name; self.path = os.path.join(LOCAL, name, 'events.jsonl'); self.reset()

    def reset(self):
        self.pos = 0; self.ino = None; self.parent = {}; self.depth = {}; self.res = {}; self.order = []
        self.tail = []; self.buf = ''

    def update(self):
        try:
            st = os.stat(self.path)
        except FileNotFoundError:
            self.reset(); return
        if self.ino is not None and (st.st_ino != self.ino or st.st_size < self.pos):
            self.reset()
        self.ino = st.st_ino
        if st.st_size == self.pos:
            return
        with open(self.path, 'r') as f:
            f.seek(self.pos); chunk = f.read(); self.pos = f.tell()
        chunk = self.buf + chunk
        lines = chunk.split('\n'); self.buf = lines.pop()          # keep a half-written last line
        for line in lines:
            if not line.strip():
                continue
            try:
                e = json.loads(line)
            except ValueError:
                continue
            if e.get('kind') == 'node':
                n = e['node']
                if n['id'] not in self.parent:
                    self.order.append(n['id'])
                self.parent[n['id']] = n.get('parent'); self.depth[n['id']] = n.get('depth', 0)
            elif e.get('kind') == 'result':
                r = e['res']
                m = r.get('M'); need = r.get('need')
                slim = dict(s=r.get('status'), m=m, n=need, t=r.get('secs', 0), l=r.get('lib'),
                            op=r.get('op'), sp=r.get('split'))
                self.res[r['id']] = slim
                self.tail.append((r['id'], slim))
        self.tail = self.tail[-40:]

    def summary(self):
        st = {}; cpu = 0.0
        for r in self.res.values():
            if r['s'] != 'error':
                st[r['s']] = st.get(r['s'], 0) + 1
            cpu += r['t'] or 0
        open_ = sum(1 for i in self.parent if i not in self.res or self.res[i]['s'] == 'error')
        closed = sum(v for k, v in st.items() if k in LEAF)
        return dict(name=self.name, nodes=len(self.parent), done=len(self.res), open=open_, closed=closed,
                    splits=st.get('split', 0), status=st, cpu_h=cpu / 3600,
                    max_depth=max(self.depth.values()) if self.depth else 0,
                    tail=[dict(id=i, depth=self.depth.get(i, 0), **r) for i, r in reversed(self.tail[-14:])])

    def tree(self):
        idx = {i: k for k, i in enumerate(self.order)}
        out = []
        for i in self.order:
            r = self.res.get(i)
            gap = None
            if r and r['m'] is not None and r['n'] is not None:
                gap = round(r['m'] - r['n'], 4)
            p = self.parent.get(i)
            out.append([i, idx.get(p, -1) if p else -1, r['s'] if r else 'open', gap, round(r['t'] or 0) if r else 0])
        return out


FAMS = {}


def fam_names():
    names = ['tbnb_f%s_c%s' % tuple(q.split(':')) for q in QUEUE]
    if not ONLY_QUEUE:
        for d in sorted(glob.glob(os.path.join(LOCAL, 'tbnb_f*_c*'))):
            if os.path.isdir(d) and os.path.basename(d) not in names:
                names.append(os.path.basename(d))
    return names


def refresh():
    with LOCK:
        for n in fam_names():
            FAMS.setdefault(n, Family(n)).update()


def queue_state():
    log = os.path.join(LOCAL, 'log_tbnb_queue_local.txt'); last = {}
    try:
        for line in open(log):
            p = line.split()
            if len(p) >= 3:
                last[p[2]] = (p[1], p[0])
    except FileNotFoundError:
        pass
    return {k: dict(tag=v[0], at=v[1]) for k, v in last.items()}


def procs():
    """running tbnb.py controllers per family -> number of workers (NPAR, the argument after the run directory)"""
    per = {}; tot = 0
    for pid in os.listdir('/proc'):
        if not pid.isdigit():
            continue
        try:
            cmd = open('/proc/%s/cmdline' % pid, 'rb').read().split(b'\0')
        except OSError:
            continue
        cmd = [c.decode(errors='replace') for c in cmd if c]
        k = next((j for j, c in enumerate(cmd) if c.endswith('tbnb.py')), None)
        if k is None or k > 2 or k + 1 >= len(cmd) or "tbnb_f" not in cmd[k + 1]:   # controller only, not its forkserver/workers
            continue
        fam = os.path.basename(cmd[k + 1].rstrip('/'))
        npar = int(cmd[k + 2]) if k + 2 < len(cmd) and cmd[k + 2].isdigit() else 2
        per[fam] = per.get(fam, 0) + npar; tot += npar
    return per, tot


def load_hist(max_age=7 * 86400):
    out = []; now = time.time()
    try:
        for line in open(HIST):
            try:
                h = json.loads(line)
            except ValueError:
                continue
            if now - h['t'] <= max_age:
                out.append(h)
    except FileNotFoundError:
        pass
    return out


def history_loop():
    while True:
        try:
            refresh()
            with LOCK:
                sums = {n: f.summary() for n, f in FAMS.items() if f.parent}
                snap = dict(t=time.time(), f={n: [s['done'], s['open'], s['closed']] for n, s in sums.items()})
            os.makedirs(os.path.dirname(HIST), exist_ok=True)
            with open(HIST, 'a') as h:
                h.write(json.dumps(snap) + '\n')
        except Exception as e:                      # the dashboard must never die
            print('history:', e, flush=True)
        time.sleep(60)


def git_info():
    try:
        head = open(os.path.join(LOCAL, '..', '..', '..', '..', '.git', 'HEAD')).read().strip()
        return head.replace('ref: refs/heads/', '')
    except OSError:
        return '?'


def load_avg():
    try:
        return float(open('/proc/loadavg').read().split()[0])
    except OSError:
        return None


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, body, ctype):
        b = body if isinstance(body, bytes) else body.encode()
        self.send_response(code); self.send_header('Content-Type', ctype)
        self.send_header('Cache-Control', 'no-store'); self.send_header('Content-Length', str(len(b)))
        self.end_headers(); self.wfile.write(b)

    def do_GET(self):
        path, _, qs = self.path.partition('?')
        q = dict(p.split('=', 1) for p in qs.split('&') if '=' in p)
        try:
            if path in ('/', '/index.html'):
                return self.send(200, open(os.path.join(HERE, 'index.html'), 'rb').read(), 'text/html; charset=utf-8')
            if path == '/api/state':
                refresh(); per, tot = procs()
                with LOCK:
                    fams = [FAMS[n].summary() for n in fam_names() if n in FAMS]
                qs_ = queue_state()
                for f in fams:
                    f['queue'] = qs_.get(f['name']); f['procs'] = per.get(f['name'], 0)
                body = dict(now=time.time(), fams=fams, procs=tot, cpus=os.cpu_count(), load=load_avg(),
                            branch=git_info(), host=os.uname().nodename, queue=QUEUE,
                            hist=load_hist(int(q.get('age', 7 * 86400))))
                return self.send(200, json.dumps(body), 'application/json')
            if path == '/api/tree':
                name = q.get('fam', '')
                refresh()
                with LOCK:
                    f = FAMS.get(name)
                    body = json.dumps(dict(name=name, nodes=f.tree() if f else []))
                return self.send(200, body, 'application/json')
            return self.send(404, 'not found', 'text/plain')
        except BrokenPipeError:
            pass
        except Exception as e:
            return self.send(500, repr(e), 'text/plain')


if __name__ == '__main__':
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8717
    refresh()
    threading.Thread(target=history_loop, daemon=True).start()
    print('dashboard on http://localhost:%d  (families: %s)' % (port, ', '.join(fam_names())), flush=True)
    ThreadingHTTPServer(('0.0.0.0', port), H).serve_forever()
