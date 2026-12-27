import * as T from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { music } from './audio.js';

export const C = {
  night: 0x140c12, ground: 0x2b2226, red: 0xe0262c, white: 0xf6efe4, banana: 0xffd21f,
  steel: 0x8b9097, dark: 0x1d1a20, wood: 0xa9703f, fur: 0x6b4128, skin: 0xe2ad7d, blue: 0x2f7fe0, teal: 0x19b5a5,
};
export const rnd = (a, b) => a + Math.random() * (b - a);
export const pick = a => a[Math.floor(Math.random() * a.length)];

// Bauteile werden mit Farbe pro Punkt zu EINEM Mesh verschmolzen: ein Zeichenaufruf je Objekt
export const lit = new T.MeshLambertMaterial({ vertexColors: true });
export const glow = new T.MeshBasicMaterial({ vertexColors: true });
export function part(geo, color, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) {
  const g = geo.index ? geo.toNonIndexed() : geo.clone();
  g.deleteAttribute('uv');
  g.applyMatrix4(new T.Matrix4().compose(new T.Vector3(x, y, z), new T.Quaternion().setFromEuler(new T.Euler(rx, ry, rz)), new T.Vector3(1, 1, 1)));
  const c = new T.Color(color), n = g.attributes.position.count, a = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) c.toArray(a, i * 3);
  return g.setAttribute('color', new T.BufferAttribute(a, 3));
}
export const box = (w, h, d, ...r) => part(new T.BoxGeometry(w, h, d), ...r);
export const cyl = (a, b, h, s, ...r) => part(new T.CylinderGeometry(a, b, h, s), ...r);
export const ball = (r, ...x) => part(new T.SphereGeometry(r, 14, 10), ...x);
export const geoOf = parts => mergeGeometries(parts);
export const mesh = (parts, mat = lit) => new T.Mesh(mergeGeometries(parts), mat);

const softTex = (() => {
  const c = document.createElement('canvas'); c.width = c.height = 64;
  const x = c.getContext('2d'), g = x.createRadialGradient(32, 32, 0, 32, 32, 32);
  g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.35, 'rgba(255,255,255,.35)'); g.addColorStop(1, 'rgba(255,255,255,0)');
  x.fillStyle = g; x.fillRect(0, 0, 64, 64);
  return new T.CanvasTexture(c);
})();
export function halo(color, size, opacity = 0.6) {
  const s = new T.Sprite(new T.SpriteMaterial({ map: softTex, color, opacity, blending: T.AdditiveBlending, depthWrite: false, fog: false }));
  s.scale.setScalar(size); return s;
}
const shadowGeo = new T.PlaneGeometry(1, 1).rotateX(-Math.PI / 2);
export function shadow(size) {
  const m = new T.Mesh(shadowGeo, new T.MeshBasicMaterial({ map: softTex, color: 0, transparent: true, opacity: 0.75, depthWrite: false }));
  m.scale.setScalar(size); m.position.y = 0.03; m.renderOrder = 1; return m;
}

export function sign(text, { bg = '#e0262c', fg = '#f6efe4', w = 5 } = {}) {
  const c = document.createElement('canvas'), x = c.getContext('2d');
  c.width = 512; c.height = 128;
  const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace;
  const draw = () => {
    x.fillStyle = bg; x.fillRect(0, 0, 512, 128);
    x.strokeStyle = fg; x.lineWidth = 6; x.strokeRect(9, 9, 494, 110);
    let s = 72; do x.font = `${s}px "Bowlby One", Impact, sans-serif`; while (x.measureText(text).width > 460 && --s > 20);
    x.fillStyle = fg; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(text, 256, 68); t.needsUpdate = true;
  };
  draw(); document.fonts?.load('40px "Bowlby One"').then(draw).catch(() => {});
  return new T.Mesh(new T.PlaneGeometry(w, w / 4), new T.MeshBasicMaterial({ map: t }));
}

const beamGeo = new T.CylinderGeometry(0.12, 2.1, 26, 12, 1, true).translate(0, -13, 0).rotateX(Math.PI);
export function beam(color) {
  return new T.Mesh(beamGeo, new T.ShaderMaterial({
    uniforms: { c: { value: new T.Color(color) }, a: { value: 0.4 } }, transparent: true, depthWrite: false,
    blending: T.AdditiveBlending, side: T.DoubleSide,
    vertexShader: 'varying float h;void main(){h=position.y/26.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: 'uniform vec3 c;uniform float a;varying float h;void main(){gl_FragColor=vec4(c,a*pow(1.-h,1.6));}',
  }));
}

export function sky(scene, color = C.night, near = 30, far = 95) {
  scene.background = new T.Color(color); scene.fog = new T.Fog(color, near, far);
  const hemi = new T.HemisphereLight(0xffe9d2, 0x4a2a35, 2.1), key = new T.DirectionalLight(0xffd9a0, 2.2);
  key.position.set(-6, 12, 8); scene.add(hemi, key);
  return { hemi, key };
}

// ---------- Affe ----------
export const LOOKS = [
  { id: 'classic', name: 'Käfig-Affe', cost: 0, fur: C.fur },
  { id: 'shades', name: 'Sonnenbrille', cost: 60, fur: 0x4a3530, shades: C.dark },
  { id: 'bucket', name: 'Fischerhut', cost: 150, fur: C.fur, hat: 'bucket' },
  { id: 'circus', name: 'Zirkusdirektor', cost: 300, fur: 0x3a2f35, hat: 'top', vest: C.red },
  { id: 'white', name: 'Schneeaffe', cost: 500, fur: 0xe9e2da, shades: C.red },
  { id: 'gold', name: 'Goldener Gorilla', cost: 1000, fur: 0xf0b51c, shades: C.dark, vest: C.dark },
];
export function makeApe(look = LOOKS[0]) {
  const F = look.fur, S = C.skin, g = new T.Group(), body = new T.Group();
  const torso = [ball(0.52, F, 0, 1.02, 0), ball(0.44, F, 0, 1.42, 0), ball(0.36, S, 0, 1.05, 0.24)];
  if (look.vest) torso.push(part(new T.SphereGeometry(0.57, 14, 10, Math.PI * 0.8, Math.PI * 1.4), look.vest, 0, 1.22, 0));
  body.add(mesh(torso));
  const head = new T.Group(); head.position.y = 1.86;
  const h = [ball(0.46, F, 0, 0.12, 0), part(new T.SphereGeometry(0.3, 14, 10).scale(1.2, 0.8, 0.8), S, 0, -0.04, 0.32),
    ball(0.17, S, -0.17, 0.2, 0.32), ball(0.17, S, 0.17, 0.2, 0.32), ball(0.17, F, -0.5, 0.12, 0), ball(0.17, F, 0.5, 0.12, 0),
    ball(0.1, S, -0.53, 0.12, 0.09), ball(0.1, S, 0.53, 0.12, 0.09), ball(0.035, C.dark, -0.07, 0.03, 0.57), ball(0.035, C.dark, 0.07, 0.03, 0.57),
    box(0.3, 0.035, 0.05, 0x7a2f28, 0, -0.13, 0.54)];
  if (look.shades) h.push(box(0.36, 0.2, 0.08, look.shades, -0.2, 0.23, 0.46), box(0.36, 0.2, 0.08, look.shades, 0.2, 0.23, 0.46), box(1, 0.06, 0.06, look.shades, 0, 0.28, 0.42));
  else h.push(ball(0.085, 0xffffff, -0.17, 0.22, 0.43), ball(0.085, 0xffffff, 0.17, 0.22, 0.43), ball(0.045, C.dark, -0.16, 0.22, 0.5), ball(0.045, C.dark, 0.16, 0.22, 0.5));
  if (look.hat === 'bucket') h.push(cyl(0.36, 0.44, 0.32, 14, C.banana, 0, 0.56, 0), cyl(0.44, 0.66, 0.14, 14, C.banana, 0, 0.38, 0));
  if (look.hat === 'top') h.push(cyl(0.36, 0.33, 0.6, 16, C.dark, 0, 0.8, 0), cyl(0.58, 0.58, 0.05, 16, C.dark, 0, 0.5, 0), cyl(0.35, 0.35, 0.12, 16, C.red, 0, 0.58, 0));
  head.add(mesh(h)); body.add(head);
  const limb = (x, y, len, r) => {
    const p = new T.Group(); p.position.set(x, y, 0);
    p.add(mesh([part(new T.CapsuleGeometry(r, len, 4, 8), F, 0, -len / 2, 0), ball(r * 1.35, S, 0, -len - r * 0.4, 0.04)])); return p;
  };
  const aL = limb(-0.52, 1.5, 0.75, 0.13), aR = limb(0.52, 1.5, 0.75, 0.13), lL = limb(-0.24, 0.68, 0.4, 0.16), lR = limb(0.24, 0.68, 0.4, 0.16);
  body.add(aL, aR, lL, lR); g.add(body);
  const sh = shadow(2); g.add(sh);
  g.userData = {
    body,
    run(p, amt = 1) {
      const s = Math.sin(p) * amt;
      aL.rotation.set(s * 1.2, 0, -0.18); aR.rotation.set(-s * 1.2, 0, 0.18); lL.rotation.x = -s; lR.rotation.x = s;
      body.position.y = Math.abs(Math.cos(p)) * 0.13 * amt; body.rotation.x = 0.16 * amt; head.rotation.set(-0.1 * amt, 0, 0);
    },
    dance(b) {
      const k = Math.abs(Math.sin(b * Math.PI)), s = Math.sin(b * Math.PI);
      body.position.y = k * 0.16; body.rotation.x = 0; aL.rotation.set(0, 0, -2.2 - k * 0.6); aR.rotation.set(0, 0, 2.2 + k * 0.6);
      lL.rotation.x = s * 0.3; lR.rotation.x = -s * 0.3; head.rotation.set(k * 0.18, s * 0.25, 0);
    },
    air() { aL.rotation.set(0, 0, -2.6); aR.rotation.set(0, 0, 2.6); lL.rotation.x = -0.8; lR.rotation.x = 0.5; body.rotation.x = 0.1; },
    setY(y) { body.position.y = y; sh.material.opacity = 0.75 / (1 + y); },
  };
  return g;
}

// ---------- Publikum: ein Zeichenaufruf fuer hunderte Affen, huepft im Shader zum Takt ----------
const crowdU = { uBeat: { value: 0 } };
const crowdMat = new T.MeshLambertMaterial({ vertexColors: true });
crowdMat.onBeforeCompile = s => {
  s.uniforms.uBeat = crowdU.uBeat;
  s.vertexShader = 'uniform float uBeat;\n' + s.vertexShader.replace('#include <begin_vertex>',
    `vec3 transformed=position;float ph=fract(sin(dot(instanceMatrix[3].xz,vec2(12.9,78.2)))*43758.5);
     float k=abs(sin(3.14159*(uBeat+ph*.18)));transformed.y+=k*(.15+ph*.45);
     if(position.y>1.25&&abs(position.x)>.4)transformed.y+=k*.3*ph;`);
};
let crowdGeo;
export function crowd(spots, facing = Math.PI) {
  crowdGeo ||= geoOf([part(new T.CapsuleGeometry(0.38, 0.6, 3, 8), 0xffffff, 0, 0.75, 0), part(new T.SphereGeometry(0.33, 8, 6), 0x8a5a3a, 0, 1.55, 0),
    part(new T.SphereGeometry(0.22, 8, 6), C.skin, 0, 1.5, 0.2), box(0.13, 0.75, 0.13, 0x8a5a3a, -0.48, 1.5, 0, 0, 0, 0.3), box(0.13, 0.75, 0.13, 0x8a5a3a, 0.48, 1.5, 0, 0, 0, -0.3)]);
  const m = new T.InstancedMesh(crowdGeo, crowdMat, spots.length), o = new T.Object3D(), c = new T.Color();
  const shirts = [C.red, C.dark, C.white, C.banana, 0x4a3530, C.teal, 0x35303a];
  spots.forEach(([x, z, f], i) => {
    o.position.set(x, 0, z); o.rotation.y = (f ?? facing) + rnd(-0.3, 0.3); o.scale.setScalar(rnd(0.85, 1.1)); o.updateMatrix();
    m.setMatrixAt(i, o.matrix); m.setColorAt(i, c.set(pick(shirts)));
  });
  m.frustumCulled = false; return m;
}
export const crowdTick = () => { crowdU.uBeat.value = music.beat; };

// ---------- Requisiten ----------
export function bananaGeo() {
  const g = new T.TorusGeometry(0.34, 0.12, 6, 10, Math.PI * 0.85), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { // Enden spitz zulaufen lassen
    const a = Math.atan2(p.getY(i), p.getX(i)), k = Math.sin(Math.min(Math.PI, Math.max(0, a / 0.85))) ** 0.5 * 0.9 + 0.1, cx = Math.cos(a) * 0.34, cy = Math.sin(a) * 0.34;
    p.setXYZ(i, cx + (p.getX(i) - cx) * k, cy + (p.getY(i) - cy) * k, p.getZ(i) * k);
  }
  g.computeVertexNormals();
  return part(g, C.banana, 0, -0.18, 0);
}
export const bananaMat = new T.MeshLambertMaterial({ vertexColors: true, emissive: 0x7a5200 });

export function speaker(w = 1.7, h = 3, d = 1.3) {
  const p = [box(w, h, d, C.dark, 0, h / 2, 0), box(w * 0.94, 0.06, 0.04, C.red, 0, h - 0.12, d / 2)];
  const n = Math.max(1, Math.round(h / 1.5));
  for (let i = 0; i < n; i++) {
    const y = h / n * (i + 0.5), r = Math.min(w, h / n) * 0.38;
    p.push(cyl(r, r, 0.08, 18, 0x4b4650, 0, y, d / 2, Math.PI / 2), cyl(r * 0.8, r * 0.45, 0.06, 18, 0x2a262e, 0, y, d / 2 + 0.05, Math.PI / 2), part(new T.SphereGeometry(r * 0.3, 10, 6), C.steel, 0, y, d / 2 + 0.05));
  }
  return mesh(p);
}
export function trussParts(len, x, y, z, vertical = false, color = C.steel) {
  const p = [], s = 0.17, bar = (w, h, d, a, b, c, r = 0) => p.push(vertical ? box(h, w, d, color, x + b, y + a, z + c, 0, 0, -r) : box(w, h, d, color, x + a, y + b, z + c, 0, 0, r));
  for (const a of [-s, s]) for (const b of [-s, s]) bar(len, 0.07, 0.07, 0, a, b);
  const n = Math.round(len / 0.6);
  for (let i = 0; i < n; i++) bar(0.5, 0.04, 0.04, -len / 2 + (i + 0.5) * len / n, 0, s, i % 2 ? 0.7 : -0.7);
  return p;
}
export function tent(r = 6, h = 4) {
  const p = [], n = 16;
  for (let i = 0; i < n; i++) {
    const a = i / n * Math.PI * 2, da = Math.PI * 2 / n, col = i % 2 ? C.red : C.white;
    p.push(part(new T.CylinderGeometry(r, r, h, 1, 1, true, a, da), col, 0, h / 2, 0),
      part(new T.CylinderGeometry(r * 0.32, r * 1.1, h * 0.75, 1, 1, true, a, da), col, 0, h * 1.37, 0),
      part(new T.CylinderGeometry(0.05, r * 0.32, h * 0.65, 1, 1, true, a, da), col, 0, h * 2.05, 0));
  }
  p.push(cyl(0.05, 0.05, 2, 5, C.steel, 0, h * 2.6, 0), box(1.2, 0.6, 0.04, C.banana, 0.62, h * 2.6 + 0.65, 0), box(r * 0.5, h * 0.75, 0.3, 0x2a0d10, 0, h * 0.37, r * 0.98));
  return mesh(p);
}
export function cage(r, h, n, open = 0) {
  const p = [];
  for (let i = 0; i < n; i++) {
    const a = i / n * Math.PI * 2; if (Math.abs(a - Math.PI / 2) < open) continue;
    p.push(cyl(0.08, 0.08, h, 6, C.steel, Math.cos(a) * r, h / 2, Math.sin(a) * r));
  }
  for (const y of [h * 0.5, h]) p.push(part(new T.TorusGeometry(r, 0.12, 6, 48), 0xb0b5bb, 0, y, 0, Math.PI / 2));
  return p;
}
export function stage(name = 'AFFENKÄFIG') {
  const g = new T.Group();
  g.add(mesh([box(20, 1.6, 8, C.dark, 0, 0.8, 0), box(20, 0.14, 0.1, C.red, 0, 1.5, 4.05), ...trussParts(9, -9.6, 5.5, 3.5, true), ...trussParts(9, 9.6, 5.5, 3.5, true), ...trussParts(20, 0, 10, 3.5),
    box(5, 1.3, 1.4, C.red, 0, 2.2, 1.6), box(4.4, 0.2, 1.1, C.dark, 0, 2.95, 1.6), cyl(0.42, 0.42, 0.08, 18, C.steel, -1.2, 3.08, 1.6), cyl(0.42, 0.42, 0.08, 18, C.steel, 1.2, 3.08, 1.6)]));
  for (const x of [-7.6, 7.6]) { const s = speaker(3, 5.6, 1.8); s.position.set(x, 1.6, 2.4); g.add(s); }
  const led = [];
  for (let i = 0; i < 12; i++) for (let j = 0; j < 5; j++) led.push([i, j]);
  const im = new T.InstancedMesh(new T.PlaneGeometry(0.84, 0.84), new T.MeshBasicMaterial(), led.length), o = new T.Object3D(), c = new T.Color();
  led.forEach(([i, j], k) => { o.position.set(i - 5.5, j * 0.95 + 4, -1); o.updateMatrix(); im.setMatrixAt(k, o.matrix); im.setColorAt(k, c.set(C.red)); });
  g.add(im);
  const s = sign(name, { w: 8.5 }); s.position.set(0, 10, 3.95); g.add(s);
  const dj = makeApe(LOOKS[1]); dj.position.set(0, 1.6, 0.6); g.add(dj);
  const beams = [];
  for (let i = 0; i < 6; i++) { const b = beam(i % 2 ? C.red : C.banana); b.position.set(-8 + i * 3.2, 9.8, 3.4); g.add(b); beams.push(b); }
  g.userData.tick = () => {
    const b = music.beat, k = 1 - (b - Math.floor(b));
    dj.userData.dance(b);
    beams.forEach((m, i) => { m.rotation.set(0.95 + Math.sin(b * 0.4 + i) * 0.3, 0, Math.sin(b * 0.5 + i * 1.3) * 0.55); m.material.uniforms.a.value = 0.12 + k * 0.4; });
    led.forEach(([i, j], n) => {
      const lvl = (Math.sin(i * 1.7 + Math.floor(b * 2) * 2.3) * 0.5 + 0.5) * 4 * (0.5 + k * 0.7);
      im.setColorAt(n, c.set(j < lvl ? (j > 2 ? C.white : j > 1 ? C.banana : C.red) : 0x2a1015));
    });
    im.instanceColor.needsUpdate = true;
  };
  return g;
}

// ---------- Splitter ----------
export function shards(scene, max = 260) {
  const m = new T.InstancedMesh(new T.BoxGeometry(0.28, 0.28, 0.28), new T.MeshLambertMaterial(), max), o = new T.Object3D(), c = new T.Color();
  const p = Array.from({ length: max }, () => ({ life: 0, v: new T.Vector3(), x: new T.Vector3(), r: 0 }));
  let at = 0; o.scale.setScalar(0); o.updateMatrix();
  for (let i = 0; i < max; i++) { m.setMatrixAt(i, o.matrix); m.setColorAt(i, c); }
  m.frustumCulled = false; scene.add(m);
  return {
    burst(pos, colors, n = 16, force = 7) {
      for (let i = 0; i < n; i++) {
        const q = p[at]; q.life = rnd(0.7, 1.3); q.x.set(pos.x + rnd(-0.5, 0.5), pos.y + rnd(0.2, 1.6), pos.z + rnd(-0.5, 0.5));
        q.v.set(rnd(-1, 1) * force, rnd(0.5, 1.4) * force, rnd(-1, 1) * force); q.r = rnd(-9, 9); m.setColorAt(at, c.set(pick(colors))); at = (at + 1) % max;
      }
      m.instanceColor.needsUpdate = true;
    },
    update(dt) {
      p.forEach((q, i) => {
        if (q.life <= 0) return;
        q.life -= dt; q.v.y -= 22 * dt; q.x.addScaledVector(q.v, dt);
        if (q.x.y < 0.12) { q.x.y = 0.12; q.v.y *= -0.4; q.v.x *= 0.7; q.v.z *= 0.7; }
        o.position.copy(q.x); o.rotation.set(q.life * q.r, q.life * q.r * 0.7, 0); o.scale.setScalar(Math.max(0, Math.min(1, q.life * 2))); o.updateMatrix(); m.setMatrixAt(i, o.matrix);
      });
      m.instanceMatrix.needsUpdate = true;
    },
  };
}
