"""Rendering on the graphics card without extra software: a small server on 127.0.0.1 hands jobs to Microsoft Edge (no window), which runs the path tracer with WebGPU.

    submit(jobs)            from a figure script: writes the jobs to disk, runs them through the shared queue, returns the results
    card.py batch <folder>   what the queue starts: Edge opens, renders every job of the folder, closes

Rules of the shared PC: one 128 px tile per draw, one sample per pass, wait after every tile; slow tiles shrink by themselves (render.html). Nothing leaves the machine."""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import glob, hashlib, http.server, json, os, pickle, queue, shutil, subprocess, sys, threading, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.abspath(os.path.join(HERE, '..', '..', '.pipeline', 'figs')); os.makedirs(WORK, exist_ok=True)
EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'; MAIN = os.path.dirname(os.path.abspath(__file__))      # the main copy with the shared queue is found by walking up
while not os.path.exists(MAIN+'/project-nexus/.pipeline/run.py') and os.path.dirname(MAIN) != MAIN: MAIN = os.path.dirname(MAIN)
MAIN = MAIN.replace(os.sep, '/').rstrip('/')+'/project-nexus'; QUEUE = MAIN+'/.pipeline/run.py'
S = {}

class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    def log_message(s, *a): pass
    def handle_one_request(s):
        try: super().handle_one_request()
        except OSError: s.close_connection = True
    def send(s, b, kind='application/octet-stream', code=200): s.send_response(code); s.send_header('Content-Type', kind); s.send_header('Content-Length', str(len(b))); s.end_headers(); s.wfile.write(b)
    def do_GET(s):
        if s.path == '/': return s.send(open(os.path.join(HERE, 'render.html'), 'rb').read(), 'text/html')
        if s.path == '/next':
            try: j = S['jobs'].get(timeout=20)
            except queue.Empty: return s.send(b'{}', 'application/json')
            S['now'] = j; return s.send(json.dumps(j['msg']).encode(), 'application/json')
        if s.path.startswith('/blob/'): return s.send(S['blobs'][s.path[6:]])
        s.send(b'', code=404)
    def do_POST(s):
        b = s.rfile.read(int(s.headers['Content-Length'] or 0)); j = S.get('now')
        if s.path == '/log':
            if j: j['log'].append(b.decode()[:2000])
            else: print('   edge:', b.decode()[:500], flush=True)
        elif s.path == '/fail' and j: j['err'] = b.decode(); j['ev'].set()
        elif s.path.startswith('/done/'): j['raw'] = b; j['n'] = int(s.path[6:]); j['ev'].set()
        s.send(b'')

def put(b): h = hashlib.sha1(b).hexdigest()[:16]; S['blobs'][h] = b; return h

def batch(folder):
    """Render every job file of the folder in one Edge session."""
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Handler); srv.daemon_threads = True; S.update(jobs=queue.Queue(), blobs={}); threading.Thread(target=srv.serve_forever, daemon=True).start(); prof = os.path.join(WORK, 'edge', str(os.getpid()))   # own profile: two runs at once would otherwise share one window
    p = subprocess.Popen([EDGE, '--headless=new', '--guest', '--no-first-run', '--enable-unsafe-webgpu', '--ignore-gpu-blocklist', '--enable-dawn-features=use_dxc,allow_unsafe_apis', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-background-networking', '--disable-extensions', '--user-data-dir='+prof, f'http://127.0.0.1:{srv.server_port}/'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=0x4000)
    try:
        start = time.time(); last = 0
        for path in sorted(glob.glob(folder+'/*.job')):
            if os.path.exists(path+'.npy') or os.path.exists(path+'.err'): continue
            if last and time.time()-start+last*1.1 > 280: print('   rest in the next run', flush=True); break      # one place in the queue stays under five minutes
            t0 = time.time(); q = pickle.load(open(path, 'rb')); S['blobs'].clear(); T = []
            for x in q['tex']: t = np.load(x); T.append(dict(id=put(np.ascontiguousarray(t.transpose(2, 1, 0) if t.ndim == 3 else t.transpose(2, 1, 0, 3)).tobytes()), n=list(t.shape[:3]), c=1 if t.ndim == 3 else 4)); del t
            j = dict(msg=dict(code=put(q['code'].encode()), unif=put(q['unif']), data=put(q['data'].tobytes()), tex=T, W=q['W'], H=q['H'], spp=q['spp'], per=1, tile=128, budget=max(45, min(200, 255-(time.time()-start)))), ev=threading.Event(), log=[]); S['jobs'].put(j)
            if not j['ev'].wait(280): print(os.path.basename(path), 'timeout', flush=True); open(path+'.err', 'w').write('timeout'); break
            if 'err' in j: open(path+'.err', 'w', encoding='utf8').write(j['err']); print(os.path.basename(path), 'failed', flush=True); continue
            if last and j['n'] < .7*q['spp']: print(f'   {q["name"]} only {j["n"]} samples in the rest of the time, again in the next run', flush=True); break
            last = time.time()-t0; np.save(path+'.npy', np.frombuffer(j['raw'], np.float32)*np.float32(q['spp']/j['n']));      # readers divide by the wanted number of samples
            print(f'   {q["name"]} {q["W"]}x{q["H"]} {q["spp"]} spp {time.time()-t0:.1f} s', ', '.join(j['log']), flush=True); S['blobs'].clear()
    finally: subprocess.run(['taskkill', '/PID', str(p.pid), '/T', '/F'], capture_output=True); srv.shutdown(); time.sleep(1); shutil.rmtree(prof, ignore_errors=True)

def store(folder, i, q):
    """Write one job (name, code, unif, data, tex, W, H, spp, kw) into a folder."""
    tex = []
    for k, t in enumerate(q['tex']): p = f'{folder}/{i:03d}_{k}.npy'; np.save(p, t); tex.append(p)
    d = np.zeros((max(len(q['data']), 1), 4), np.float32)
    if len(q['data']): d[:] = q['data']
    pickle.dump({**{k: q[k] for k in ('name', 'code', 'unif', 'W', 'H', 'spp')}, 'kw': q.get('kw', {}), 'data': d, 'tex': tex}, open(f'{folder}/{i:03d}.tmp', 'wb')); os.replace(f'{folder}/{i:03d}.tmp', f'{folder}/{i:03d}.job')

def done(folder):
    """Results that are ready, each one once: its files are gone afterwards."""
    for j, R in fetch(folder, True): yield j, R
    for p in glob.glob(folder+'/*.job.npy')+glob.glob(folder+'/*.job.err'): [os.remove(q) for q in glob.glob(p[:-8]+'_*.npy')+[p[:-4], p]]

class Own:
    """Only one graphics job of this copy stands in the shared lane at a time, however many builders work."""
    def __enter__(s):
        import msvcrt; s.f = open(WORK+'/lane.lock', 'a+b')
        while True:
            try: s.f.seek(0); msvcrt.locking(s.f.fileno(), msvcrt.LK_NBLCK, 1); return s
            except OSError: time.sleep(2)
    def __exit__(s, *_): s.f.close()      # closing lets go of the lock, so does the end of the process

def run(folder, each=None):
    """Send the folder through the shared queue until every job has a result or an error. One run stays under five minutes."""
    left = lambda: [p for p in glob.glob(folder+'/*.job') if not (os.path.exists(p+'.npy') or os.path.exists(p+'.err'))]
    n = len(left())+1
    while left() and len(left()) < n:
        n = len(left())
        with Own(): subprocess.run(['py', '-3.14', QUEUE, 'figures', 'exec', '--', sys.executable, '-B', os.path.abspath(__file__), 'batch', folder], check=False)
        each and each()

def fetch(folder, keep=False):
    """Yields (job, result) with means: rgb, a (figure mask), alb, hum (scale person mask), n, z."""
    for p in sorted(glob.glob(folder+'/*.job')):
        q = pickle.load(open(p, 'rb'))
        if os.path.exists(p+'.err'): print(q['name'], open(p+'.err', encoding='utf8').read()[:1500], flush=True); continue
        if not os.path.exists(p+'.npy'):
            if not keep: print(q['name'], 'no result', flush=True)
            continue
        r = np.load(p+'.npy'); W, H = q['W'], q['H']; n = W*H*4; c = r[:n].reshape(H, W, 4); o = r[n:].reshape(H, W, 2, 4); s = float(q['spp']); yield q, dict(rgb=c[..., :3]/s, a=c[..., 3]/s, alb=o[..., 0, :3]/s, hum=o[..., 0, 3]/s, n=o[..., 1, :3]/s, z=o[..., 1, 3]/s); keep or os.remove(p+'.npy')

def folder(name):
    f = os.path.join(WORK, 'jobs', f'{name}{os.getpid()}'); shutil.rmtree(f, ignore_errors=True); os.makedirs(f); return f

def submit(jobs, name='job'):
    """All in one: jobs from this process, results as fetch()."""
    f = folder(name); [store(f, i, q) for i, q in enumerate(jobs)]; run(f); yield from fetch(f); shutil.rmtree(f, ignore_errors=True)

if __name__ == '__main__' and sys.argv[1:2] == ['batch']: batch(sys.argv[2])
