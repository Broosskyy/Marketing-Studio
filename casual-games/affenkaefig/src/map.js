import * as T from 'three';
import D from './mapdata.js';
import { C, E, M, patch, part, box, cube, cyl, mesh, geoOf, lit, bulbs, sign, rnd } from './kit.js';
import { U, NOISE } from './gfx.js';
import { GEO, groundH } from './geo.js';
import { makeTrees } from './trees.js';

// Mendig aus OpenStreetMap: Haeuser, Strassen, Wald, Wasser. Gebaut wird in Kacheln rund um den Spieler.
const [X0, X1, Z0, Z1] = [-5376, 2048, -6912, 1280], CH = 256, W = X1 - X0, H = Z1 - Z0;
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
  for (const q of GEO.haus) { // Grundriss und Hoehe aus dem amtlichen 3D-Modell
    const f = q.P.find(p => p[0] === 0)[1], p = new Float32Array(f.length * 2); f.forEach((v, i) => { p[i * 2] = q.x + q.V[v][0]; p[i * 2 + 1] = q.z + q.V[v][2]; });
    let a = 1e9, b = -1e9, c = 1e9, d = -1e9, ar = 0, top = 0; const n = f.length; for (let i = 0; i < n; i++) { a = Math.min(a, p[i * 2]); b = Math.max(b, p[i * 2]); c = Math.min(c, p[i * 2 + 1]); d = Math.max(d, p[i * 2 + 1]); const j = (i + 1) % n; ar += p[i * 2] * p[j * 2 + 1] - p[j * 2] * p[i * 2 + 1]; } q.V.forEach(v => { top = Math.max(top, v[1]); });
    const B = { k: q.t, p, x: q.x, z: q.z, x0: a, x1: b, z0: c, z1: d, area: Math.abs(ar / 2), r: h2(q.x, q.z), h: top * 0.9, q, y: groundH(q.x, q.z) }; builds.push(B);
    for (let i = Math.floor((a - 3) / CS); i <= Math.floor((b + 3) / CS); i++) for (let j = Math.floor((c - 3) / CS); j <= Math.floor((d + 3) / CS); j++) { const q = key(i, j); cells.has(q) || cells.set(q, []); cells.get(q).push(B); }
  }
  // Karte malen: Bodenfarbe, dazu Maske (rot Wasser, gruen Wald, blau Strasse)
  const S = 2048, mk = () => { const c = document.createElement('canvas'); c.width = c.height = S; return c; }, mask = mk(), mini = mk(), m = mask.getContext('2d', { willReadFrequently: true }), n = mini.getContext('2d'), sx = S / W, sz = S / H;
  const trace = (c, p, close) => { c.beginPath(); for (let i = 0; i < p.length; i += 2) c[i ? 'lineTo' : 'moveTo']((p[i] - X0) * sx, (p[i + 1] - Z0) * sz); close && c.closePath(); };
  n.filter = 'brightness(.8) contrast(.9)'; n.drawImage(GEO.karte, 0, 0, S, S); n.filter = 'none'; m.fillStyle = '#000'; m.fillRect(0, 0, S, S);
  areas.forEach(({ t, p }) => { if (t < 3 || t === 9) { trace(m, p, 1); m.fillStyle = t === 1 ? '#f00' : t === 2 ? '#0f0' : '#00f'; m.fill(); } });
  for (const r of [...roads].sort((a, b) => b.t - a.t)) { const w = WIDTH[r.t] * sx; trace(m, r.p); m.strokeStyle = r.t < 6 || r.t > 6 ? '#00f' : '#000'; m.lineWidth = Math.max(1.2, w + (r.t > 0 && r.t < 4 ? 1.1 : 0.6)); m.stroke(); if (r.t !== 6) { trace(n, r.p); n.strokeStyle = ['#ffb52e', '#ffe0a0', '#fff3dd', '#e6dccf', '#a89e98', '#7d6a50', '', '#c8c4d0', '#8f8b98'][r.t]; n.lineWidth = Math.max(r.t < 4 ? 2.2 : 1, w); n.stroke(); } }
  n.fillStyle = '#d8cfc8aa'; builds.forEach(b => { trace(n, b.p, 1); n.fill(); });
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
    roads, builds, nodes, h: groundH, near, route, mask, mini, sx, sz, X0, Z0, box: [X0, X1, Z0, Z1],
    water: (x, z) => { const i = at(x, z); return i < 0 || md[i] > 128; }, forest: (x, z) => { const i = at(x, z); return i >= 0 && md[i + 1] > 128; }, road: (x, z) => { const i = at(x, z); return i >= 0 && md[i + 2] > 110; },
    // Kreis aus Gebaeuden schieben. y: Hoehe, damit Flieger ueber Daecher kommen
    push(p, r, y = 0) {
      const L = cells.get(key(Math.floor(p.x / CS), Math.floor(p.z / CS))); let hit = 0; if (!L) return 0;
      for (const b of L) {
        if (p.x < b.x0 - r || p.x > b.x1 + r || p.z < b.z0 - r || p.z > b.z1 + r || (y && y + groundH(p.x, p.z) > b.y + b.h)) continue; let ins = false, bd = 1e9, bx = 0, bz = 0; const q = b.p, n = q.length;
        for (let i = 0, j = n - 2; i < n; j = i, i += 2) { const ax = q[j], az = q[j + 1], cx = q[i], cz = q[i + 1]; if (az > p.z !== cz > p.z && p.x < (cx - ax) * (p.z - az) / (cz - az) + ax) ins = !ins; const ex = cx - ax, ez = cz - az, t = Math.max(0, Math.min(1, ((p.x - ax) * ex + (p.z - az) * ez) / (ex * ex + ez * ez || 1))), dx = p.x - ax - ex * t, dz = p.z - az - ez * t, d = dx * dx + dz * dz; if (d < bd) { bd = d; bx = ax + ex * t; bz = az + ez * t; } }
        const d = Math.sqrt(bd); if (!ins && d >= r) continue; const nx = (p.x - bx) / (d || 1) * (ins ? -1 : 1), nz = (p.z - bz) / (d || 1) * (ins ? -1 : 1); p.x = bx + nx * (r + 0.01); p.z = bz + nz * (r + 0.01); hit = Math.max(hit, ins ? r + d : r - d); if (hit) world.n = [nx, nz];
      } return hit;
    },
    solid(x, z, y, not) { const L = cells.get(key(Math.floor(x / CS), Math.floor(z / CS))); if (!L) return false; for (const b of L) { if (b === not || x < b.x0 || x > b.x1 || z < b.z0 || z > b.z1 || y + groundH(x, z) > b.y + b.h) continue; let ins = false; const q = b.p; for (let i = 0, j = q.length - 2; i < q.length; j = i, i += 2) if (q[j + 1] > z !== q[i + 1] > z && x < (q[i] - q[j]) * (z - q[j + 1]) / (q[i + 1] - q[j + 1]) + q[j]) ins = !ins; if (ins) return true; } return false; },
    street(x, z) { let b = '', bd = 900; for (const r of roads) if (r.n && r.t < 5) for (let i = 0; i < r.p.length; i += 2) { const d = (r.p[i] - x) ** 2 + (r.p[i + 1] - z) ** 2; if (d < bd) { bd = d; b = r.n; } } return b; },
  };
  return world;
}

export const PLACES = [
  { id: 'fest', n: 'Affenkäfig Festival', x: 0, z: 20 }, { id: 'rathaus', n: 'Rathaus', x: -2187, z: -1012 }, { id: 'cyriakus', n: 'St. Cyriakus', x: -2500, z: -934 }, { id: 'dome', n: 'Lava-Dome', x: -2010, z: -1390 },
  { id: 'brau', n: 'Vulkan Brauerei', x: -2052, z: -1579 }, { id: 'keller', n: 'Lavakeller', x: -1868, z: -1657 }, { id: 'wand', n: 'Wingertsbergwand', x: -2542, z: -3137 }, { id: 'abtei', n: 'Maria Laach', x: -4161, z: -4360 }, { id: 'see', n: 'Laacher See', x: -3300, z: -4600 }, { id: 'bahn', n: 'Landebahn', x: -300, z: -120 },
];
export const place = id => PLACES.find(p => p.id === id);


// ---------- Haeuser: echte Dachformen, Dach aus dem Luftbild, Fassade im Shader ----------
const PLASTER = [0xe8e2d4, 0xf0ece2, 0xe6d8b8, 0xd9c7a0, 0xdcd6cc, 0xe9dfd0, 0xcdb898, 0xd8c0a8, 0xc9ccca, 0xe4d2a8, 0xb9a890, 0xd6b49a].map(c => new T.Color(c)), BASALT = [0x7a736b, 0x857c72, 0x6f6963].map(c => new T.Color(c)), TUFF = [0xb5a17c, 0xab9672, 0xa39079].map(c => new T.Color(c)), METAL = [0xb9bdbd, 0x9aa4aa, 0xc9c5b8, 0x8c959a].map(c => new T.Color(c)), BRICK = [0x9a5a44, 0x8a4c3a].map(c => new T.Color(c));
function houseMat(tex, i, j) {
  const u = { uNight: U.night, uTime: U.time, tA: { value: tex }, uO: { value: new T.Vector3(i * CH, j * CH, tex ? 1 : 0) } }, m = new T.MeshStandardMaterial({ envMapIntensity: 1 });
  m.onBeforeCompile = s => { Object.assign(s.uniforms, u);
    s.vertexShader = 'attribute vec4 win,ext,hc;varying vec3 vHc;varying vec4 vWin;varying vec3 vExt;varying vec3 vW;varying vec3 vWn;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvWin=win/50.;vExt=ext.xyz/50.;vHc=hc.rgb*hc.rgb;vW=position;vWn=normal;');
    const head = 'varying vec3 vHc;varying vec4 vWin;varying vec3 vExt;varying vec3 vW;varying vec3 vWn;uniform float uNight,uTime;uniform sampler2D tA;uniform vec3 uO;\n' + NOISE + GRADE + `
      float ro=.88,me=0.,gl=0.,bmp=0.;vec3 em=vec3(0.);
      float bx(vec2 p,vec2 a,vec2 b,float e){vec2 q=smoothstep(a-e,a+e,p)*(1.-smoothstep(b-e,b+e,p));return q.x*q.y;}
      vec3 facade(vec3 base){
        float kd=floor(vWin.z+.5),sd=vWin.w;vec2 p=vWin.xy;float d=length(vViewPosition),e=clamp(d*.0012,.004,.12),nr=1.-smoothstep(25.,90.,d);
        float n=fbm(vec3(p*.7,sd)),f=mix(.5,fbm(vec3(p*7.,sd)),nr);vec3 c=base*(.86+.18*n+.14*(f-.5));bmp=f*.004*nr;
        if(kd==5.||kd==7.){ // Bruchstein und Basalt
          vec2 q=p*vec2(2.3,4.4);q.x+=.5*mod(floor(q.y),2.)+.35*h21(vec2(floor(q.y),sd));vec2 id=floor(q),g=fract(q);float jo=min(min(g.x,1.-g.x)*.6,min(g.y,1.-g.y));float mo=smoothstep(.03,.09,jo);c=mix(base*1.3,base*(.8+.4*h21(id+sd))*(.85+.3*f),mix(.85,mo,nr));bmp=mo*.02*nr;}
        if(kd==8.){vec2 q=p*vec2(4.,13.);q.x+=.5*mod(floor(q.y),2.);vec2 g=fract(q);float mo=step(.05,g.x)*step(.12,g.y);c=mix(vec3(.55,.52,.48),base*(.75+.5*h21(floor(q))),mix(.8,mo,nr));}
        if(kd==4.){float r=fract(p.x*3.4);bmp=smoothstep(.1,.25,r)*(1.-smoothstep(.55,.7,r))*.03*nr;c=base*(.9+.12*n);ro=.55;me=.25;}
        float pl=1.-smoothstep(.55-e,.55+e,p.y);if(kd<3.5||kd==8.)c=mix(c,vec3(.17,.165,.16)*(.8+.5*f),pl);
        c*=1.-.28*smoothstep(1.4,0.,p.y)*(.5+n); // Schmutz am Sockel
        c*=1.-.3*smoothstep(.5,0.,vExt.x-p.y)*step(p.y,vExt.x+.02);
        if(kd<.5||kd==6.)return c;
        bool hall=kd==4.;vec2 cs=hall?vec2(5.2,3.9):kd==7.?vec2(4.6,8.):vec2(2.75,2.85);float nx=max(1.,floor(vExt.z/cs.x));float w=vExt.z/nx;float u=p.x+vExt.z*.5;float cx=floor(u/w),fl=floor((p.y-.15)/cs.y);vec2 lc=vec2(u-(cx+.5)*w,p.y-.15-fl*cs.y);
        float h1=h21(vec2(cx+sd*7.,fl+sd)),h2=h21(vec2(cx*3.+sd,fl*5.+1.));vec2 a=hall?vec2(-1.8,2.3):kd==7.?vec2(-.62,2.2):vec2(-.56,.95),b=hall?vec2(1.8,3.3):kd==7.?vec2(.62,6.4):vec2(.56,2.3);
        if(kd!=7.&&!hall&&h2>.82){a.x=-.95;b.x=.95;}
        float topl=vExt.x;bool attic=(fl+1.)*cs.y>vExt.x+.35;float room=step(fl*cs.y+b.y+.15,vExt.x);if(attic){room=step(abs(p.x),.95)*step(fl*cs.y+b.y+.9,vExt.y);lc.x=p.x;}
        bool door=!hall&&fl<.5&&kd<3.5&&abs(cx-floor(nx*.5*(.4+fract(sd*3.7))))<.5&&fract(sd*9.1)<vExt.z*.11;if(door&&fl<.5){a=vec2(-.52,-.15);b=vec2(.52,2.1);}
        bool gate=hall&&fl<.5&&h1>.72;if(gate){a=vec2(-1.8,-.2);b=vec2(1.8,3.3);}
        if(vExt.z<1.6)room=0.;if(h1<.1&&!door)room=0.;
        if(room>.5){
          float o=bx(lc,a-.09,b+.09,e),i=bx(lc,a,b,e);vec3 fr=kd==7.?base*1.5:kd==5.?vec3(.42,.4,.38):vec3(.82,.81,.77);if(!hall)c=mix(c,fr*(.85+.2*n),o*.9);
          float sl=bx(lc,vec2(a.x-.16,a.y-.16),vec2(b.x+.16,a.y-.07),e);if(!door&&!hall)c=mix(c,vec3(.33,.32,.31),sl);c*=1.-.45*bx(lc,vec2(a.x-.1,a.y-.34),vec2(b.x+.1,a.y-.16),.06)*step(.5,float(!door));
          vec3 g;if(door||gate){vec3 dc=mix(vec3(.24,.13,.08),mix(vec3(.12,.17,.14),vec3(.5,.5,.52),step(.7,h2)),step(.4,h2));vec2 q=(lc-a)/(b-a);float pn=gate?smoothstep(.0,.12,abs(fract(q.y*7.)-.5)):1.-.4*bx(fract(q*vec2(1.,3.)),vec2(.18,.12),vec2(.82,.88),.03);g=dc*pn;}
          else{ // Fenster mit Tiefe, Sprossen, Rollladen, Vorhang und Spiegelung
            vec3 vd=normalize(cameraPosition-vW);vec3 tx=normalize(vec3(-vWn.z,0.,vWn.x));vec2 sh=-vec2(dot(vd,tx),vd.y)/max(dot(vd,vWn),.18);vec2 q=lc+sh*.13;vec2 s=(lc-a)/(b-a);float wd=b.x-a.x;
            float mu=kd==7.?.05:.045;float bar=1.-smoothstep(mu,mu+e,abs(lc.x));if(wd>1.7&&!hall)bar=max(1.-smoothstep(mu,mu+e,abs(abs(lc.x)-.32)),0.);if(hall)bar=1.-smoothstep(.03,.03+e,abs(fract(lc.x/.9)-.5)*.9);float ed=1.-bx(lc,a+.065,b-.065,e);float fm=max(bar,ed);
            vec2 r=(lc+sh*.9-a)/(b-a);float lit=step(.55,h2*.6+h1*.4);vec3 inn=mix(vec3(.02,.022,.026),vec3(.055,.045,.035),smoothstep(0.,1.,r.y));float cu=step(.45,h1)*step(abs(abs(r.x-.5)-.42),.16);inn=mix(inn,vec3(.5,.47,.42)*(.6+.4*sin(lc.x*60.)),cu*.6);
            float ro_=step(.62,h21(vec2(cx+sd,fl+3.)))*(.25+.75*h21(vec2(fl,cx+sd)));float sht=hall||kd==7.?0.:step(1.-ro_*.9,s.y);vec3 ru=vec3(.62,.6,.56)*(.75+.25*smoothstep(0.,.3,fract(lc.y*19.)));
            g=mix(inn,fr*1.02,fm);g=mix(g,ru,sht);float glass=(1.-fm)*(1.-sht);gl=glass*i;em+=glass*i*lit*uNight*mix(vec3(1.5,.82,.34),vec3(.8,.95,1.2),step(.88,h1))*(.35+.65*r.y)*(cu>.5?.75:1.)*(.5+.6*h1);
            g*=1.-.6*(1.-smoothstep(0.,.16,b.y-lc.y))-.3*(1.-smoothstep(0.,.1,lc.x-a.x));}
          c=mix(c,g,i);bmp=mix(bmp,-.02*(1.-gl),i);}
        return c;}
      vec3 roof(vec3 base){vec2 p=vWin.xy;float d=length(vViewPosition),nr=1.-smoothstep(12.,60.,d);vec3 c=base;if(uO.z>.5){vec2 g=(vW.xz-uO.xy)/256.;c=texture2D(tA,g).rgb;}c=ph(c);
        float sl=1.-vWn.y;if(sl>.04){vec2 q=p*vec2(3.3,3.);q.x+=.5*mod(floor(q.y),2.);vec2 g=fract(q);float t=smoothstep(0.,.25,g.y)*(.7+.3*smoothstep(0.,.15,min(g.x,1.-g.x)));c*=mix(1.,.62+.5*t*(.8+.4*h21(floor(q))),nr);bmp=t*.03*nr;ro=.7;}else{c*=mix(1.,.8+.4*fbm(vec3(p*5.,2.)),nr);ro=.93;}return c*1.05;}
      `;
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + head).replace('#include <color_fragment>', 'vec3 bc=vHc;diffuseColor.rgb=vWin.z>90.?roof(bc):vWin.z>80.?bc:facade(bc);')
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=mix(ro,.06,gl);').replace('#include <metalnessmap_fragment>', 'float metalnessFactor=me;')
      .replace('#include <normal_fragment_maps>', `if(gl<.5&&abs(bmp)>0.){vec3 dp=dFdx(-vViewPosition),dq=dFdy(-vViewPosition);vec3 r1=cross(dq,normal),r2=cross(normal,dp);float dt=dot(dp,r1);vec3 gr=sign(dt)*(dFdx(bmp)*r1+dFdy(bmp)*r2);normal=normalize(abs(dt)*normal-gr*.8);}if(gl>.5)normal=normalize(normal+.012*(n3(vWin.xyz*3.)-.5));`)
      .replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance+=em;'); };
  m.customProgramCacheKey = () => 'haus2'; return m;
}
class Geo { constructor() { this.p = []; this.n = []; this.c = []; this.w = []; this.e = []; }
  tri(a, b, c, col, W, ext) { const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2]; let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx; const l = Math.hypot(nx, ny, nz); if (l < 1e-6) return; nx /= l; ny /= l; nz /= l; [a, b, c].forEach((q, i) => { this.p.push(q[0], q[1], q[2]); this.n.push(nx, ny, nz); this.c.push(col.r, col.g, col.b); this.w.push(W[i][0], W[i][1], W[3], W[4]); this.e.push(...ext); }); }
  quad(a, b, c, d, col, k = 85) { const W = [[0, 0], [0, 0], [0, 0], k, 0]; this.tri(a, b, c, col, W, [0, 0, 0]); this.tri(a, c, d, col, W, [0, 0, 0]); }
  geo() { // sparsam gepackt: 36 Byte je Ecke, im Hauptspeicher nach dem Hochladen freigegeben
    const g = new T.BufferGeometry(), n = this.p.length / 3, N = new Int8Array(n * 4), K = new Uint8Array(n * 4), E = new Int16Array(n * 4), free = function () { this.array = null; }, f = (k, a, s, z) => { const q = new T.BufferAttribute(a, s, z); g.setAttribute(k, q); return q; };
    for (let i = 0; i < n; i++) for (let j = 0; j < 3; j++) { N[i * 4 + j] = Math.round(this.n[i * 3 + j] * 127); K[i * 4 + j] = Math.round(Math.sqrt(Math.min(1, this.c[i * 3 + j])) * 255); E[i * 4 + j] = Math.round(Math.max(-30000, Math.min(30000, this.e[i * 3 + j] * 50))); }
    f('position', new Float32Array(this.p), 3); f('normal', N, 4, true); f('hc', K, 4, true); f('win', Int16Array.from(this.w, v => Math.round(v * 50)), 4); f('ext', E, 4); g.computeBoundingSphere(); g.computeBoundingBox(); for (const k in g.attributes) g.attributes[k].onUpload(free); return g; } }
const roofC = new T.Color(), dark = new T.Color(0x3a3a3c), zinc = new T.Color(0x8d9296);
function house(G, b, w) {
  const q = b.q, V = q.V, X = v => b.x + v[0], Z = v => b.z + v[2], Y = v => b.y + v[1], r = b.r, r2 = h2(b.z, b.x), sd = Math.floor(r * 97) + 1; let ymin = 1e9; V.forEach(v => { ymin = Math.min(ymin, v[1]); });
  const kd = b.k === 2 ? 7 : b.k === 1 ? (r < 0.3 ? 8 : 4) : b.k === 3 ? 0 : r2 < 0.2 ? 5 : r2 < 0.27 ? 8 : 1, wall = kd === 7 ? TUFF[Math.floor(r * 3)] : kd === 5 ? BASALT[Math.floor(r * 3)] : kd === 8 ? BRICK[r < 0.5 ? 0 : 1] : kd === 4 ? METAL[Math.floor(r * 4)] : PLASTER[Math.floor(r * PLASTER.length)]; roofC.setRGB(q.c[0] / 255, q.c[1] / 255, q.c[2] / 255, T.SRGBColorSpace);
  for (const [k, id] of q.P) {
    if (!k) continue; const P = id.map(i => V[i]);
    if (k === 1) {
      let L = 0, dx = 1, dz = 0; for (let i = 0; i < P.length; i++) for (let j = i + 1; j < P.length; j++) { const l = Math.hypot(P[j][0] - P[i][0], P[j][2] - P[i][2]); if (l > L) { L = l; dx = (P[j][0] - P[i][0]) / l; dz = (P[j][2] - P[i][2]) / l; } } if (L < 0.12) continue;
      let u0 = 1e9, u1 = -1e9, pk = -1e9; const uv = P.map(p => { const u = p[0] * dx + p[2] * dz; u0 = Math.min(u0, u); u1 = Math.max(u1, u); pk = Math.max(pk, p[1]); return [u, p[1]]; }), m = (u0 + u1) / 2; let el = -1e9, er = -1e9; uv.forEach(([u, y]) => { if (u < u0 + 0.05) el = Math.max(el, y); if (u > u1 - 0.05) er = Math.max(er, y); }); const eave = Math.min(el, er), low = Math.min(...uv.map(a => a[1])), g0 = low > ymin + 1.5 ? low : 0;
      const pts = P.map((p, i) => [X(p), Y(p) - (p[1] < ymin + 0.4 ? 1.6 : 0), Z(p)]), W = uv.map(([u, y]) => [u - m, y - g0 - (y < ymin + 0.4 ? 1.6 : 0)]);
      let nx = 0, nz = 0; for (let i = 0; i < pts.length; i++) { const a = pts[i], c = pts[(i + 1) % pts.length]; nx += (a[1] - c[1]) * (a[2] + c[2]); nz += (a[0] - c[0]) * (a[1] + c[1]); } const nl = Math.hypot(nx, nz) || 1, mx = b.x + (P[0][0] - uv[0][0] * dx) + m * dx, mz = b.z + (P[0][2] - uv[0][0] * dz) + m * dz, hid = w.solid(mx + nx / nl * 0.5, mz + nz / nl * 0.5, 1.2, b), K = hid && kd !== 7 ? (kd === 1 ? 0 : kd === 4 ? 6 : 0) : kd;
      const S = new T.Vector2(), sh = uv.map(a => new T.Vector2(a[0], a[1])); let tr = P.length === 3 ? [[0, 1, 2]] : T.ShapeUtils.triangulateShape(sh, []); for (const [a, c, d] of tr) { const A = pts[a], B = pts[c], D2 = pts[d], cr = ((B[1] - A[1]) * (D2[2] - A[2]) - (B[2] - A[2]) * (D2[1] - A[1])) * nx + ((B[0] - A[0]) * (D2[1] - A[1]) - (B[1] - A[1]) * (D2[0] - A[0])) * nz, o = cr > 0 ? [a, c, d] : [a, d, c]; G.tri(pts[o[0]], pts[o[1]], pts[o[2]], wall, [W[o[0]], W[o[1]], W[o[2]], K, sd], [eave - g0, pk - g0, u1 - u0]); }
    } else {
      let nx = 0, ny = 0, nz = 0; for (let i = 0; i < P.length; i++) { const a = P[i], c = P[(i + 1) % P.length]; nx += (a[1] - c[1]) * (a[2] + c[2]); ny += (a[2] - c[2]) * (a[0] + c[0]); nz += (a[0] - c[0]) * (a[1] + c[1]); } const l = Math.hypot(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l; if (ny < 0) { nx = -nx; ny = -ny; nz = -nz; } const hl = Math.hypot(nx, nz), ex = hl > 0.03 ? nz / hl : 1, ez = hl > 0.03 ? -nx / hl : 0, sx = hl > 0.03 ? nx / hl : 0, sz = hl > 0.03 ? nz / hl : 1, uv = P.map(p => [p[0] * ex + p[2] * ez, (p[0] * sx + p[2] * sz) / Math.max(ny, 0.25)]), pts = P.map(p => [X(p), Y(p), Z(p)]);
      const tr = P.length === 3 ? [[0, 1, 2]] : T.ShapeUtils.triangulateShape(P.map(p => new T.Vector2(p[0], p[2])), []); for (const [a, c, d] of tr) { const A = pts[a], B = pts[c], D2 = pts[d], up = (B[2] - A[2]) * (D2[0] - A[0]) - (B[0] - A[0]) * (D2[2] - A[2]), o = up > 0 ? [a, c, d] : [a, d, c]; G.tri(pts[o[0]], pts[o[1]], pts[o[2]], roofC, [uv[o[0]], uv[o[1]], uv[o[2]], 95, sd], [0, 0, 0]); }
      if (hl > 0.15 && ny > 0.3 && b.k !== 3) { let lo = 1e9; P.forEach(p => { lo = Math.min(lo, p[1]); }); for (let i = 0; i < P.length; i++) { const a = P[i], c = P[(i + 1) % P.length]; if (a[1] > lo + 0.12 || c[1] > lo + 0.12 || Math.hypot(a[0] - c[0], a[2] - c[2]) < 1) continue; const mx = X(a) / 2 + X(c) / 2 + sx * 0.6, mz = Z(a) / 2 + Z(c) / 2 + sz * 0.6; if (w.solid(mx, mz, lo - 0.3, b)) continue; // Dachueberstand mit Rinne
          const o = 0.42, dy = -o * hl / ny, f = (p, k, y) => [X(p) + sx * k, Y(p) + y, Z(p) + sz * k], A = f(a, 0, 0.02), B = f(c, 0, 0.02), C2 = f(c, o, dy + 0.02), D2 = f(a, o, dy + 0.02), up = (B[2] - A[2]) * (C2[0] - A[0]) - (B[0] - A[0]) * (C2[2] - A[2]) > 0, U1 = q => [q[0], q[1] - 0.12, q[2]], R1 = up ? [A, B, C2, D2] : [B, A, D2, C2]; G.quad(...R1, roofC); G.quad(U1(R1[3]), U1(R1[2]), U1(R1[1]), U1(R1[0]), dark); const g1 = R1[3], g2 = R1[2]; G.quad(g1, g2, U1(g2), U1(g1), zinc); } }
      if (hl > 0.35 && b.k === 0 && r > 0.25 && !b.ch && P.length > 2) { b.ch = 1; let hi = -1e9; P.forEach(p => { hi = Math.max(hi, p[1]); }); const t = P.filter(p => p[1] > hi - 0.3), cx = t.reduce((s, p) => s + p[0], 0) / t.length + (P.reduce((s, p) => s + p[0], 0) / P.length - t[0][0]) * 0.25, cz = t.reduce((s, p) => s + p[2], 0) / t.length + (P.reduce((s, p) => s + p[2], 0) / P.length - t[0][2]) * 0.25, y0 = b.y + hi - 1.3, y1 = b.y + hi + 0.75, k = [[-0.32, -0.25], [0.32, -0.25], [0.32, 0.25], [-0.32, 0.25]].map(([u, v]) => [b.x + cx + ex * u + sx * v, b.z + cz + ez * u + sz * v]), cc = r < 0.6 ? BRICK[0] : dark, sg = (k[1][0] - k[0][0]) * (k[2][1] - k[0][1]) - (k[1][1] - k[0][1]) * (k[2][0] - k[0][0]) > 0; for (let i = 0; i < 4; i++) { let A = k[i], B = k[(i + 1) % 4]; if (!sg) [A, B] = [B, A]; G.quad([A[0], y1, A[1]], [B[0], y1, B[1]], [B[0], y0, B[1]], [A[0], y0, A[1]], cc); } const c4 = sg ? [3, 2, 1, 0] : [0, 1, 2, 3]; G.quad(...c4.map(i => [k[i][0], y1, k[i][1]]), dark); }
    }
  }
}

// ---------- Strassen, Gelaende, Kacheln ----------
const blank = (() => { const t = new T.DataTexture(new Uint8Array([90, 95, 80, 255]), 1, 1); t.colorSpace = T.SRGBColorSpace; t.needsUpdate = true; return t; })();
const GRADE = 'vec3 ph(vec3 c){c*=vec3(1.1,1.,.78);float l=dot(c,vec3(.3,.59,.11));c=max(mix(vec3(l),c,1.3),0.);float v=smoothstep(.02,.3,(c.g-c.b)/(l+.03))*smoothstep(-.12,.06,(c.g-c.r)/(l+.03));c*=mix(vec3(1.),vec3(.98,1.12,.6),v);return pow(c,vec3(1.22))*.74;}\n';
const AER = GRADE + `uniform sampler2D tA,tK;uniform vec3 uO;uniform vec4 bx;vec3 aer(vec2 p,float lod){vec2 g=(p-uO.xy)/256.;return ph(uO.z>.5?textureLod(tA,g,lod).rgb:texture2D(tK,(p-bx.xy)/bx.zw).rgb);}vec3 aerS(vec2 p){vec2 g=(p-uO.xy)/256.;return ph(uO.z>.5?texture2D(tA,g).rgb:texture2D(tK,(p-bx.xy)/bx.zw).rgb);}\n`;
export function makeTown(scene, tier) {
  const w = loadMap(), chunks = new Map(), byB = new Map(), byR = new Map(), SH = {}, ck = (x, z) => key(Math.floor(x / CH), Math.floor(z / CH)), add = (m, k, v) => { m.has(k) || m.set(k, []); m.get(k).push(v); };
  const tx = (c, srgb) => { const t = new T.CanvasTexture(c); t.flipY = false; if (srgb) t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t; }, tK = { value: tx(GEO.karte, true) }, tM = { value: tx(w.mask) }, bx = { value: new T.Vector4(X0, Z0, W, H) };
  const wet = { value: 0 };
  const groundMat = (tex, i, j, far) => { const u = { tA: { value: tex || blank }, tK, tM, bx, uO: { value: new T.Vector3(i * CH, j * CH, tex ? 1 : 0) }, uTime: U.time, uP: SH.uP ||= { value: new T.Vector3() } }, m = new T.MeshStandardMaterial({ envMapIntensity: 1 });
    m.onBeforeCompile = s => { Object.assign(s.uniforms, u); s.vertexShader = `varying vec3 vW;uniform vec3 uP;\n` + s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>\nvW=position;${far ? 'float fd=length(position.xz-uP.xz);transformed.y-=7.*(1.-smoothstep(uP.y-140.,uP.y,fd));' : ''}`);
      s.fragmentShader = `varying vec3 vW;uniform sampler2D tM;uniform float uTime;\n${NOISE}${AER}` + s.fragmentShader.replace('#include <color_fragment>', `vec2 g=(vW.xz-bx.xy)/bx.zw;vec3 mk=texture2D(tM,g).rgb;float wa=smoothstep(.4,.6,mk.r),dn=length(vViewPosition),nr=1.-smoothstep(18.,95.,dn),n1=1.-smoothstep(5.,26.,dn);vec3 c=aerS(vW.xz);
        float gn=smoothstep(.0,.09,c.g*1.02-max(c.r,c.b)),f=mix(.5,fbm(vec3(vW.xz*2.1,2.)),nr),f3=mix(.5,fbm(vec3(vW.xz*vec2(9.,9.),7.)),n1),hd=smoothstep(.35,.75,mk.b);
        float det=mix(.68+.64*f,.86+.28*f,hd)*mix(1.,.55+.9*f3,n1*mix(.9,.35,hd));c*=mix(1.,det,nr);c=mix(c,c*vec3(1.02,1.06,.92),gn*.6);
        c=mix(c,vec3(.006,.024,.034),wa*.92);diffuseColor.rgb=c;`)
        .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=mix(.95,.07,wa);').replace('#include <normal_fragment_maps>', 'if(wa>.1){float t=uTime*.7;vec2 q=vW.xz*.42;float fq=1.-smoothstep(60.,500.,dn);vec3 bn=vec3(n3(vec3(q+t,t*.4))+.5*n3(vec3(q*2.7-t,1.))-.75,0.,n3(vec3(q-t,4.+t*.4))+.5*n3(vec3(q*2.7+t,9.))-.75)*.13*(.15+.85*fq);normal=normalize(normal+(viewMatrix*vec4(bn,0.)).xyz*wa);}else if(nr>.01){float b=(f*.10+f3*.035*n1)*(1.-hd*.8);vec3 dp=dFdx(-vViewPosition),dq=dFdy(-vViewPosition);vec3 r1=cross(dq,normal),r2=cross(normal,dp);float dt=dot(dp,r1);vec3 gr=sign(dt)*(dFdx(b)*r1+dFdy(b)*r2);normal=normalize(abs(dt)*normal-gr*nr*.8);}'); };
    m.customProgramCacheKey = () => 'gnd' + !!far; return m; };
  const roadMat = (tex, i, j) => { const u = { tA: { value: tex || blank }, tK, bx, uO: { value: new T.Vector3(i * CH, j * CH, tex ? 1 : 0) } }, m = new T.MeshStandardMaterial({ envMapIntensity: 0.8, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -30 });
    m.onBeforeCompile = s => { Object.assign(s.uniforms, u); s.vertexShader = 'attribute vec3 rd;varying vec3 vR;varying vec3 vP;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvR=rd;vP=position;');
      s.fragmentShader = 'varying vec3 vR;varying vec3 vP;float ro=.9,bm=0.;\n' + NOISE + AER + s.fragmentShader.replace('#include <color_fragment>', `float t=floor(vR.z+.5),ax=abs(vR.x),d=length(vViewPosition),nr=1.-smoothstep(10.,45.,d);float f=fbm(vec3(vP.xz*1.3,1.)),g=mix(.5,n3(vec3(vP.xz*38.,3.)),nr),cr=smoothstep(.012,.0,abs(fbm(vec3(vP.xz*.8,8.))-.5))*smoothstep(.55,.7,n3(vec3(vP.xz*.11,2.)));float pt=step(.8,h21(floor(vec2(vR.y/7.,vR.x*1.5+2.))))*step(ax,.9);
        vec3 av=aer(vP.xz,5.);float l=dot(av,vec3(.3,.59,.11));vec3 c=mix(av,vec3(l),.75);float al;
        if(t>8.5){c=mix(c,vec3(.22,.212,.2),.65)*(.8+.35*f);vec2 q=vP.xz*2.6;q.x+=.5*mod(floor(q.y),2.);vec2 z=fract(q);float jo=min(min(z.x,1.-z.x),min(z.y,1.-z.y));c*=mix(1.,.62+.38*smoothstep(.0,.07,jo),nr)*(.88+.24*mix(.5,h21(floor(q)),nr));bm=smoothstep(0.,.07,jo)*.012*nr;c=mix(c,vec3(.33,.32,.305),step(.94,ax));al=.92;}
        else{c=mix(c,vec3(.115,.112,.11),.72)*(.78+.36*f)*(.72+.56*g);c*=1.-.5*cr*nr-.16*pt;c*=1.+.1*smoothstep(.25,.0,abs(ax-.5));bm=g*.006*nr;ro=.86-.1*f;al=.94;
          float wr=.75+.25*smoothstep(.3,.6,f);if(t<2.5&&t>.5)c=mix(c,vec3(.72),(1.-smoothstep(.014,.02,ax))*step(.5,fract(vR.y/9.))*wr);if(t<1.5)c=mix(c,vec3(.72),smoothstep(.925,.932,ax)*(1.-smoothstep(.955,.962,ax))*wr);if(t>6.5)al*=.0;}
        al*=(1.-smoothstep(45.,130.,d))*(1.-smoothstep(.93,1.,ax)*step(t,8.5)*.7);diffuseColor=vec4(c,al);`).replace('#include <roughnessmap_fragment>', 'float roughnessFactor=ro;')
        .replace('#include <normal_fragment_maps>', 'if(nr>.01){vec3 dp=dFdx(-vViewPosition),dq=dFdy(-vViewPosition);vec3 r1=cross(dq,normal),r2=cross(normal,dp);float dt=dot(dp,r1);normal=normalize(abs(dt)*normal-sign(dt)*(dFdx(bm)*r1+dFdy(bm)*r2)*nr);}'); };
    m.customProgramCacheKey = () => 'road2'; return m; };

  // Haeuser: alle auf einmal, je Kachel ein Netz
  w.builds.forEach(b => add(byB, ck(b.x, b.z), b)); const homes = new Map(), plain = houseMat(null, 0, 0); for (const [k, L] of byB) { const G = new Geo(); L.forEach(b => house(G, b, w)); if (!G.p.length) continue; const m = new T.Mesh(G.geo(), plain); m.castShadow = m.receiveShadow = true; m.matrixAutoUpdate = false; scene.add(m); homes.set(k, m); }
  if (!globalThis.__dumpTown) { w.builds.forEach(b => { delete b.q; }); GEO.haus = null; }
  w.roads.forEach(r => { if (r.t === 6 || r.t === 5) return; const p = r.p, n = p.length / 2, hw = WIDTH[r.t] / 2, off = [], len = [0]; // Gehrung an jedem Punkt
    for (let i = 0; i < n; i++) { const d = j => { const x = p[j * 2 + 2] - p[j * 2], z = p[j * 2 + 3] - p[j * 2 + 1], l = Math.hypot(x, z) || 1; return [x / l, z / l, l]; }, a = i ? d(i - 1) : d(0), b = i < n - 1 ? d(i) : a; let nx = -(a[1] + b[1]), nz = a[0] + b[0]; const l = Math.hypot(nx, nz) || 1; nx /= l; nz /= l; const k = Math.min(1.8, 1 / Math.max(0.4, nx * -a[1] + nz * a[0])); off.push([nx * k, nz * k]); if (i) len.push(len[i - 1] + a[2]); }
    for (let i = 0; i < n - 1; i++) add(byR, ck((p[i * 2] + p[i * 2 + 2]) / 2, (p[i * 2 + 1] + p[i * 2 + 3]) / 2), { t: r.t, hw, a: [p[i * 2], p[i * 2 + 1]], b: [p[i * 2 + 2], p[i * 2 + 3]], oa: off[i], ob: off[i + 1], l0: len[i], l1: len[i + 1] }); });
  const ribbon = (list, grow, ty, order, mat) => { const P = [], N = [], R = []; for (const s of list) { const g = s.hw + grow, L = s.l1 - s.l0, st = Math.max(1, Math.ceil(L / 4)), cr = Math.max(1, Math.ceil(g / 2.2)); const pt = (t, k) => { const x = s.a[0] + (s.b[0] - s.a[0]) * t + (s.oa[0] + (s.ob[0] - s.oa[0]) * t) * g * k, z = s.a[1] + (s.b[1] - s.a[1]) * t + (s.oa[1] + (s.ob[1] - s.oa[1]) * t) * g * k; return [x, groundH(x, z) + 0.03, z, k, s.l0 + L * t]; }; for (let i = 0; i < st; i++) for (let j = 0; j < cr; j++) { const k0 = -1 + 2 * j / cr, k1 = -1 + 2 * (j + 1) / cr, q = [pt(i / st, k0), pt(i / st, k1), pt((i + 1) / st, k1), pt((i + 1) / st, k0)]; for (const o of [0, 1, 2, 0, 2, 3]) { P.push(q[o][0], q[o][1], q[o][2]); N.push(0, 1, 0); R.push(q[o][3], q[o][4], ty ?? s.t); } } } if (!P.length) return null; const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(N, 3)); g.setAttribute('rd', new T.Float32BufferAttribute(R, 3)); const m = new T.Mesh(g, mat); m.receiveShadow = true; m.renderOrder = order; return m; };
  const nrm = (x, z, e, o, n) => { const a = groundH(x - e, z) - groundH(x + e, z), b = groundH(x, z - e) - groundH(x, z + e), l = Math.hypot(a, 2 * e, b); n[o] = a / l; n[o + 1] = 2 * e / l; n[o + 2] = b / l; };
  const idxOf = {}, gridI = n => idxOf[n] ||= (() => { const I = new Uint32Array(n * n * 6); let o = 0; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const a = j * (n + 1) + i, b = a + 1, c = a + n + 1, d = c + 1; I[o++] = a; I[o++] = c; I[o++] = b; I[o++] = b; I[o++] = c; I[o++] = d; } return new T.BufferAttribute(I, 1); })();
  const patchG = (x0, z0, size, n) => { const P = new Float32Array((n + 1) ** 2 * 3), N = new Float32Array(P.length), s = size / n; let o = 0; for (let j = 0; j <= n; j++) for (let i = 0; i <= n; i++, o += 3) { const x = x0 + i * s, z = z0 + j * s; P[o] = x; P[o + 1] = groundH(x, z); P[o + 2] = z; nrm(x, z, Math.max(4, s * 0.7), o, N); } const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setAttribute('normal', new T.BufferAttribute(N, 3)); g.setIndex(gridI(n)); return g; };
  { const fm = groundMat(null, 0, 0, true); for (let i = 0; i < W; i += 1024) for (let j = 0; j < H; j += 1024) { const m = new T.Mesh(patchG(X0 + i, Z0 + j, 1024, 32), fm); m.receiveShadow = false; m.renderOrder = -7; scene.add(m); } }
  // Luftbild einer Kachel nachladen, Aufloesung nach Qualitaetsstufe
  const texOf = async (i, j) => { const k = i + '_' + j; if (!GEO.tiles.has(k)) return null; const b = await (await fetch(`geo/a/${k}.webp`)).blob(), im = await createImageBitmap(b, tier() < 2 ? { resizeWidth: 512, resizeHeight: 512, resizeQuality: 'medium' } : {}), t = new T.Texture(im); t.flipY = false; t.colorSpace = T.SRGBColorSpace; t.anisotropy = tier() ? 8 : 2; t.wrapS = t.wrapT = T.ClampToEdgeWrapping; t.needsUpdate = true; return t; };
  const trees = makeTrees(), farT = trees.far(scene, tier() ? 1 : 2);
  function build(k) {
    const [i, j] = k.split(',').map(Number), g = new T.Group(), B = byB.get(k) || [], R = byR.get(k) || [], spots = [], lamps = [], poles = [], pools = []; g.userData = { spots, lamps, i, j, tex: null, trees: null }; if (i * CH < X0 || j * CH < Z0 || i * CH >= X0 + W || j * CH >= Z0 + H) { scene.add(g); return g; }
    const town = B.length > 5; R.sort((a, b) => b.t - a.t);
    for (const s of R) { if (s.t < 1 || s.t > 4) continue; const L = s.l1 - s.l0, dx = (s.b[0] - s.a[0]) / (L || 1), dz = (s.b[1] - s.a[1]) / (L || 1);
      if (town && s.t < 4) for (let q = Math.ceil(s.l0 / 36) * 36; q < s.l1; q += 36) { const sd = Math.round(q / 36) % 2 ? 1 : -1, x = s.a[0] + dx * (q - s.l0) - dz * sd * (s.hw + 1.3), z = s.a[1] + dz * (q - s.l0) + dx * sd * (s.hw + 1.3); if (w.solid(x, z, 1)) continue; const y = groundH(x, z), pm = M(0x4a4f52, 0.45, 0.6); poles.push(cyl(0.055, 0.085, 5.6, 7, pm, x, y + 2.8, z), cube(1.1, 0.06, 0.1, pm, x + dz * sd * 0.5, y + 5.6, z - dx * sd * 0.5, 0, Math.atan2(dx * sd, dz * sd)), cube(0.62, 0.09, 0.2, pm, x + dz * sd * 1.1, y + 5.58, z - dx * sd * 1.1, 0, Math.atan2(dx * sd, dz * sd))); lamps.push([x + dz * sd * 1.1, y + 5.48, z - dx * sd * 1.1, 0xffd09a, 0, Math.atan2(dx * sd, dz * sd)]); pools.push([x + dz * sd * 1.8, z - dx * sd * 1.8]); }
      if (town && s.t > 1) for (let q = Math.ceil((s.l0 - 17) / 47) * 47 + 17; q < s.l1 - 2; q += 47) { const r = h2(q + s.a[0], s.a[1]); if (r > 0.5) continue; const sd = r < 0.25 ? 1 : -1, x = s.a[0] + dx * (q - s.l0) - dz * sd * (s.hw - 0.6), z = s.a[1] + dz * (q - s.l0) + dx * sd * (s.hw - 0.6); if (!w.solid(x, z, 1)) spots.push({ x, z, a: Math.atan2(dx * sd, dz * sd) + Math.PI, r: r * 2 }); } }
    const put = m => { if (m) { m.matrixAutoUpdate = false; g.add(m); } }, gm = groundMat(null, i, j), rm = roadMat(null, i, j), gr = new T.Mesh(patchG(i * CH, j * CH, CH, 64), gm); gr.receiveShadow = true; gr.renderOrder = -6; put(gr);
    put(ribbon(town ? R.filter(s => s.t < 4 && s.t > 0) : [], 1.6, 9, -5, rm)); put(ribbon(R.filter(s => s.t < 7), 0, undefined, -4, rm)); if (poles.length) { put(mesh(poles, lit, true)); const bu = bulbs(lamps, 0.5); bu.userData.night = 1; put(bu); const q = new T.InstancedMesh(poolG, poolMat, pools.length), o = new T.Object3D(), up = new T.Vector3(0, 1, 0), nv = [0, 0, 0]; pools.forEach(([x, z], n) => { nrm(x, z, 4, 0, nv); o.position.set(x, groundH(x, z) + 0.06, z); o.quaternion.setFromUnitVectors(up, new T.Vector3(...nv)); o.updateMatrix(); q.setMatrixAt(n, o.matrix); }); q.renderOrder = -3; q.userData.night = 1; put(q); }
    scene.add(g); texOf(i, j).then(t => { if (!t) return; if (chunks.get(k) !== g) { t.dispose(); return; } g.userData.tex = t; for (const m of [gm, rm]) { m.userData.t = t; } const G2 = groundMat(t, i, j), R2 = roadMat(t, i, j); g.traverse(o => { if (o.material === gm) o.material = G2; else if (o.material === rm) o.material = R2; }); const hm = homes.get(k); if (hm) hm.material = houseMat(t, i, j); }).catch(() => {}); return g;
  }
  const poolG = new T.PlaneGeometry(15, 15).rotateX(-Math.PI / 2); Object.assign(poolMat, { polygonOffset: true, polygonOffsetFactor: -6, polygonOffsetUnits: -60 }); const poolC = new T.Color(0.24, 0.145, 0.055);
  const grass = makeGrass(w, tK, tM, bx); scene.add(grass); landmarks(scene, w); globalThis.__dumpTown?.({ byB, byR, ribbon, build, Geo, house, w, CH }); let last = '';
  return {
    w, chunks, grass, trees, homes,
    update(x, z, rad, max = 1) {
      SH.uP.value.set(x, (rad + 0.1) * CH, z); const ci = Math.floor(x / CH), cj = Math.floor(z / CH), want = []; for (let i = -rad - 1; i <= rad + 1; i++) for (let j = -rad - 1; j <= rad + 1; j++) { const d = Math.hypot((ci + i + 0.5) * CH - x, (cj + j + 0.5) * CH - z); if (d < (rad + 0.75) * CH) want.push([d, key(ci + i, cj + j)]); } want.sort((a, b) => a[0] - b[0]);
      const set = new Set(want.map(q => q[1])); for (const [k, g] of chunks) if (!set.has(k) && Math.hypot((g.userData.i + 0.5) * CH - x, (g.userData.j + 0.5) * CH - z) > (rad + 1.2) * CH) { scene.remove(g); const hm = homes.get(k); if (hm && hm.material !== plain) { hm.material.dispose(); hm.material = plain; } g.traverse(o => { if (o === g) return; if (o.geometry !== poolG) o.geometry?.dispose(); if (o.isInstancedMesh) o.dispose(); else if (o.isMesh && o.material !== lit && o !== g.userData.trees) o.material.dispose(); }); g.userData.tex?.dispose(); chunks.delete(k); this.onDrop?.(g); }
      for (const [, k] of want) if (!chunks.has(k)) { const g = build(k); chunks.set(k, g); this.onBuild?.(g); if (--max <= 0) break; }
      // Echte Baumkronen im Umkreis, dahinter Bilder
      const nt = tier() ? 1 : 0, id = ci + ',' + cj; if (id !== last || !this.tn) { last = id; this.tn = true; } trees.uP.value.set((ci + 0.5) * CH, (nt + 0.5) * CH, (cj + 0.5) * CH);
      for (const [k, g] of chunks) { const n = Math.max(Math.abs(g.userData.i - ci), Math.abs(g.userData.j - cj)) <= nt, d = g.userData; if (n && !d.trees) { d.trees = trees.near(d.i - X0 / CH, d.j - Z0 / CH) || new T.Object3D(); g.add(d.trees); } if (d.trees) d.trees.visible = n; }
      const nv = Math.max(0, Math.min(1, U.night.value * 1.4 - 0.2)); if (Math.abs(nv - (this.nv ?? -1)) > 0.02) { this.nv = nv; poolMat.color.copy(poolC).multiplyScalar(nv); } for (const g of chunks.values()) for (const o of g.children) if (o.userData.night) o.visible = nv > 0.05;
    },
  };
}
const poolMat = new T.MeshBasicMaterial({ color: new T.Color(0.42, 0.26, 0.1), transparent: true, blending: T.AdditiveBlending, depthWrite: false, map: (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, '#fff'); g.addColorStop(0.5, '#666'); g.addColorStop(1, '#000'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); return new T.CanvasTexture(c); })() });
// Grasbueschel laufen mit dem Spieler mit, wachsen nur, wo das Luftbild gruen ist
function makeGrass(w, tK, tM, bx) {
  const gm = new T.MeshLambertMaterial({ side: T.DoubleSide }), bl = [], N = 15000, S = 52; for (let i = 0; i < 5; i++) { const a = i * 1.37, c = Math.cos(a), s = Math.sin(a), l = 0.05 + i * 0.035, h = 0.13 + (i % 3) * 0.055; bl.push(c * -0.014 + s * l, 0, s * -0.014 + c * l, c * 0.014 + s * l, 0, s * 0.014 + c * l, s * l * 2.3, h, c * l * 2.3); }
  const g = new T.InstancedBufferGeometry(), off = new Float32Array(N * 3); g.setAttribute('position', new T.Float32BufferAttribute(bl, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(bl.map((_, i) => +(i % 3 === 1)), 3)); for (let i = 0; i < N; i++) { off[i * 3] = Math.random() * S; off[i * 3 + 1] = Math.random(); off[i * 3 + 2] = Math.random() * S; } g.setAttribute('off', new T.InstancedBufferAttribute(off, 3)); g.instanceCount = N;
  const ht = new T.DataTexture(GEO.H, GEO.w, GEO.hh, T.RedFormat, T.FloatType); ht.needsUpdate = true; const u = { uP: { value: new T.Vector2() }, tH: { value: ht }, tK, tM, bx, uTime: U.time };
  gm.onBeforeCompile = s => { Object.assign(s.uniforms, u); s.vertexShader = `attribute vec3 off;uniform vec2 uP;uniform vec4 bx;uniform sampler2D tM,tK,tH;uniform float uTime;varying vec4 vG;${GRADE}
    float hh(vec2 p){vec2 f=(p-vec2(${GEO.x0}.,${GEO.z0}.))/${GEO.s}.;ivec2 i=ivec2(floor(f));f-=floor(f);float a=texelFetch(tH,i,0).r,b=texelFetch(tH,i+ivec2(1,0),0).r,c=texelFetch(tH,i+ivec2(0,1),0).r,d=texelFetch(tH,i+ivec2(1,1),0).r;return f.x+f.y<1.?a+(b-a)*f.x+(c-a)*f.y:d+(c-d)*(1.-f.x)+(b-d)*(1.-f.y);}\n` + s.vertexShader.replace('#include <begin_vertex>', `vec2 gp=off.xz+floor((uP-off.xz)/${S}.+.5)*${S}.;vec2 gu=(gp-bx.xy)/bx.zw;vec3 mk=texture2D(tM,gu).rgb;vec3 gc=texture2D(tK,gu).rgb;float gn=smoothstep(.0,.04,gc.g-max(gc.r,gc.b)+.012);
      float gs=(.55+off.y)*gn*(1.-smoothstep(.12,.3,mk.r+mk.b))*smoothstep(${S / 2}.,${S / 2 - 10}.,length(gp-uP));float ga=off.y*62.8;vec3 transformed=vec3(position.x*cos(ga)-position.z*sin(ga),position.y,position.x*sin(ga)+position.z*cos(ga))*gs*1.25;transformed.xz+=gp+vec2(sin(uTime*1.8+gp.x*.4),cos(uTime*1.5+gp.y*.4))*position.y*.16*gs;if(gs>.01)transformed.y+=hh(gp);else transformed.y=-999.;vG=vec4(ph(gc)*(.8+.5*fract(off.y*37.)),position.y);`);
    s.fragmentShader = 'varying vec4 vG;\n' + s.fragmentShader.replace('#include <color_fragment>', 'diffuseColor.rgb=vG.rgb*(.7+vG.a*4.5);').replace('#include <normal_fragment_begin>', 'vec3 normal=normalize((viewMatrix*vec4(0.,1.,0.,0.)).xyz);vec3 nonPerturbedNormal=normal;'); };
  const m = new T.Mesh(g, gm); m.frustumCulled = false; m.receiveShadow = true; m.layers.set(1); m.userData.at = (x, z) => u.uP.value.set(x, z); return m;
}
function landmarks(scene, w) { // Schilder an den Zielen
  for (const [id, bg] of [['rathaus', '#8a1218'], ['dome', '#b3121a'], ['brau', '#20262e'], ['keller', '#3a2a24'], ['wand', '#5a4630'], ['cyriakus', '#2c2a30'], ['abtei', '#2c2a30']]) { const q = place(id), n = w.nodes[w.near(q.x, q.z, 4)], a = Math.atan2(q.x - n.x, q.z - n.z), p = { x: n.x + Math.sin(a) * 6.5, z: n.z + Math.cos(a) * 6.5 }; w.push(p, 1.2); const g = new T.Group(), s = sign(q.n, { w: 3.6, bg, hdr: 0.9 }); s.position.y = 2.7; const s2 = s.clone(); s2.rotation.y = Math.PI; s2.position.z = -0.12; g.add(s, s2, mesh([cyl(0.05, 0.05, 3.2, 8, C.steel, -1.6, 1.6, -0.06), cyl(0.05, 0.05, 3.2, 8, C.steel, 1.6, 1.6, -0.06)])); g.position.set(p.x, groundH(p.x, p.z), p.z); g.rotation.y = a + Math.PI; scene.add(g); }
}
