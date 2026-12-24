"""Figures: python make.py quick|proof|final|sil <ids ...>   (ids like A1 B5, a family letter, or all)
quick: clay preview on the processor. proof: small path traced pictures through the queue. final: full size pictures."""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); os.environ.setdefault('OMP_NUM_THREADS', '2')      # memory is short: every thread of the matrix library keeps its own buffer
import importlib, json, sys, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import sd, studio, folk, mats as m, card, quick as qk
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.abspath(HERE+'/../../Docs/OverhaulV2/figuren'); WORK = card.WORK; GREY = m.clay('#a2a29e')
REG = {}
def figure(id, name, **info):
    def d(fn): REG[id] = (fn, name, info); return fn
    return d
def load(ids):
    for x in 'abcdefghjklmnp':
        if os.path.exists(f'{HERE}/fig_{x}.py'): importlib.import_module('fig_'+x)
    o = []
    for i in ids: o += [k for k in REG] if i == 'all' else [k for k in REG if k[0] == i] if len(i) == 1 else [i]
    return o
def place(id, f):
    """Picture section and place of the grey person, from a small outline made on the processor. Kept until the figure's script changes."""
    import hashlib, inspect, layout
    p = f'{WORK}/cache/lay_{id}_{hashlib.sha1(inspect.getsource(REG[id][0]).encode()).hexdigest()[:10]}.json'
    if not os.path.exists(p):
        v = view(f); fr = v['frame']*1.7; a = qk.quick(f, 320, 400, **{**v, 'frame': fr}, mask=True); q = layout.solve(a, fr, v['target'], v.get('az', 22)); json.dump(q, open(p, 'w'))
    q = json.load(open(p)); return dict(frame=q[0], target=tuple(q[1]), man=tuple(q[2]))
def build(id, man=True):
    fn, name, info = REG[id]; f = fn(); f.id = id; f.name = f'{id} {name}'
    if f.kw.get('man') is not None and not f.kw.get('fixed'): f.kw.update(place(id, f))
    if man and f.kw.get('man') is not None:
        q = f.kw['man']
        if len(q) == 3: a = np.radians(f.kw.get('az', 22)); q = (np.array([-np.cos(a), np.sin(a)])*q[0]-np.array([np.sin(a), np.cos(a)])*q[1]+np.array(f.kw.get('target', (0, 0, 0)))[:2], -f.kw.get('az', 22)+q[2])   # (right in the picture, behind the figure, turn)
        u = f.kw.get('unit', 1); f.add(folk.scale_man(*q) if u == 1 else (folk.grey_legs(q[1]) if u < 1 else folk.scale_man((0, 0), q[1])).at((*q[0], 0), k=1/u), GREY)      # unit: metres that one metre of the model stands for (giants, tiny ones)
    f._human = GREY; return f
def font(s, bold=False): return ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib.ttf' if bold else 'segoeui.ttf'), s)
def sheet(path, ims, cols, labels=None, bg=(214, 214, 212)):
    h = max(i.height for i in ims); w = max(i.width for i in ims); rows = (len(ims)+cols-1)//cols; S = Image.new('RGB', (w*cols, (h+(26 if labels else 0))*rows), bg); d = ImageDraw.Draw(S)
    for k, i in enumerate(ims):
        x, y = k % cols*w, k//cols*(h+(26 if labels else 0)); S.paste(i, (x, y))
        if labels: d.text((x+6, y+h+3), labels[k], (20, 20, 20), font(15))
    S.save(path, quality=88); return S
def im(a): return Image.fromarray((np.clip(a, 0, 1)*255+.5).astype(np.uint8))
def view(f): return {k: f.kw[k] for k in ('az', 'el', 'frame', 'target') if k in f.kw}
SIZE = dict(proof=(560, 700, 64), final=(1000, 1250, 72), pilot=(900, 1125, 60))
def around(f, turns=(0, 78, 180)):
    """The same figure from several sides: one scale for all, every view centred by its own outline."""
    v = view(f); fr = v['frame']*1.8; o = []
    for t in turns:
        az = v.get('az', 22)+t; a = qk.quick(f, 256, 320, **{**v, 'az': az, 'frame': fr}, mask=True); s = fr/320; ys, xs = np.nonzero(a); X = np.flatnonzero(np.bincount(xs, minlength=256) >= 2); Y = np.flatnonzero(np.bincount(ys, minlength=320) >= 2); x0, x1, top, bot = (X[0]-128)*s, (X[-1]+1-128)*s, (160-Y[0])*s, (160-Y[-1]-1)*s; r = np.radians(az); T = np.array(v['target'], float); T[:2] += np.array([-np.cos(r), np.sin(r)])*(x0+x1)/2; o.append([az, max((top-bot)/.88, (x1-x0)/.8/.92), T, top, bot])
    F_ = max(q[1] for q in o); z = v['target'][2]+(max(q[3] for q in o)+min(q[4] for q in o))/2+.01*F_; return [(az, dict(az=az, frame=F_, target=(T[0], T[1], z), el=v.get('el', 4))) for az, _, T, _, _ in o]
def jobs_of(i, cmd, opt):
    """All pictures wanted of one figure."""
    f = build(i, cmd != 'pilot'); W, H, n = SIZE[cmd]; v = view(f); n = int(n*f.kw.get('spp', 1)); o = []
    if cmd == 'pilot': return [studio.shot(f, f'{i}_{k}', W, H, spp=n, human=GREY, **q) for k, (_, q) in enumerate(around(f, opt.get('turns', (0, 78, 180))))]
    for az in opt.get('az', [v.get('az', 22)]): o.append(studio.shot(f, i+(f'_{az}' if 'az' in opt else ''), W, H, spp=n, human=GREY, **{**v, 'az': az}))
    if opt.get('face') and 'face' in f.kw: o.append(studio.shot(f, i+'_face', 560, 700, spp=n, human=GREY, az=opt.get('faz', v.get('az', 22)), el=v.get('el', 4), frame=f.kw.get('faceframe', .46), target=f.kw['face'], S=.7))
    return o
def worker(folder, cmd, opt, ids):
    import traceback
    load(['all']); order = opt['order']
    for i in ids:
        t = time.time()
        try:
            for k, j in enumerate(jobs_of(i, cmd, opt)): card.store(folder, order.index(i)*8+k, j)
            print(i, 'built', f'{time.time()-t:.0f} s', flush=True)
        except Exception: print(i, 'FAILED', chr(10).join(l for l in traceback.format_exc().split(chr(10)) if "^^^" not in l)[-900:], flush=True)
def main(cmd, ids, opt):
    ids = load(ids); t = time.time()
    if cmd == 'quick':
        o = []; lab = []
        for i in ids:
            f = build(i); v = view(f)
            for k, az in enumerate(opt.get('az', [v.get('az', 22)])): o.append(im(qk.quick(f, 280, 350, **{**v, 'az': az}))); lab.append(f'{f.name} az {az}')
            print(i, f'{time.time()-t:.0f} s', len(f.parts), 'parts', flush=True); sheet(f'{WORK}/quick.jpg', o, opt.get('cols', 6), lab)
    if cmd in SIZE:
        import json, subprocess, shutil
        f = opt.get('folder') or card.folder(cmd); n = min(opt.get('n', 4), len(ids)); opt['order'] = ids; env = {**os.environ, 'OMP_NUM_THREADS': '2', 'OPENBLAS_NUM_THREADS': '1'}; P = [subprocess.Popen([sys.executable, '-B', __file__, 'worker', f, cmd, json.dumps(opt), *ids[k::n]], creationflags=0x4000, env=env) for k in range(n if 'folder' not in opt else 0)]; [p.wait() for p in P]; o = []; lab = []
        def keep():      # saved after every place in the queue, an interruption costs at most one picture
          for j, R in card.done(f): a = studio.develop(j, R); p = f'{WORK}/{cmd}_{j["name"]}.png'; studio.save(a, p); np.savez_compressed(f'{WORK}/{cmd}_{j["name"]}.npz', a=(np.clip(R['a'], 0, 1)*255).astype(np.uint8), hum=(np.clip(R['hum'], 0, 1)*255).astype(np.uint8), frame=j['kw'].get('frame', 0), target=j['kw'].get('target', (0, 0, 0)), az=j['kw'].get('az', 22)); o.append(im(a)); lab.append(j['name'])
        keep(); card.run(f, keep); print('ready', f'{time.time()-t:.0f} s', lab, flush=True); shutil.rmtree(f, ignore_errors=True)
        if cmd == 'proof' and o: sheet(f'{WORK}/proof{opt.get("tag", "")}.jpg', o, opt.get('cols', min(4, len(o))), lab)
if __name__ == '__main__':
    sys.modules['make'] = sys.modules['__main__']; a = sys.argv[1:]
    if a[0] == 'worker': import json; worker(a[1], a[2], json.loads(a[3]), a[4:])
    elif a[0] == 'peek':   # peek <picture> <from> <to>: what is ready so far, while the queue still works
        import glob; o = []; lab = []
        for d in sorted(glob.glob(f'{WORK}/jobs/*')):
            for j, R in card.fetch(d, True): o.append(im(studio.develop(j, R))); lab.append(j['name'])
        lo, hi = int(a[2]), int(a[3]); print(lab); sheet(a[1], o[lo:hi], min(4, hi-lo), lab[lo:hi])
    else:
        opt = {}
        for x in [x for x in a if '=' in x]: k, v = x.split('=', 1); opt[k] = eval(v)
        main(a[0], [x for x in a[1:] if '=' not in x], opt)
