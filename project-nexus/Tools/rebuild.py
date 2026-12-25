"""Builds every generated asset again in a separate copy of the project and compares it with the shipped files.

The shipped files are only read. Everything is written below the work folder (default .pipeline/rebuild).
  python Tools/rebuild.py                    copy, build all stages, compare
  python Tools/rebuild.py --only weapons     only jobs whose name contains the word, or a list a:x,b:y of full names (inputs come from the shipped files)
  python Tools/rebuild.py --compare          only compare again
Options: --work DIR, --jobs N, --keep (leave the shipped files in the copy as inputs)
Needs the packages of Tools/requirements-art.txt and ffmpeg. Start it with the Python that has them.
"""
import argparse, collections, concurrent.futures as cf, glob, hashlib, json, os, shutil, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); R = 'Unity/Assets/Nexus/Resources'
MADE = ('Models', 'Textures', 'Audio', 'Anims')                                    # folders that hold nothing but generated files
SINGLE = ('Data/layout.json', 'Data/triad.json', 'UI/icons.png', 'UI/icons.txt', 'UI/items.png', 'UI/items.txt', 'UI/map.jpg')

OLDER = {j: v for v, l in json.load(open(os.path.join(HERE, 'rebuild_older.json'), encoding='utf8')).items() if v != 'info' for j in l}      # models that were exported before the generator changed
def names():
    """Output names per script, read from the scripts themselves."""
    code = ("import sys,os,json;sys.path.insert(0,os.getcwd());import city_houses as h,city_land as l,city_towers as t,city_nature as n,city_props as p;"
            "own=[k for k in p.P_ if k not in n.NAT];import city_places as c,city_places2,city_props2 as k,city_quarter as q,city_works as w,creatures as e,weapons as g,textures as x,cast as s;"
            "print('@@'+json.dumps(dict(houses=list(h.HOUSES),land=list(l.LAND),towers=list(t.TOWERS),nature=list(n.NAT),props=own,places=[i for i in list(c.PLACES)+list(c.PARTS) if i not in('foundry','tech_dome','metro_entry','uc_water')],"
            "props2=list(k.KIT),works=[a for a,v in w.CAT.items() if v['group'] in('ware','works','tech')],quarter=[a for a,v in q.CAT.items() if v['group'] not in('ware','works','tech')],"
            "creatures=list(e.ALL),weapons=list(g.ALL),textures=[f.__name__ for f in x.ALL],cast=list(s.CAST),bases=list(s.BASES))))")
    o = subprocess.run([sys.executable, '-c', code], cwd=ART, env=ENV, capture_output=True, text=True)
    if '@@' not in o.stdout: sys.exit(o.stderr[-3000:])
    return json.loads(o.stdout.split('@@')[1].splitlines()[0])

def stages():
    n = names(); J = lambda s, l, *x: [(f'{s}:{i}', [s+'.py', i, *x]) for i in l]
    return [
        [('people:'+i, ['people.py', i, '-x']) for i in n['cast']+n['bases']]
        + J('textures', n['textures']) + J('city_mats', ['cobble', 'brick', 'corrugated', 'slate'])
        + [('exosuit:'+k+q, ['exosuit.py', k, '-x', *(['-lo'] if q else [])]) for k in ('halcyon', 'basalt') for q in ('', '_lo')]
        + [('juno_v1', ['juno.py', '-x']), ('anim', ['anim.py']), ('icons', ['ui/icons.py'])]
        + [('vehicles:'+v, [f'vehicles_{v}.py', 'x']) for v in ('kestrel', 'rally', 'bastion', 'colossus', 'sprinter', 'traffic', 'flyers')]
        + J('weapons', n['weapons'], '--nop') + J('creatures', n['creatures'], '--nop')
        + J('city_houses', n['houses']) + J('city_land', n['land']) + J('city_towers', n['towers']) + J('city_nature', n['nature']) + J('city_props', n['props'])
        + J('city_places', n['places']) + J('city_places2', ['foundry', 'tech_dome', 'metro_entry', 'uc_water']) + J('city_props2', n['props2']) + J('city_quarter', n['quarter']) + J('city_works', n['works'])
        + J('city_gorge', ['terrain', 'bridges', 'isles', 'scar', 'props'])
        + [('city_birds', ['city_birds.py']), ('city_streets', ['city_streets.py']), ('city_props2:rail', ['city_props2.py', 'rail']), ('city_nature:big', ['city_nature.py', 'big'])]
        + [('audio', ['../Audio/build.py', '-j', str(max(2, A.jobs//3))])],
        [('city_mats:trim', ['city_mats.py', 'trim']), ('city_shore', ['city_shore.py']), ('city_layout', ['city_layout.py'])],
        [('city_ground2:'+i, ['city_ground2.py', i]) for i in isles()],                    # needs city_pits.json from the first layout
        [('city_layout:2', ['city_layout.py'])],                                            # again, now that things can stand on the ground pieces
        [('city_far', ['city_far.py']), ('gorge_falls', ['../Tools/sky/gorge_falls.py'])],
        [('map', ['ui/map.py']), ('items', ['ui/items.py'])],
    ]

def isles():
    o = subprocess.run([sys.executable, '-c', "import city_plan2 as P;print('@@'+' '.join(P.ISLE))"], cwd=ART, env=ENV, capture_output=True, text=True); return o.stdout.split('@@')[1].split()

def run(job):
    name, cmd = job; t = time.time(); log = os.path.join(LOGS, name.replace(':', '_')+'.log')
    with open(log, 'w', encoding='utf8') as f: c = subprocess.run([sys.executable, *cmd], cwd=ART, env=dict(ENV, NX_TRIM=OLDER.get(name, '')), stdout=f, stderr=subprocess.STDOUT).returncode
    print(f'{"ok  " if c == 0 else "FAIL"} {name} {time.time()-t:.0f} s', flush=True); return dict(name=name, code=c, seconds=round(time.time()-t, 1), cmd=cmd)

if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--work', default=os.path.join(ROOT, '.pipeline', 'rebuild')); a.add_argument('--jobs', type=int, default=max(2, (os.cpu_count() or 4)-3)); a.add_argument('--only', default=''); a.add_argument('--compare', action='store_true'); a.add_argument('--keep', action='store_true')
    A = a.parse_args(); W = os.path.abspath(A.work); T = os.path.join(W, 'tree'); ART = os.path.join(T, 'Art'); LOGS = os.path.join(W, 'logs')
    if os.path.commonpath([W, os.path.join(ROOT, 'Unity')]) == os.path.join(ROOT, 'Unity'): sys.exit('The work folder must not lie inside the Unity project.')
    ENV = dict(os.environ, PYTHONHASHSEED='0', PYTHONUTF8='1', PYTHONDONTWRITEBYTECODE='1', NX_CORNER_SHADE='1', NEXUS_TMP=os.path.join(W, 'drafts'), SHOTS=os.path.join(W, 'drafts', ''), OUT=os.path.join(W, 'items'), OMP_NUM_THREADS='2', OPENBLAS_NUM_THREADS='2')
    if not A.compare:
        if not os.path.isdir(T):
            for d in ('Art', 'Audio', 'Tools', R, 'Docs/previews'):
                if os.path.isdir(os.path.join(ROOT, d)): shutil.copytree(os.path.join(ROOT, d), os.path.join(T, d), ignore=shutil.ignore_patterns('__pycache__', '*.meta'))
        for d in (LOGS, ENV['NEXUS_TMP'], ENV['OUT']): os.makedirs(d, exist_ok=True)
        if not A.keep and not A.only:                                              # from nothing: a step that needs a shipped file has to fail
            for d in MADE:
                for f in glob.glob(os.path.join(T, R, d, '**', '*.*'), recursive=True):
                    if os.path.isfile(f): os.remove(f)
            for f in SINGLE: os.path.exists(os.path.join(T, R, f)) and os.remove(os.path.join(T, R, f))
            pits = os.path.join(ART, 'city_pits.json'); os.path.exists(pits) and os.remove(pits)
        done = []; t0 = time.time()
        for s in stages():
            s = [j for j in s if any(o == j[0] or o in j[0] and ':' not in o for o in A.only.split(','))]
            with cf.ThreadPoolExecutor(A.jobs) as p: done += list(p.map(run, s))
        json.dump(done, open(os.path.join(W, 'jobs.json'), 'w'), indent=0); print(f'{len(done)} jobs, {sum(d["code"] != 0 for d in done)} failed, {(time.time()-t0)/60:.1f} min')
    sys.path.insert(0, HERE)
    import rebuild_compare
    rebuild_compare.report(os.path.join(T, R), os.path.join(ROOT, R), os.path.join(W, 'report.json'))
