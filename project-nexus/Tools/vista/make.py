"""Renders pictures. Usage: make.py [final] [name or beginning of a name ...] [spp=64] [w=1280] [build] [ready]
Without final: small draft into out/. With final: full size into Docs/OverhaulV2. build: only builds the scenes (processor), shows size and time. ready: uses scenes that are already built.

Three steps per picture. 1. build: the scene as meshes, on the processor at low priority. 2. shoot: only this uses the graphics card, as a job of the
shared queue (.pipeline/run.py exec), short, in small tiles. 3. develop: light to picture, on the processor again."""
import glob, sys, os, json, time, subprocess, importlib, pickle, re
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); ROOT = os.path.dirname(os.path.dirname(HERE)); OUT = HERE+'/out'; TODO = os.environ.get('VISTA_TODO', OUT+'/todo.json'); QUEUE = 'C:/Nexus/project-nexus/.pipeline/run.py'; BUDGET = 200   # seconds after which a job starts no further picture
READY = OUT+'/ready/'

def resets(since):
    """Driver resets in the Windows log since a time (seconds)."""
    ms = int((time.time()-since)*1000)+2000; q = f"*[System[Provider[@Name='nvlddmkm'] and TimeCreated[timediff(@SystemTime) <= {ms}]]]"
    return subprocess.run(['wevtutil', 'qe', 'System', '/q:'+q, '/f:text', '/c:20'], capture_output=True, text=True, errors='replace').stdout.count('Event[')
def calm(): import ctypes; k = ctypes.windll.kernel32; k.GetCurrentProcess.restype = ctypes.c_void_p; k.SetPriorityClass(ctypes.c_void_p(k.GetCurrentProcess()), 0x4000)   # below normal
def files(): return sorted(glob.glob(HERE+'/scenes/[a-z]*.py'))
def names_in(f):
    if f.endswith('/tafeln.py') or f.endswith('\\tafeln.py'): import inhalt; return ['tafel_'+w['id'] for w in inhalt.WELTEN]
    return re.findall(r"^@(?:shot|sb)\('([^']+)'", open(f, encoding='utf8').read(), re.M)
def wanted(args): a = [x for x in args if '=' not in x and x not in ('final', 'build', 'ready')]; return [n for f in files() for n in names_in(f) if not a or any(n.startswith(x) for x in a)]
def load(names):
    """Imports the scene files that hold the names."""
    from vista import SHOTS
    for f in files():
        if set(names) & set(names_in(f)): importlib.import_module('scenes.'+os.path.basename(f)[:-3])
    return SHOTS
def options(args): return dict(x.split('=') for x in args if '=' in x)

def build(n, args):
    calm(); import vista; vista.room(1300 if n[0] == 'e' and n[1].isdigit() else 1700, '(build)', 3600); t = time.time(); S = load([n]); f, w, h, spp, folder, post = S[n]; s = f(); o = options(args); final = 'final' in args; W = int(o.get('w', w if final else 1280)); H = int(W*h/w); p = dict(s.post); p.update(post); s.rng = None; no = {x for m in s.models for x, _ in m.parts}-set(vista.MATS)
    if no: print(f'{n}: materials missing: {sorted(no)}'); sys.exit(3)
    os.makedirs(READY, exist_ok=True); pickle.dump(dict(scene=s, mats=vista.MATS, order=vista.ORDER, tex=vista.TEXN, w=W, h=H, spp=int(o.get('spp', spp if final else 160)), post=p, folder=folder, final=final), open(READY+n+'.pkl', 'wb'), 4)
    print(f'{n}: {time.time()-t:.0f} s, {len(s.models)} models, {sum(m.tris for m in s.models)/1e6:.2f} M triangles, {sum(len(M) for _, M, _ in s.inst)} instances, {sum(len(M)*s.models[i].tris for i, M, _ in s.inst)/1e6:.0f} M shown; peak {vista.peak():.0f} MB; largest', *(f'{m.tris/1e3:.0f}k:{m.parts[0][0]}' for m in sorted(s.models, key=lambda m: -m.tris)[:4]), flush=True)
def shoot():
    """Whatever fits into memory now is drawn first, the rest stays on the list for the next turn."""
    calm(); t0 = time.time(); import numpy as np, vista; vista.IN_SLOT = True; names = json.load(open(TODO)); names.sort(key=lambda n: os.path.getsize(READY+n+'.pkl')); refused = []
    try: vista.device()
    except vista.NoRoom as e: print('  not enough memory now', e, flush=True); return
    while names and time.time()-t0 < BUDGET:
        n = names.pop(0); t = time.time()
        try:
            vista.room(500+int(os.path.getsize(READY+n+'.pkl')/2**20*2.2), f'({n})', 6); d = pickle.load(open(READY+n+'.pkl', 'rb')); vista.MATS.clear(); vista.MATS.update(d['mats']); vista.ORDER[:] = d['order']; vista.TEXN[:] = d['tex']; pickle.dump({k: v for k, v in d.items() if k not in ('scene', 'tex')}, open(READY+n+'.meta', 'wb'), 4); r = vista.Ready(d['scene'])
        except vista.NoRoom: refused.append(n); d = None; continue
        x, aux = r.shoot(d['w'], d['h'], d['spp']); r.free(); np.savez(f'{OUT}/{n}.npz', x=x.astype(np.float32), a=aux.astype(np.float16)); del d, r; json.dump(names+refused, open(TODO, 'w')); print(f'{n}: {time.time()-t:.0f} s in the slot, peak memory {vista.peak():.0f} MB', flush=True)
def develop(n):
    calm(); import numpy as np, vista; z = np.load(f'{OUT}/{n}.npz'); d = pickle.load(open(READY+n+'.meta', 'rb')); vista.room(400+int(d['w']*d['h']*7e-4), '(develop)', 3600); p = dict(denoise=1.2); p.update(d['post']); img, ev = vista.develop(z['x'].astype(np.float32), aux=z['a'].astype(np.float32), **p); f = f"{ROOT}/Docs/OverhaulV2/{d['folder']}/{n}.jpg" if d['final'] else f'{OUT}/{n}.jpg'; vista.save(img, f, 88 if d['final'] else 91)
    l = img.astype(float) @ [.21, .72, .07]; print(f'{n}: exposure {ev:+.2f}, brightness median {np.median(l):.0f}, 5 % {np.percentile(l, 5):.0f}, 95 % {np.percentile(l, 95):.0f}, {os.path.getsize(f)/1024:.0f} KB -> {f}', flush=True)

def step(*a): return subprocess.run([sys.executable, '-B', HERE+'/make.py', *a]).returncode
def main(args):
    from pathlib import Path; names = wanted(args); tree = Path(HERE).parents[2].name; bad = []; print(len(names), 'pictures:', *names, flush=True)
    while names:
        q = 8 if 'ready' in args else 4; part, names = names[:q], names[q:]; part = [n for n in part if ('ready' in args and os.path.exists(READY+n+'.pkl')) or step('--build', n, *args) == 0 or bad.append(n)]
        if 'build' in args or not part: continue
        if step('--shader'): return 1   # compiled outside the queue
        json.dump(part, open(TODO, 'w')); left = part; tries = 0
        while left:
            t = time.time(); r = subprocess.run(['py', '-3.14', QUEUE, tree, 'exec', '--', sys.executable, '-B', HERE+'/make.py', '--shoot']).returncode; now = json.load(open(TODO)); n = resets(t)
            if n: print(f'STOP: {n} driver events in the Windows log during this job'); return 2
            tries = tries+1 if len(now) == len(left) else 0; left = now
            if left and (r or tries > 40): bad += left; print('job failed', left); break
            if left: time.sleep(20 if tries else 2)   # let others in
        for n in part:
            if n not in bad: step('--develop', n); os.remove(READY+n+'.pkl')
    print('done, no driver events' if not bad else f'not done: {bad}'); return bool(bad)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['--build']: build(a[1], a[2:])
    elif a[:1] == ['--shader']: calm(); import vista; vista.shader()
    elif a[:1] == ['--shoot']: shoot()
    elif a[:1] == ['--develop']: develop(a[1])
    else: sys.exit(main(a))
