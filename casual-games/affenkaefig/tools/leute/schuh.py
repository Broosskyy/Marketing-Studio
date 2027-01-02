# Turnschuh und Stiefel als Abstandsfeld, Ferse bei z = 0, Spitze bei z = 1 (Laenge), x nach aussen, Masse in Schuhlaengen
import sys, os; sys.path[:0] = [os.path.dirname(__file__) + '/../form']
import numpy as np; from sdf import *
def breite(z): return np.interp(z, [0, .06, .18, .38, .60, .74, .86, .95, 1.0], [.06, .115, .135, .128, .172, .182, .155, .098, .03])
def mitte(z): return np.interp(z, [0, .35, .7, 1], [0, .012, .0, -.03])  # Spitze leicht nach innen
def umriss(p): return (np.abs(p[..., 0] - mitte(p[..., 2])) - breite(np.clip(p[..., 2], 0, 1))) * .8
def sohle(p, d=.1): y = p[..., 1]; z = p[..., 2]; u = np.maximum(umriss(p) - .012, np.maximum(-z, z - 1.)); hoch = d + .035 * stp(.25, .0, z) - .0; unten = .03 * stp(.85, 1.02, z); return si(.03, u, np.maximum(y - hoch, unten - y))
def oben(z, hoch): return np.interp(z, [0, .1, .22, .40, .55, .72, .86, .96, 1], [hoch, hoch, hoch, hoch * .93, .345, .255, .205, .16, .09])
def obermaterial(p, hoch=.42):
    x = p[..., 0] - mitte(p[..., 2]); y = p[..., 1]; z = p[..., 2]; b = breite(np.clip(z, 0, 1)) * .97; o = oben(z, hoch); f = np.clip((y - .08) / np.maximum(o - .08, .05), 0, 1.3); schaft = stp(.52, .3, z); b2 = b * mix((1 - f ** 2.6 * .85), 1 - .33 * f, schaft)
    return np.maximum(np.maximum((np.abs(x) - b2) * .75, (y - o) * .8), np.maximum(-z - .0 + .05 * f * schaft, z - .985))
def teile(p, stiefel=False):
    h = .72 if stiefel else .42; x = p[..., 0]; y = p[..., 1]; z = p[..., 2]; u = su(.03, obermaterial(p, h)); loch = si(.02, ell(p, (.006, h + .02, .19), (.098, h - .16 if not stiefel else .5, .15)), .14 - y); u = sm(.02, u, loch)
    zu = si(.02, kap(p, (0, h + .05, .40), (0, .28, .62), .065), obermaterial(p * V(1, .93, 1) - V(0, .012, 0), h + .12)); sn = 9.
    for i in range(6): f = i / 5; zz = .44 + .2 * f; yy = oben(np.float32(zz), h) + .018 - .01 * f; sn = np.minimum(sn, np.minimum(kap(p, (-.062, yy - .018, zz), (.062, yy - .018, zz + .024), .0125), kap(p, (-.062, yy - .018, zz + .024), (.062, yy - .018, zz), .0125)))
    wulst = np.maximum(np.abs(loch) - .018, np.abs(y - h * .98 + .06 * stp(.1, .3, z)) - .03) if not stiefel else 9. + 0 * y
    return np.stack([sohle(p, .13 if stiefel else .1), su(.02, u, wulst) if not stiefel else u, zu, sn], -1)
def netz_(stiefel=False, h=.02): f = lambda p: teile(p, stiefel).min(-1); return netz(f, (-.28, -.03, -.06), (.28, (.8 if stiefel else .55), 1.06), h)
