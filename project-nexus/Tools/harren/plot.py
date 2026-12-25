"""Quick picture of the plan from above, for the eye."""
from plan import *
from PIL import Image, ImageDraw
def plan(fn, x0=-640, x1=640, z0=-200, z1=1080, n=1100, extra=None):
    x, z = np.meshgrid(np.linspace(x0, x1, n), np.linspace(z1, z0, int(n*(z1-z0)/(x1-x0)))); y = height(x, z); px = (x1-x0)/n; gx, gz = np.gradient(y, px); s = np.clip(.75+(-gx*.5+gz*.5)*.5, .2, 1.2); g = np.hypot(gx, gz); C = np.stack([x*0+.45, x*0+.58, x*0+.28], 2)
    c, e = crop(x, z); C[c == 1] = (.85, .7, .35); C[c == 2] = (.5, .38, .26); C[c == 3] = (.4, .62, .3); w = wood(x, z); C = C*(1-w[..., None]*.7)+np.array([.1, .25, .1])*w[..., None]*.7; C = np.where((g > .9)[..., None], (.6, .56, .5), C); C = np.where((roads_d(x, z) < 0)[..., None], (.62, .5, .38), C); C = np.where((y < 0)[..., None], (.25, .45, .6), C); C = C*s[..., None]
    im = Image.fromarray((np.clip(C, 0, 1)*255).astype(np.uint8)); d = ImageDraw.Draw(im); f = lambda p: ((p[0]-x0)/px, (z1-p[1])/px)
    if extra: extra(d, f)
    im.save(fn); print('height', y.min(), y.max()); return y
if __name__ == '__main__':
    import time; t = time.time(); O = sys.argv[1]; plan(O+'/plan.png'); print(time.time()-t); plan(O+'/town.png', -70, 260, 230, 480)
    for n, r in ROADS.items(): L = r['line']; print(n, round(L.L), 'y', r['y'].min().round(1), r['y'].max().round(1), 'grade', np.abs(np.gradient(r['y'], L.s)).max().round(2))
    print('bridge', BRIDGE, BYAW, 'mill', MILL, MILLYAW, 'ferry', FERRY)
