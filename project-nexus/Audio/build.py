"""Render clips to Resources/Audio.  build.py [name-prefix ...] [-j N] [--no-music]"""
import sys, time, json, glob, importlib
from multiprocessing import Pool
import dsp
for m in ('sfx_weapons', 'sfx_combat', 'families', 'sfx_fight', 'sfx_suit', 'sfx_motion', 'sfx_forms', 'sfx_vehicles', 'sfx_creatures', 'sfx_world', 'sfx_ui', 'sfx_beings', 'music'):
    if os_ok := glob.glob(f'{dsp.HERE}/{m}.py'):
        importlib.import_module(m)


def one(nm):
    """nm is a clip, or a music group that renders all of its stems together"""
    t = time.time()
    grp = [n for n, c in dsp.CLIPS.items() if c.get('group') == nm]
    if grp:
        out = dsp.CLIPS[grp[0]]['fn'](None, 0)
        pk = 0
        for k, x in out.items():
            y = dsp.write(k or nm, x)
            pk = max(pk, float(abs(y).max()))
        return nm, len(y) / dsp.SR, pk, time.time() - t
    out = {}
    for k, c in dsp.CLIPS.items():
        if c.get('family') == nm:
            out[k] = dsp.finish(c['fn'](dsp.rng(k), c['v']), c['peak'], c['loop'])
    lv = {k: dsp.loud(x) for k, x in out.items()}
    pk = 0
    for k, x in out.items():       # variants of one sound stay within one decibel of each other
        y = dsp.write(k, x * dsp.db(min(0, min(lv.values()) + 1 - lv[k])))
        pk = max(pk, float(abs(y).max()))
    return nm, len(y) / dsp.SR, pk, time.time() - t


def manifest():
    out = [dict(name=n, loop=c['loop'], gain=c['gain'], kind='loop' if c['loop'] and c['kind'] == 'sfx' else c['kind'])
           for n, c in dsp.CLIPS.items()]
    with open(dsp.OUT + '/audio.json', 'w') as f:
        f.write('{"clips":[\n' + ',\n'.join('  ' + json.dumps(o) for o in out) + '\n]}\n')


if __name__ == '__main__':
    a = sys.argv[1:]
    j = int(a[a.index('-j') + 1]) if '-j' in a else 2
    pre = [x for i, x in enumerate(a) if not x.startswith('-') and (i == 0 or a[i - 1] != '-j')]
    names = [n for n, c in dsp.CLIPS.items() if (not pre or any(n.startswith(p) for p in pre))
             and not ('--no-music' in a and c['kind'] == 'music')]
    names = list(dict.fromkeys(dsp.CLIPS[n].get('group') or dsp.CLIPS[n]['family'] for n in names))
    manifest()
    with Pool(j) as p:
        for nm, d, pk, t in p.imap_unordered(one, names, 1):
            print(f'{nm:20s} {d:6.2f}s peak {pk:.3f}  ({t:.1f}s)', flush=True)
