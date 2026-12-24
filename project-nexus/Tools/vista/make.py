"""Renders pictures. Usage: make.py [final] [name or beginning of a name ...] [spp=64] [w=1280] [build] [ready]
Without final: small draft into out/. With final: full size into Docs/OverhaulV2. build: only builds the scenes (processor), shows size and time. ready: uses scenes that are already built.

Three steps per picture. 1. build: the scene as meshes, on the processor at low priority. 2. shoot: only this uses the graphics card, as a job of the
shared queue (.pipeline/run.py exec), short, in small tiles. 3. develop: light to picture, on the processor again."""
import glob, sys, os, json, time, subprocess, importlib, pickle, re
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); ROOT = os.path.dirname(os.path.dirname(HERE)); OUT = HERE+'/out'; MAIN = ROOT.split('/wt/')[0]+'/project-nexus' if '/wt/' in ROOT else ROOT; TODO = os.environ.get('VISTA_TODO', OUT+'/todo.json'); QUEUE = MAIN+'/.pipeline/run.py'; BUDGET = 200   # seconds after which a job starts no further picture
READY = OUT+'/ready/'; PEAK = OUT+'/peaks.json'; ROOM = 1000e6; RAW = 250e6; STORE = 450e6   # bytes on the disk for scenes waiting for the card, raw buffers (kept for another development) and cached trees and grounds
def size(fs): return sum(os.path.getsize(f) for f in fs if os.path.exists(f))
def trim(pattern, limit):
    """Removes the oldest own intermediate files until the rest fits the limit."""
    fs = sorted(glob.glob(pattern), key=os.path.getmtime)
    while fs and size(fs) > limit: os.remove(fs.pop(0))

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
    calm(); import vista; known = json.load(open(PEAK)) if os.path.exists(PEAK) else {}; vista.room(int(known[n]*1.1)+100 if n in known else 1700, '(build)', 3600); t = time.time(); S = load([n]); f, w, h, spp, folder, post = S[n]; s = f(); o = options(args); final = 'final' in args; W = int(o.get('w', w if final else 1280)); H = int(W*h/w); p = dict(s.post); p.update(post); s.rng = None; no = {x for m in s.models for x, _ in m.parts}-set(vista.MATS)
    if no: print(f'{n}: materials missing: {sorted(no)}'); sys.exit(3)
    import numpy as np; odd = sorted({x for m in s.models for x, g in m.parts if not np.isfinite(np.ptp(g.v)) or np.abs(g.v).max(initial=0) > 1e6}) + ['a placement']*(not all(np.isfinite(np.asarray(M, float)).all() for _, M, _ in s.inst))
    if odd: print(f'{n}: invalid numbers in {odd}, not drawn'); sys.exit(3)   # they must never reach the card
    os.makedirs(READY, exist_ok=True); fh = open(READY+n+'.tmp', 'wb'); pickle.dump(dict(scene=s, mats=vista.MATS, order=vista.ORDER, tex=vista.TEXN, w=W, h=H, spp=int(o.get('spp', spp if final else 160)), post=p, folder=folder, final=final), fh, 4); fh.close(); os.replace(READY+n+'.tmp', READY+n+'.pkl')
    known = json.load(open(PEAK)) if os.path.exists(PEAK) else {}; known[n] = round(vista.peak()); json.dump(known, open(PEAK, 'w'))
    print(f'{n}: {time.time()-t:.0f} s, {len(s.models)} models, {sum(m.tris for m in s.models)/1e6:.2f} M triangles, {sum(len(M) for _, M, _ in s.inst)} instances, {sum(len(M)*s.models[i].tris for i, M, _ in s.inst)/1e6:.0f} M shown; peak {vista.peak():.0f} MB; largest', *(f'{m.tris/1e3:.0f}k:{m.parts[0][0]}' for m in sorted(s.models, key=lambda m: -m.tris)[:4]), flush=True)
def shoot():
    """Whatever fits into memory now is drawn first, the rest stays on the list for the next turn."""
    calm(); t0 = time.time(); import numpy as np, vista; vista.IN_SLOT = True; names = [n for n in json.load(open(TODO)) if os.path.exists(READY+n+'.pkl')]; names.sort(key=lambda n: os.path.getsize(READY+n+'.pkl')); refused = []
    try: vista.device()
    except vista.NoRoom as e: print('  not enough memory now', e, flush=True); return
    while names and time.time()-t0 < BUDGET:
        n = names.pop(0); t = time.time()
        try:
            vista.room(500+int(os.path.getsize(READY+n+'.pkl')/2**20*3.0), f'({n})', 6); d = pickle.load(open(READY+n+'.pkl', 'rb')); vista.MATS.clear(); vista.MATS.update(d['mats']); vista.ORDER[:] = d['order']; vista.TEXN[:] = d['tex']; pickle.dump({k: v for k, v in d.items() if k not in ('scene', 'tex')}, open(READY+n+'.meta', 'wb'), 4); r = vista.Ready(d['scene'])
        except vista.NoRoom: refused.append(n); d = None; continue
        x, aux = r.shoot(d['w'], d['h'], d['spp']); r.free(); np.savez(f'{OUT}/{n}.npz', x=x.astype(np.float32), a=aux.astype(np.float16)); del d, r; os.remove(READY+n+'.pkl'); print(f'{n}: {time.time()-t:.0f} s in the slot, peak memory {vista.peak():.0f} MB', flush=True)
def develop(n, **other):
    """Light to picture. other: changed values of a picture whose raw buffer is still there, for example ev=.2"""
    calm(); import numpy as np, vista; z = np.load(f'{OUT}/{n}.npz'); d = pickle.load(open(READY+n+'.meta', 'rb')); vista.room(400+int(d['w']*d['h']*7e-4), '(develop)', 3600); p = dict(denoise=1.2); p.update(d['post']); p.update(other); img, ev = vista.develop(z['x'].astype(np.float32), aux=z['a'].astype(np.float32), **p); f = f"{ROOT}/Docs/OverhaulV2/{d['folder']}/{n}.jpg" if d['final'] else f'{OUT}/{n}.jpg'; vista.save(img, f, 88 if d['final'] else 91)
    l = img.astype(float) @ [.21, .72, .07]; print(f'{n}: exposure {ev:+.2f}, brightness median {np.median(l):.0f}, 5 % {np.percentile(l, 5):.0f}, 95 % {np.percentile(l, 95):.0f}, {os.path.getsize(f)/1024:.0f} KB -> {f}', flush=True)

def step(*a): return subprocess.run([sys.executable, '-B', HERE+'/make.py', *a]).returncode
def main(args):
    """Works like a stream, so that the disk stays free: one thread builds as long as the waiting scenes take less than ROOM, the card draws whatever is ready when its turn comes, then pictures are developed and the scenes are gone."""
    import threading; from pathlib import Path; names = wanted(args); tree = Path(HERE).parents[2].name; bad = []; print(len(names), 'pictures:', *names, flush=True); os.makedirs(READY, exist_ok=True); trim(OUT+'/cache/*.pkl', STORE); only = 'build' in args; pk = lambda n: READY+n+'.pkl'; built = []
    def work():
        for n in names:
            while not only and size(pk(k) for k in names) > ROOM: time.sleep(3)
            if ('ready' in args and os.path.exists(pk(n))) or step('--build', n, *args) == 0: built.append(n)
            else: bad.append(n)
    if only: work(); print('done' if not bad else f'not done: {bad}'); return bool(bad)
    if step('--shader'): return 1   # compiled outside the queue
    th = threading.Thread(target=work, daemon=True); th.start(); left = list(names); tries = 0
    while [n for n in left if n not in bad]:
        have = [n for n in left if n in built]
        if not have or (th.is_alive() and len(have) < 4 and size(pk(k) for k in names) < ROOM*.8): time.sleep(2); continue
        json.dump(left, open(TODO, 'w')); t = time.time(); r = subprocess.run(['py', '-3.14', QUEUE, tree, 'exec', '--', sys.executable, '-B', HERE+'/make.py', '--shoot']).returncode; n = resets(t); shot = [n for n in left if n in built and not os.path.exists(pk(n))]
        if n: print(f'STOP: {n} driver events in the Windows log during this job'); os._exit(2)
        for k in shot: step('--develop', k); left.remove(k)
        trim(OUT+'/*.npz', RAW); tries = 0 if shot else tries+1
        if r and not shot or tries > 40: bad += [n for n in left if n not in bad]; print('job failed', left); break
        if not shot: time.sleep(20)   # let others in
    th.join(); print('done, no driver events' if not bad else f'not done: {bad}'); return bool(bad)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['--build']: build(a[1], a[2:])
    elif a[:1] == ['--shader']: calm(); import vista; vista.shader()
    elif a[:1] == ['--shoot']: shoot()
    elif a[:1] == ['--develop']: develop(a[1], **{k: float(v) for k, v in options(a[2:]).items()})
    else: sys.exit(main(a))
