"""Modelle von Poly Haven (CC0) als glTF holen, im Zielordner starten: python3 hol.py 1k tree_small_02 fir_sapling_medium grass_medium_01 grass_medium_02 -> mod/<name>/"""
import json,subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor as P
J=[]
for a in sys.argv[2:]:
    if not os.path.exists('f_'+a+'.json'): subprocess.run(['curl','-sf','-m','30','-A','Mozilla/5.0','-o','f_'+a+'.json','https://api.polyhaven.com/files/'+a],check=True)
    d=json.load(open('f_'+a+'.json'))['gltf'][sys.argv[1]]['gltf']; o=f'mod/{a}'; J.append((d['url'],f'{o}/{a}.gltf'))
    J+=[(v['url'],f'{o}/{k}') for k,v in d['include'].items()]
def f(q):
    u,p=q; os.makedirs(os.path.dirname(p),exist_ok=True)
    if os.path.exists(p): return
    r=subprocess.run(['curl','-sf','-m','100','-A','Mozilla/5.0','-o',p,u]); 
    if r.returncode: print('FEHLT',p,r.returncode)
with P(6) as p: list(p.map(f,J))
