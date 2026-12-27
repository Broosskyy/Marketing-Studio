import * as T from 'three';
import D from './mapdata.js';
import { C, E, M, patch, part, box, cube, cyl, mesh, geoOf, lit, bulbs, sign, rnd } from './kit.js';
import { U, NOISE } from './gfx.js';

// Mendig aus OpenStreetMap: Haeuser, Strassen, Wald, Wasser. Gebaut wird in Kacheln rund um den Spieler.
const [X0, X1, Z0, Z1] = D.box, CH = 256, W = X1 - X0, H = Z1 - Z0;
const words = s => new Int16Array(Uint8Array.from(atob(s), c => c.charCodeAt(0)).buffer);
const h2 = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
const WIDTH = [13, 8, 6.8, 6, 4.2, 3.2, 1.8, 32, 14];
const key = (a, b) => a + ',' + b;

let world;
export function loadMap() {
  if (world) return world;
  const roads = [], builds = [], areas = [];
  const read = (s, n, f) => { const a = words(s); for (let i = 0; i < a.length;) { const h = Array.from(a.subarray(i, i + n)), c = a[i + n]; i += n + 1; const p = new Float32Array(c * 2); for (let k = 0; k < c * 2; k++) p[k] = a[i + k] / 4; i += c * 2; f(h, p); } };
  read(D.roads, 2, ([t, n], p) => roads.push({ t, n: D.names[n] || '', p })); read(D.areas, 1, ([t], p) => areas.push({ t, p }));
  // Zufahrt: vom naechsten echten Weg zum Festivaltor und auf die Rollbahn
  const link = (x, z, ty) => { let b, bd = 1e9; for (const r of roads) if (ty.includes(r.t)) for (let i = 0; i < r.p.length; i += 2) { const d = Math.hypot(r.p[i] - x, r.p[i + 1] - z); if (d < bd) { bd = d; b = [r.p[i], r.p[i + 1]]; } } roads.push({ t: 4, n: 'Festivalzufahrt', p: new Float32Array([x, z, ...b]) }); }; link(0, 76, [2, 3, 4]); link(0, 76, [8]);
  const cells = new Map(), CS = 48;
  read(D.builds, 2, ([k, l], p) => {
    let a = 1e9, b = -1e9, c = 1e9, d = -1e9, ar = 0; const n = p.length / 2; for (let i = 0; i < n; i++) { a = Math.min(a, p[i * 2]); b = Math.max(b, p[i * 2]); c = Math.min(c, p[i * 2 + 1]); d = Math.max(d, p[i * 2 + 1]); const j = (i + 1) % n; ar += p[i * 2] * p[j * 2 + 1] - p[j * 2] * p[i * 2 + 1]; }
    const x = (a + b) / 2, z = (c + d) / 2, r = h2(x, z), B = { k, p, x, z, x0: a, x1: b, z0: c, z1: d, area: Math.abs(ar / 2), r }; if (Math.hypot(x, z) < 45) return; // Platz fuer die Buehne
    B.h = l ? l * 2.9 + 0.6 : k === 0 ? (r < 0.25 ? 3.6 : r < 0.85 ? 6.2 : 8.8) : k === 1 ? 6 + r * 3 : k === 2 ? 9 : 2.7; builds.push(B);
    for (let i = Math.floor((a - 3) / CS); i <= Math.floor((b + 3) / CS); i++) for (let j = Math.floor((c - 3) / CS); j <= Math.floor((d + 3) / CS); j++) { const q = key(i, j); cells.has(q) || cells.set(q, []); cells.get(q).push(B); }
  });
  // Karte malen: Bodenfarbe, dazu Maske (rot Wasser, gruen Wald, blau Strasse)
  const S = 2048, mk = () => { const c = document.createElement('canvas'); c.width = c.height = S; return c; }, col = mk(), mask = mk(), mini = mk(), g = col.getContext('2d'), m = mask.getContext('2d', { willReadFrequently: true }), n = mini.getContext('2d'), sx = S / W, sz = S / H;
  const trace = (c, p, close) => { c.beginPath(); for (let i = 0; i < p.length; i += 2) c[i ? 'lineTo' : 'moveTo']((p[i] - X0) * sx, (p[i + 1] - Z0) * sz); close && c.closePath(); };
  const AC = { 1: '#0d2a38', 2: '#1c2c14', 3: '#33401d', 4: '#46472c', 5: '#8a7440', 6: '#48602a', 7: '#5a5650', 8: '#6a5a48', 9: '#3a3a3f' }, MC = { 1: '#2f6f96', 2: '#29482a', 3: '#3a4f2c', 4: '#4b4038', 5: '#574a34', 6: '#40552f', 7: '#4a4650', 8: '#5c4c40', 9: '#6b6874' };
  g.fillStyle = '#566030'; g.fillRect(0, 0, S, S); n.fillStyle = '#3d472c'; n.fillRect(0, 0, S, S); m.fillStyle = '#000'; m.fillRect(0, 0, S, S);
  areas.forEach(({ t, p }, i) => { trace(g, p, 1); g.fillStyle = AC[t]; if (t === 5) { const v = h2(i, 3); g.fillStyle = v < 0.35 ? '#8f7a3e' : v < 0.6 ? '#5b6b2a' : v < 0.8 ? '#6e5838' : '#a08a48'; } g.fill(); trace(n, p, 1); n.fillStyle = MC[t]; n.fill(); if (t < 3 || t === 9) { trace(m, p, 1); m.fillStyle = t === 1 ? '#f00' : t === 2 ? '#0f0' : '#00f'; m.fill(); } });
  for (const r of [...roads].sort((a, b) => b.t - a.t)) { const w = WIDTH[r.t] * sx; trace(m, r.p); m.strokeStyle = r.t < 6 || r.t > 6 ? '#00f' : '#000'; m.lineWidth = Math.max(1.2, w + (r.t > 0 && r.t < 4 ? 1.1 : 0.6)); m.stroke(); if (r.t === 6 || r.t === 5) { trace(g, r.p); g.strokeStyle = '#6a5a40'; g.lineWidth = Math.max(0.7, w); g.stroke(); } if (r.t !== 6) { trace(n, r.p); n.strokeStyle = ['#ffb52e', '#ffe0a0', '#fff3dd', '#e6dccf', '#a89e98', '#7d6a50', '', '#c8c4d0', '#8f8b98'][r.t]; n.lineWidth = Math.max(r.t < 4 ? 2.2 : 1, w); n.stroke(); } }
  n.fillStyle = '#8d7f78'; builds.forEach(b => { trace(n, b.p, 1); n.fill(); });
  const md = m.getImageData(0, 0, S, S).data, at = (x, z) => { const i = Math.floor((x - X0) * sx), j = Math.floor((z - Z0) * sz); return i < 0 || j < 0 || i >= S || j >= S ? -1 : (j * S + i) * 4; };
  // Strassennetz fuer Navigation und Verkehr
  const nodes = [], idx = new Map(), node = (x, z) => { const k = key(Math.round(x * 4), Math.round(z * 4)); if (!idx.has(k)) { idx.set(k, nodes.length); nodes.push({ x, z, e: [], c: -1 }); } return idx.get(k); };
  for (const r of roads) if (r.t !== 6) for (let i = 2; i < r.p.length; i += 2) { const a = node(r.p[i - 2], r.p[i - 1]), b = node(r.p[i], r.p[i + 1]); if (a === b) continue; const d = Math.hypot(nodes[a].x - nodes[b].x, nodes[a].z - nodes[b].z); nodes[a].e.push([b, d, r.t, r.n]); nodes[b].e.push([a, d, r.t, r.n]); }
  let best = 0, bc = 0; nodes.forEach((q, i) => { if (q.c >= 0) return; let c = 0; const st = [i]; q.c = i; while (st.length) { const u = st.pop(); c++; for (const [v] of nodes[u].e) if (nodes[v].c < 0) { nodes[v].c = i; st.push(v); } } if (c > best) { best = c; bc = i; } });
  const near = (x, z, max = 5) => { let b = -1, bd = 1e12; for (let i = 0; i < nodes.length; i++) { const q = nodes[i]; if (q.c !== bc || !q.e.some(e => e[2] <= max)) continue; const d = (q.x - x) ** 2 + (q.z - z) ** 2; if (d < bd) { bd = d; b = i; } } return b; };
  const route = (a, b) => { // A*
    const g = new Map([[a, 0]]), from = new Map(), heap = [[0, a]], done = new Set(), B = nodes[b], push = x => { heap.push(x); let i = heap.length - 1; while (i) { const p = (i - 1) >> 1; if (heap[p][0] <= heap[i][0]) break; [heap[p], heap[i]] = [heap[i], heap[p]]; i = p; } }, pop = () => { const t = heap[0], l = heap.pop(); if (heap.length) { heap[0] = l; let i = 0; for (;;) { let c = 2 * i + 1; if (c >= heap.length) break; if (c + 1 < heap.length && heap[c + 1][0] < heap[c][0]) c++; if (heap[i][0] <= heap[c][0]) break; [heap[i], heap[c]] = [heap[c], heap[i]]; i = c; } } return t; };
    while (heap.length) { const [, u] = pop(); if (u === b) break; if (done.has(u)) continue; done.add(u); for (const [v, d, t] of nodes[u].e) { const w = g.get(u) + d * [0.8, 0.85, 0.95, 1.15, 1.5, 2.4, 9, 1.3, 1.3][t]; if (w < (g.get(v) ?? 1e12)) { g.set(v, w); from.set(v, u); push([w + Math.hypot(nodes[v].x - B.x, nodes[v].z - B.z) * 0.8, v]); } } }
    if (a !== b && !from.has(b)) return []; const p = [b]; while (p[0] !== a) p.unshift(from.get(p[0])); return p;
  };
  world = {
    roads, builds, nodes, near, route, col, mask, mini, sx, sz, X0, Z0, box: D.box,
    water: (x, z) => { const i = at(x, z); return i < 0 || md[i] > 128; }, forest: (x, z) => { const i = at(x, z); return i >= 0 && md[i + 1] > 128; }, road: (x, z) => { const i = at(x, z); return i >= 0 && md[i + 2] > 110; },
    // Kreis aus Gebaeuden schieben. y: Hoehe, damit Flieger ueber Daecher kommen
    push(p, r, y = 0) {
      const L = cells.get(key(Math.floor(p.x / CS), Math.floor(p.z / CS))); let hit = 0; if (!L) return 0;
      for (const b of L) {
        if (p.x < b.x0 - r || p.x > b.x1 + r || p.z < b.z0 - r || p.z > b.z1 + r || y > b.h) continue; let ins = false, bd = 1e9, bx = 0, bz = 0; const q = b.p, n = q.length;
        for (let i = 0, j = n - 2; i < n; j = i, i += 2) { const ax = q[j], az = q[j + 1], cx = q[i], cz = q[i + 1]; if (az > p.z !== cz > p.z && p.x < (cx - ax) * (p.z - az) / (cz - az) + ax) ins = !ins; const ex = cx - ax, ez = cz - az, t = Math.max(0, Math.min(1, ((p.x - ax) * ex + (p.z - az) * ez) / (ex * ex + ez * ez || 1))), dx = p.x - ax - ex * t, dz = p.z - az - ez * t, d = dx * dx + dz * dz; if (d < bd) { bd = d; bx = ax + ex * t; bz = az + ez * t; } }
        const d = Math.sqrt(bd); if (!ins && d >= r) continue; const nx = (p.x - bx) / (d || 1) * (ins ? -1 : 1), nz = (p.z - bz) / (d || 1) * (ins ? -1 : 1); p.x = bx + nx * (r + 0.01); p.z = bz + nz * (r + 0.01); hit = Math.max(hit, ins ? r + d : r - d); if (hit) world.n = [nx, nz];
      } return hit;
    },
    solid(x, z, y) { const L = cells.get(key(Math.floor(x / CS), Math.floor(z / CS))); if (!L) return false; for (const b of L) { if (y > b.h || x < b.x0 || x > b.x1 || z < b.z0 || z > b.z1) continue; let ins = false; const q = b.p; for (let i = 0, j = q.length - 2; i < q.length; j = i, i += 2) if (q[j + 1] > z !== q[i + 1] > z && x < (q[i] - q[j]) * (z - q[j + 1]) / (q[i + 1] - q[j + 1]) + q[j]) ins = !ins; if (ins) return true; } return false; },
    street(x, z) { let b = '', bd = 900; for (const r of roads) if (r.n && r.t < 5) for (let i = 0; i < r.p.length; i += 2) { const d = (r.p[i] - x) ** 2 + (r.p[i + 1] - z) ** 2; if (d < bd) { bd = d; b = r.n; } } return b; },
  };
  return world;
}

export const PLACES = [
  { id: 'fest', n: 'Affenkäfig Festival', x: 0, z: 20 }, { id: 'rathaus', n: 'Rathaus', x: -2187, z: -1012 }, { id: 'cyriakus', n: 'St. Cyriakus', x: -2500, z: -934 }, { id: 'dome', n: 'Lava-Dome', x: -2010, z: -1390 },
  { id: 'brau', n: 'Vulkan Brauerei', x: -2052, z: -1579 }, { id: 'keller', n: 'Lavakeller', x: -1868, z: -1657 }, { id: 'wand', n: 'Wingertsbergwand', x: -2542, z: -3137 }, { id: 'abtei', n: 'Maria Laach', x: -4161, z: -4360 }, { id: 'see', n: 'Laacher See', x: -3300, z: -4600 }, { id: 'bahn', n: 'Landebahn', x: -300, z: -120 },
];
export const place = id => PLACES.find(p => p.id === id);

const houseMat = patch(new T.MeshStandardMaterial({ vertexColors: true, envMapIntensity: 0.6 }), { rim: 0.12, key: 'house', uni: { uNight: U.night }, vhead: 'attribute vec3 win;varying vec3 vWin;uniform float uNight;', vert: 'vWin=win;',
  frag: `float glow=0.;vec2 hq=vWin.xy;float seed=floor(vWin.z);if(fract(vWin.z)>.05&&vWin.y>.5){float hall=step(.4,fract(vWin.z));vec2 cs=mix(vec2(2.7,2.9),vec2(5.,3.4),hall);vec2 hi=floor(hq/cs),hf=fract(hq/cs);
    vec2 a=mix(vec2(.3,.34),vec2(.12,.55),hall),b=mix(vec2(.7,.8),vec2(.88,.85),hall);float inn=step(a.x,hf.x)*step(hf.x,b.x)*step(a.y,hf.y)*step(hf.y,b.y);vec2 e=vec2(.04,.045);float glass=step(a.x+e.x,hf.x)*step(hf.x,b.x-e.x)*step(a.y+e.y,hf.y)*step(hf.y,b.y-e.y)*(1.-step(abs(hf.x-.5),.024)*(1.-hall));
    diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.75,.73,.68),inn-glass*inn);float on=step(.52,h21(hi+seed));glow=glass*on;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.03,.04,.06),glass);if(glass>.5)gr=-9.;}
    else if(fract(vWin.z)>.05)diffuseColor.rgb*=.62;`,
  emis: 'totalEmissiveRadiance+=glow*uNight*mix(vec3(1.5,.78,.28),vec3(.9,1.,1.1),step(.86,h21(floor(hq/2.7)+seed+3.)))*(.55+.6*h21(floor(hq/2.7)+seed));' });
const roadMat = new T.MeshStandardMaterial({ envMapIntensity: 0.1, depthWrite: false });
roadMat.onBeforeCompile = s => {
  s.vertexShader = 'attribute vec3 rd;varying vec3 vR;varying vec3 vP;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvR=rd;vP=position;');
  s.fragmentShader = 'varying vec3 vR;varying vec3 vP;\n' + NOISE + s.fragmentShader.replace('#include <color_fragment>', `float t=floor(vR.z+.5),ax=abs(vR.x),f=fbm(vec3(vP.xz*1.6,1.)),f2=n3(vec3(vP.xz*.12,4.)),ro=.75;vec3 c=vec3(.115,.112,.12)*(.65+.7*f)*(.75+.5*f2);
    if(t>8.5){c=vec3(.2,.19,.18)*(.6+.6*f);vec2 q=fract(vP.xz*vec2(1.4,1.4));c*=1.-.35*step(.93,max(q.x,q.y));c=mix(c,vec3(.34,.33,.31),step(.955,ax));}
    else if(t>7.5){c*=1.5;c=mix(c,vec3(.8,.55,.05),step(ax,.02));}
    else if(t>6.5){c*=1.35;c=mix(c,vec3(.8),step(ax,.018)*step(.45,fract(vR.y/50.))+step(.94,ax)*step(ax,.97));c=mix(c,vec3(.8),step(vR.y,34.)*step(6.,vR.y)*step(.35,fract(vR.x*6.))*step(ax,.85));}
    else if(t>4.5){float rut=smoothstep(.3,.05,abs(ax-.5));c=mix(vec3(.17,.17,.07),vec3(.24,.18,.12),rut)*(.5+f);if(ax>.85+.2*(f-.5))discard;}
    else if(t<2.5){c=mix(c,vec3(.75,.73,.68),(step(ax,.018)*step(.5,fract(vR.y/9.))+step(.93,ax)*step(ax,.96))*smoothstep(.25,.45,f+.2));}
    ro=mix(.96,.66,smoothstep(.45,.7,f2)*step(t,4.5));diffuseColor.rgb=c;`).replace('#include <roughnessmap_fragment>', 'float roughnessFactor=ro;').replace('#include <normal_fragment_begin>', 'vec3 normal=normalize(vNormal);vec3 nonPerturbedNormal=normal;');
};
roadMat.customProgramCacheKey = () => 'road';
function groundMesh(w) {
  const tex = (c, srgb) => { const t = new T.CanvasTexture(c); t.flipY = false; if (srgb) t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; return t; }, mt = new T.MeshStandardMaterial({ envMapIntensity: 0.5, depthWrite: false }), u = { tC: { value: tex(w.col, true) }, tM: { value: tex(w.mask) }, bx: { value: new T.Vector4(X0, Z0, W, H) }, uTime: U.time };
  mt.onBeforeCompile = s => {
    Object.assign(s.uniforms, u); s.vertexShader = 'varying vec3 vW;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvW=(modelMatrix*vec4(position,1.)).xyz;');
    s.fragmentShader = 'varying vec3 vW;uniform sampler2D tC,tM;uniform vec4 bx;uniform float uTime;\n' + NOISE + s.fragmentShader.replace('#include <color_fragment>', `vec2 g=(vW.xz-bx.xy)/bx.zw;vec2 wob=(vec2(n3(vec3(vW.xz*.25,1.)),n3(vec3(vW.xz*.25,9.)))-.5)*.0012;vec3 mk=texture2D(tM,g).rgb;float wa=smoothstep(.4,.6,mk.r);float dn=length(vViewPosition);float f=mix(fbm(vec3(vW.xz*2.4,2.)),.5,smoothstep(40.,160.,dn)),f2=n3(vec3(vW.xz*.09,5.));
      vec3 c=texture2D(tC,g+wob*(1.-wa)).rgb*(.45+1.1*f)*(.8+.4*f2);c=mix(c,vec3(.004,.02,.03),wa);diffuseColor.rgb=c;`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=mix(.95,.09,wa);').replace('#include <normal_fragment_maps>', 'if(wa>.1){float t=uTime*.6;vec2 q=vW.xz*.35;vec3 bn=vec3(n3(vec3(q+t,1.))-.5,0.,n3(vec3(q-t,4.))-.5)*.16;normal=normalize(normal+(viewMatrix*vec4(bn,0.)).xyz);}');
  };
  mt.customProgramCacheKey = () => 'town'; // Grasbueschel laufen mit dem Spieler mit und wachsen nur auf Wiese und Feld
  const gm = new T.MeshLambertMaterial({ side: T.DoubleSide }), bl = [], N = 5200, S = 64; for (let i = 0; i < 4; i++) { const a = i * 1.7, c = Math.cos(a), s = Math.sin(a), l = 0.09 + i * 0.03, h = 0.34 + (i % 2) * 0.16; bl.push(c * -0.045 + s * l, 0, s * -0.045 + c * l, c * 0.045 + s * l, 0, s * 0.045 + c * l, s * l * 2.6, h, c * l * 2.6); }
  const gg = new T.InstancedBufferGeometry(), off = new Float32Array(N * 3); gg.setAttribute('position', new T.Float32BufferAttribute(bl, 3)); gg.setAttribute('normal', new T.Float32BufferAttribute(bl.map((_, i) => +(i % 3 === 1)), 3)); for (let i = 0; i < N; i++) { off[i * 3] = Math.random() * S; off[i * 3 + 1] = Math.random(); off[i * 3 + 2] = Math.random() * S; } gg.setAttribute('off', new T.InstancedBufferAttribute(off, 3)); gg.instanceCount = N; const gu = { uP: { value: new T.Vector2() }, ...u };
  gm.onBeforeCompile = s => { Object.assign(s.uniforms, gu); s.vertexShader = 'attribute vec3 off;uniform vec2 uP;uniform vec4 bx;uniform sampler2D tM;uniform float uTime;varying vec3 vG;\n' + s.vertexShader.replace('#include <begin_vertex>', `vec2 gp=off.xz+floor((uP-off.xz)/${S}.+.5)*${S}.;vec3 mk=texture2D(tM,(gp-bx.xy)/bx.zw).rgb;float gs=(.6+off.y)*(1.-smoothstep(.12,.3,mk.r+mk.b))*smoothstep(${S / 2}.,${S / 2 - 9}.,length(gp-uP));float ga=off.y*6.28;vec3 transformed=vec3(position.x*cos(ga)-position.z*sin(ga),position.y,position.x*sin(ga)+position.z*cos(ga))*gs;transformed.xz+=gp+vec2(sin(uTime*1.8+gp.x*.4),cos(uTime*1.5+gp.y*.4))*position.y*.13*gs;vG=vec3((gp-bx.xy)/bx.zw,position.y);`); s.fragmentShader = 'varying vec3 vG;uniform sampler2D tC;\n' + s.fragmentShader.replace('#include <color_fragment>', 'diffuseColor.rgb=texture2D(tC,vG.xy).rgb*(.55+vG.z*2.4);').replace('#include <normal_fragment_begin>', 'vec3 normal=normalize((viewMatrix*vec4(0.,1.,0.,0.)).xyz);vec3 nonPerturbedNormal=normal;'); };
  const grass = new T.Mesh(gg, gm); grass.frustumCulled = false; grass.receiveShadow = true; grass.userData.at = (x, z) => gu.uP.value.set(x, z);
  const m = new T.Mesh(new T.PlaneGeometry(2600, 2600).rotateX(-Math.PI / 2), mt); m.receiveShadow = true; m.renderOrder = -6; m.userData.grass = grass; return m;
}

const WALL = [0xe9e0cc, 0xf0ebe0, 0xd8c39a, 0xe3cfb4, 0x4c4a4e, 0x5a565a, 0xc9b9a6, 0x9a4f3a, 0xe8d8c0, 0x47464b].map(c => new T.Color(c)), ROOF = [0x2a2c33, 0x33343b, 0x5d3328, 0x6d3b2c, 0x2f2a2a].map(c => new T.Color(c)), HALL = [0x8f979e, 0xb7bcbd, 0x6b7680, 0xa49a88].map(c => new T.Color(c)), STONE = new T.Color(0x56514f);
class Geo { // schnelle Dreiecksliste
  constructor() { this.p = []; this.n = []; this.c = []; this.s = []; this.w = []; }
  tri(a, b, c, col, r, win = [[0, 0], [0, 0], [0, 0]], z = 0) { const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2]; let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx; const l = Math.hypot(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l; [a, b, c].forEach((q, i) => { this.p.push(...q); this.n.push(nx, ny, nz); this.c.push(col.r, col.g, col.b); this.s.push(r, 0, 0); this.w.push(win[i][0], win[i][1], z); }); }
  quad(a, b, c, d, col, r, win, z) { const w = win || [[0, 0], [0, 0], [0, 0], [0, 0]]; this.tri(a, b, c, col, r, [w[0], w[1], w[2]], z); this.tri(a, c, d, col, r, [w[0], w[2], w[3]], z); }
  mesh() { if (!this.p.length) return null; const g = new T.BufferGeometry(), f = (k, a) => g.setAttribute(k, new T.Float32BufferAttribute(a, 3)); f('position', this.p); f('normal', this.n); f('color', this.c); f('surf', this.s); f('win', this.w); const m = new T.Mesh(g, houseMat); m.castShadow = m.receiveShadow = true; return m; }
}
export function obb(b) { const p = b.p, n = p.length; let L = 0, a = 0; for (let i = 0; i < n; i += 2) { const j = (i + 2) % n, d = Math.hypot(p[j] - p[i], p[j + 1] - p[i + 1]); if (d > L) { L = d; a = Math.atan2(p[j + 1] - p[i + 1], p[j] - p[i]); } } const c = Math.cos(a), s = Math.sin(a); let u0 = 1e9, u1 = -1e9, v0 = 1e9, v1 = -1e9; for (let i = 0; i < n; i += 2) { const u = p[i] * c + p[i + 1] * s, v = -p[i] * s + p[i + 1] * c; u0 = Math.min(u0, u); u1 = Math.max(u1, u); v0 = Math.min(v0, v); v1 = Math.max(v1, v); } if (v1 - v0 > u1 - u0) { [u0, u1, v0, v1] = [v0, v1, -u1, -u0]; a += Math.PI / 2; } return { a, u0, u1, v0, v1, at: (u, v) => [u * Math.cos(a) - v * Math.sin(a), u * Math.sin(a) + v * Math.cos(a)] }; }
function house(G, b) {
  const p = b.p, n = p.length / 2, h = b.h, r = b.r, wall = b.k === 2 ? STONE : b.k === 1 ? HALL[Math.floor(r * 4)] : WALL[Math.floor(h2(b.z, b.x) * WALL.length)], roof = b.k === 2 ? ROOF[0] : ROOF[Math.floor(h2(b.x, 7) * ROOF.length)], z = Math.floor(r * 90) + (b.k === 0 ? 0.2 : b.k === 1 ? 0.6 : 0.02);
  let u = 0; for (let i = 0; i < n; i++) { const j = (i + 1) % n, ax = p[i * 2], az = p[i * 2 + 1], cx = p[j * 2], cz = p[j * 2 + 1], l = Math.hypot(cx - ax, cz - az), k = l < 2.2 ? 0 : z; const o = (l - Math.max(1, Math.floor(l / 2.7)) * 2.7) / -2; G.quad([ax, h, az], [cx, h, cz], [cx, 0, cz], [ax, 0, az], wall, 0.85, [[u + o, h], [u + l + o, h], [u + l + o, 0], [u + o, 0]], k); u = 0; }
  const o = obb(b), fill = b.area / ((o.u1 - o.u0) * (o.v1 - o.v0));
  if (b.k !== 1 && b.k !== 3 && fill > 0.56) {
    const e = 0.45, hw = (o.v1 - o.v0) / 2, rh = Math.min(b.k === 2 ? 12 : 6.5, hw * (b.k === 2 ? 1.3 : 0.62 + r * 0.35)), m = (o.v0 + o.v1) / 2, P = (u, v, y) => { const q = o.at(u, v); return [q[0], y, q[1]]; }, dy = -e * rh / hw, a = P(o.u0 - e, o.v0 - e, h + dy), c = P(o.u1 + e, o.v0 - e, h + dy), d = P(o.u1 + e, o.v1 + e, h + dy), f = P(o.u0 - e, o.v1 + e, h + dy), g1 = P(o.u0 - e, m, h + rh), g2 = P(o.u1 + e, m, h + rh);
    G.quad(a, g1, g2, c, roof, 0.7); G.quad(d, g2, g1, f, roof, 0.7); const w0 = P(o.u0, o.v0, h), w1 = P(o.u0, o.v1, h), w2 = P(o.u1, o.v0, h), w3 = P(o.u1, o.v1, h), t1 = P(o.u0, m, h + rh), t2 = P(o.u1, m, h + rh); G.tri(w0, w1, t1, wall, 0.85); G.tri(w3, w2, t2, wall, 0.85); G.quad(a, c, d, f, roof, 0.9);
    if (b.k === 0 && r > 0.3) { const q = P(o.u0 + (o.u1 - o.u0) * 0.3, m + hw * 0.3, 0), s = 0.35, y0 = h + rh * 0.4, y1 = h + rh + 0.8, k = [[-s, -s], [s, -s], [s, s], [-s, s]].map(([x, y]) => [q[0] + x, q[2] + y]); for (let i = 0; i < 4; i++) { const A = k[i], B = k[(i + 1) % 4]; G.quad([A[0], y1, A[1]], [B[0], y1, B[1]], [B[0], y0, B[1]], [A[0], y0, A[1]], WALL[7], 0.9); } G.quad(...k.slice().reverse().map(([x, y]) => [x, y1, y]), ROOF[0], 0.9); }
  } else { const c = []; for (let i = 0; i < n; i++) c.push(new T.Vector2(p[i * 2], p[i * 2 + 1])); for (const [a, d, e] of T.ShapeUtils.triangulateShape(c, [])) { const q = i => [c[i].x, h, c[i].y], A = q(a), B = q(d), D2 = q(e), up = (B[2] - A[2]) * (D2[0] - A[0]) - (B[0] - A[0]) * (D2[2] - A[2]); up > 0 ? G.tri(A, B, D2, b.k === 1 ? HALL[1] : roof, 0.85) : G.tri(A, D2, B, b.k === 1 ? HALL[1] : roof, 0.85); } }
}
const treeG = {}, tree = k => treeG[k] ||= k ? geoOf([cyl(0.12, 0.24, 2.4, 5, M(0x4a3424, 0.9), 0, 1.2, 0), ...[0, 1, 2].map(i => part(new T.ConeGeometry(2.1 - i * 0.55, 3.2, 7), M(0xffffff, 0.85), 0, 3.2 + i * 1.7, 0))]) : geoOf([cyl(0.16, 0.3, 3, 5, M(0x5a4230, 0.9), 0, 1.5, 0), part(new T.IcosahedronGeometry(2, 1), M(0xffffff, 0.85), 0, 4.4, 0), part(new T.IcosahedronGeometry(1.4, 1), M(0xffffff, 0.85), 1.1, 3.7, 0.5)]);
const poolMat = new T.MeshBasicMaterial({ color: new T.Color(0.42, 0.26, 0.1), transparent: true, blending: T.AdditiveBlending, depthWrite: false, map: (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, '#fff'); g.addColorStop(0.5, '#666'); g.addColorStop(1, '#000'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); return new T.CanvasTexture(c); })() });

export function makeTown(scene) {
  const w = loadMap(), chunks = new Map(), byB = new Map(), byR = new Map(), ground = groundMesh(w), grass = ground.userData.grass; scene.add(ground, grass);
  const ck = (x, z) => key(Math.floor(x / CH), Math.floor(z / CH)), add = (m, k, v) => { m.has(k) || m.set(k, []); m.get(k).push(v); };
  w.builds.forEach(b => add(byB, ck(b.x, b.z), b));
  w.roads.forEach(r => { if (r.t === 6) return; const p = r.p, n = p.length / 2, hw = WIDTH[r.t] / 2, off = [], len = [0]; // Gehrung an jedem Punkt
    for (let i = 0; i < n; i++) { const d = j => { const x = p[j * 2 + 2] - p[j * 2], z = p[j * 2 + 3] - p[j * 2 + 1], l = Math.hypot(x, z) || 1; return [x / l, z / l, l]; }, a = i ? d(i - 1) : d(0), b = i < n - 1 ? d(i) : a; let nx = -(a[1] + b[1]), nz = a[0] + b[0]; const l = Math.hypot(nx, nz) || 1; nx /= l; nz /= l; const k = Math.min(1.8, 1 / Math.max(0.4, nx * -a[1] + nz * a[0])); off.push([nx * k, nz * k]); if (i) len.push(len[i - 1] + a[2]); }
    for (let i = 0; i < n - 1; i++) add(byR, ck((p[i * 2] + p[i * 2 + 2]) / 2, (p[i * 2 + 1] + p[i * 2 + 3]) / 2), { t: r.t, hw, a: [p[i * 2], p[i * 2 + 1]], b: [p[i * 2 + 2], p[i * 2 + 3]], oa: off[i], ob: off[i + 1], l0: len[i], l1: len[i + 1] }); });
  const ribbon = (list, grow, ty, order) => { const P = [], N = [], R = []; for (const s of list) { const g = s.hw + grow, q = [[s.a, s.oa, -1, s.l0], [s.a, s.oa, 1, s.l0], [s.b, s.ob, 1, s.l1], [s.b, s.ob, -1, s.l1]].map(([c, o, k, l]) => [c[0] + o[0] * g * k, c[1] + o[1] * g * k, k, l]); for (const i of [0, 1, 2, 0, 2, 3]) { P.push(q[i][0], 0, q[i][1]); N.push(0, 1, 0); R.push(q[i][2], q[i][3], ty ?? s.t); } } if (!P.length) return null; const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(N, 3)); g.setAttribute('rd', new T.Float32BufferAttribute(R, 3)); const m = new T.Mesh(g, roadMat); m.receiveShadow = true; m.renderOrder = order; return m; };
  roadMat.side = T.DoubleSide;
  function build(k) {
    const [i, j] = k.split(',').map(Number), g = new T.Group(), G = new Geo(), B = byB.get(k) || [], R = byR.get(k) || [], spots = [], trees = [[], []], lamps = [], poles = [], pools = []; B.forEach(b => house(G, b));
    const town = B.length > 6; R.sort((a, b) => b.t - a.t);
    for (const s of R) { if (s.t < 1 || s.t > 4) continue; const L = s.l1 - s.l0, dx = (s.b[0] - s.a[0]) / (L || 1), dz = (s.b[1] - s.a[1]) / (L || 1);
      if (town && s.t < 4) for (let q = Math.ceil(s.l0 / 36) * 36; q < s.l1; q += 36) { const sd = Math.round(q / 36) % 2 ? 1 : -1, x = s.a[0] + dx * (q - s.l0) - dz * sd * (s.hw + 1.1), z = s.a[1] + dz * (q - s.l0) + dx * sd * (s.hw + 1.1); if (w.solid(x, z, 1)) continue; poles.push(cyl(0.05, 0.09, 5.4, 5, M(0x2a2c32, 0.5, 0.5), x, 2.7, z), cube(0.9, 0.09, 0.16, M(0x2a2c32, 0.5, 0.5), x + dz * sd * 0.4, 5.4, z - dx * sd * 0.4, 0, Math.atan2(dx * sd, dz * sd))); lamps.push([x + dz * sd * 0.8, 5.3, z - dx * sd * 0.8, 0xffb860, 0]); pools.push([x + dz * sd * 1.4, z - dx * sd * 1.4]); }
      if (town && s.t > 1) for (let q = Math.ceil((s.l0 - 17) / 47) * 47 + 17; q < s.l1 - 2; q += 47) { const r = h2(q + s.a[0], s.a[1]); if (r > 0.5) continue; const sd = r < 0.25 ? 1 : -1, x = s.a[0] + dx * (q - s.l0) - dz * sd * (s.hw - 0.6), z = s.a[1] + dz * (q - s.l0) + dx * sd * (s.hw - 0.6); if (!w.solid(x, z, 1)) spots.push({ x, z, a: Math.atan2(dx * sd, dz * sd) + Math.PI, r: r * 2 }); } }
    const st = 13; for (let x = i * CH; x < (i + 1) * CH; x += st) for (let z = j * CH; z < (j + 1) * CH; z += st) { const r = h2(x, z), px = x + r * st, pz = z + h2(z, x) * st, f = w.forest(px, pz); if (!f && !(r < (town ? 0.16 : 0.018))) continue; if (f && r > 0.86) continue; if (Math.hypot(px, pz) < 130 || w.road(px, pz) || w.water(px, pz) || w.road(px + 3, pz) || w.road(px - 3, pz) || w.road(px, pz + 3) || w.road(px, pz - 3) || w.solid(px, pz, 1) || w.solid(px + 2, pz, 1) || w.solid(px - 2, pz + 2, 1)) continue; trees[f && h2(x * 3, z) > 0.45 ? 1 : 0].push([px, pz, f ? 1 + r * 0.9 : 0.7 + r * 3, r]); }
    const add = m => { if (m) g.add(m); }; add(ribbon(town ? R.filter(s => s.t < 4 && s.t > 0) : [], 1.7, 9, -5)); add(ribbon(R, 0, undefined, -4)); add(G.mesh()); if (poles.length) { add(mesh(poles, lit, false)); add(bulbs(lamps, 0.55)); const q = new T.InstancedMesh(poolG, poolMat, pools.length), o = new T.Object3D(); pools.forEach(([x, z], n) => { o.position.set(x, 0.02, z); o.updateMatrix(); q.setMatrixAt(n, o.matrix); }); q.renderOrder = -3; add(q); }
    trees.forEach((l, t) => { if (!l.length) return; const m = new T.InstancedMesh(tree(t), treeMat, l.length), o = new T.Object3D(), c = new T.Color(); l.forEach(([x, z, s, r], n) => { o.position.set(x, 0, z); o.rotation.y = r * 6; o.scale.setScalar(s); o.updateMatrix(); m.setMatrixAt(n, o.matrix); m.setColorAt(n, t ? c.setHSL(0.33 + r * 0.04, 0.42, 0.13 + r * 0.07) : c.setHSL(0.24 + r * 0.08, 0.5, 0.2 + r * 0.09)); }); m.castShadow = true; m.receiveShadow = true; add(m); });
    g.userData = { spots, i, j }; scene.add(g); return g;
  }
  const poolG = new T.PlaneGeometry(15, 15).rotateX(-Math.PI / 2), treeMat = patch(new T.MeshStandardMaterial({ vertexColors: true, envMapIntensity: 0.3 }), { rim: 0.25, key: 'tree', vert: 'float tw=max(0.,position.y-1.)*.02;transformed.x+=sin(uTime*1.3+instanceMatrix[3].x)*tw;transformed.z+=cos(uTime*1.1+instanceMatrix[3].z)*tw;' });
  landmarks(scene, w);
  return {
    w, chunks, ground, grass,
    update(x, z, rad, max = 1) {
      ground.position.set(Math.round(x / 50) * 50, 0, Math.round(z / 50) * 50); const ci = Math.floor(x / CH), cj = Math.floor(z / CH), want = []; for (let i = -rad - 1; i <= rad + 1; i++) for (let j = -rad - 1; j <= rad + 1; j++) { const d = Math.hypot((ci + i + 0.5) * CH - x, (cj + j + 0.5) * CH - z); if (d < (rad + 0.4) * CH) want.push([d, key(ci + i, cj + j)]); } want.sort((a, b) => a[0] - b[0]);
      const set = new Set(want.map(q => q[1])); for (const [k, g] of chunks) if (!set.has(k) && Math.hypot((g.userData.i + 0.5) * CH - x, (g.userData.j + 0.5) * CH - z) > (rad + 1.2) * CH) { scene.remove(g); g.traverse(o => { if (o.isMesh && !o.isInstancedMesh || o.isPoints) o.geometry.dispose(); if (o.isInstancedMesh) o.dispose(); }); chunks.delete(k); this.onDrop?.(g); }
      for (const [, k] of want) if (!chunks.has(k)) { const g = build(k); chunks.set(k, g); this.onBuild?.(g); if (--max <= 0) break; }
    },
  };
}
function landmarks(scene, w) {
  const st = M(0x3e3b3d, 0.85), sl = M(0x24262c, 0.6), churches = w.builds.filter(b => b.k === 2);
  const tower = (x, z, s, h, a = 0, roofH = s * 1.5) => { const p = [cube(s, h, s, st, 0, h / 2, 0)]; for (let y = 1; y < Math.floor(h / 6); y++) { p.push(cube(s + 0.5, 0.4, s + 0.5, M(0x6a625c, 0.8), 0, y * 6, 0)); for (const q of [-1, 1]) for (const f of [0, 1]) for (const e of [-0.22, 0.22]) p.push(cube(f ? 0.12 : s * 0.16, 2.6, f ? s * 0.16 : 0.12, y > 2 ? E(0xffb050, 1.6) : M(0x0c0c10, 0.3), f ? q * (s / 2 + 0.02) : e * s, y * 6 + 3, f ? e * s : q * (s / 2 + 0.02))); } p.push(part(new T.ConeGeometry(s * 0.78, roofH, 4).rotateY(Math.PI / 4), sl, 0, h + roofH / 2, 0), cyl(0.06, 0.06, 2.6, 4, M(0xd8a030, 0.3, 0.9), 0, h + roofH + 1, 0)); const m = mesh(p); m.position.set(x, 0, z); m.rotation.y = -a; scene.add(m); };
  for (const [id, s, h, both] of [['cyriakus', 9, 34, 0], ['abtei', 9, 32, 1]]) { const q = place(id), b = churches.filter(c => Math.hypot(c.x - q.x, c.z - q.z) < 60).sort((a, c) => c.area - a.area)[0]; if (!b) continue; const o = obb(b), m = (o.v0 + o.v1) / 2, t = (u, v, s, h, r) => tower(...o.at(u, v), s, h, o.a, r); t(o.u0 + s / 2, m, s, h); if (both) { t(o.u1 - 8, m, 9, 27); t(o.u0 + 4, o.v0 + 2, 5, 25); t(o.u0 + 4, o.v1 - 2, 5, 25); t(o.u1 - 10, o.v0 + 1, 5, 30); t(o.u1 - 10, o.v1 - 1, 5, 30); } }
  churches.filter(c => Math.hypot(c.x + 2500, c.z + 934) > 70 && Math.hypot(c.x + 4161, c.z + 4360) > 70 && c.area > 60).forEach(b => { const o = obb(b), s = Math.min(6, (o.v1 - o.v0) * 0.5), q = o.at(o.u0 + s / 2, (o.v0 + o.v1) / 2); tower(...q, s, 19, o.a, s * 2); });
  for (const [id, bg] of [['rathaus', '#8a1218'], ['dome', '#b3121a'], ['brau', '#20262e'], ['keller', '#3a2a24'], ['wand', '#5a4630'], ['cyriakus', '#2c2a30'], ['abtei', '#2c2a30']]) { const q = place(id), n = w.nodes[w.near(q.x, q.z, 4)], a = Math.atan2(q.x - n.x, q.z - n.z), p = { x: n.x + Math.sin(a) * 6.5, z: n.z + Math.cos(a) * 6.5 }; w.push(p, 1.2); const g = new T.Group(), s = sign(q.n, { w: 5.4, bg, hdr: 1.15 }); s.position.y = 3.4; const s2 = s.clone(); s2.rotation.y = Math.PI; s2.position.z = -0.12; g.add(s, s2, mesh([cyl(0.08, 0.08, 4.2, 6, C.steel, -2.4, 2.1, -0.06), cyl(0.08, 0.08, 4.2, 6, C.steel, 2.4, 2.1, -0.06)])); g.position.set(p.x, 0, p.z); g.rotation.y = a + Math.PI; scene.add(g); }
}
