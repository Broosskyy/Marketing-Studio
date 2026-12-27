// Modelliert die Affen als weiche Distanzfelder und speichert fertige Netze: node tools/bake.mjs
import { writeFileSync } from 'fs';
const len = (x, y, z) => Math.sqrt(x * x + y * y + z * z), mix = (a, b, t) => a + (b - a) * t, cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const smin = (a, b, k) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * 0.25; };
const smax = (a, b, k) => -smin(-a, -b, k);
const ell = (p, c, r) => { const x = p[0] - c[0], y = p[1] - c[1], z = p[2] - c[2], a = len(x / r[0], y / r[1], z / r[2]), b = len(x / r[0] ** 2, y / r[1] ** 2, z / r[2] ** 2); return b < 1e-9 ? -Math.min(...r) : a * (a - 1) / b; };
const sph = (p, c, r) => len(p[0] - c[0], p[1] - c[1], p[2] - c[2]) - r;
const cap = (p, a, b, r, r2 = r) => { const bx = b[0] - a[0], by = b[1] - a[1], bz = b[2] - a[2], x = p[0] - a[0], y = p[1] - a[1], z = p[2] - a[2], h = cl((x * bx + y * by + z * bz) / (bx * bx + by * by + bz * bz)); return len(x - bx * h, y - by * h, z - bz * h) - mix(r, r2, h); };
const add = (a, b, s = 1) => [a[0] + b[0] * s, a[1] + b[1] * s, a[2] + b[2] * s];

// Figur ist spiegelsymmetrisch: gerechnet wird nur mit |x|
function ape(q, up, lo) {
  const p = [Math.abs(q[0]), q[1], q[2]];
  const S = [0.43, 1.5, -0.02], E = up ? [0.74, 1.86, 0.04] : [0.8, 1.15, 0], H = up ? [0.7, 2.32, 0.1] : [1.1, 0.82, 0.06];
  let f = ell(p, [0, 0.86, -0.03], [0.36, 0.3, 0.32]);
  f = smin(f, ell(p, [0, 1.06, 0.02], [0.41, 0.36, 0.35]), 0.15);
  f = smin(f, ell(p, [0, 1.4, -0.04], [0.5, 0.33, 0.36]), 0.18);
  f = smin(f, ell(p, [0.22, 1.56, -0.1], [0.3, 0.2, 0.26]), 0.15);
  f = smin(f, sph(p, S, 0.21), 0.14);
  f = smin(f, cap(p, S, E, 0.18, 0.13), 0.09);
  f = smin(f, cap(p, E, H, 0.145, 0.115), 0.08); f = smin(f, sph(p, add(E, add(H, E, -1), 0.4), 0.165), 0.08);
  f = smin(f, cap(p, [0.21, 0.78, 0], [0.27, 0.44, 0.05], 0.21, 0.15), 0.1);
  f = smin(f, cap(p, [0.27, 0.44, 0.05], [0.28, 0.16, 0], 0.15, 0.13), 0.08);
  let h = ell(p, [0, 2.1, -0.06], [0.4, 0.37, 0.4]);
  h = smin(h, ell(p, [0, 2.38, -0.12], [0.17, 0.15, 0.25]), 0.16);
  h = smin(h, ell(p, [0.27, 1.95, 0.05], [0.17, 0.2, 0.24]), 0.12);
  h = smin(h, cap(p, [0, 2.3, 0.3], [0.2, 2.25, 0.26], 0.075, 0.07), 0.08);
  h = smin(h, ell(p, [0.45, 2.1, -0.02], [0.15, 0.18, 0.08]), 0.05);
  f = smin(f, h, 0.12);
  // Haut: Gesicht, Brust, Haende, Fuesse
  let s = ell(p, [0, 1.95, 0.29], [0.29, 0.2, 0.25]);
  s = smin(s, ell(p, [0.13, 2.13, 0.235], [0.16, 0.14, 0.13]), 0.07);
  s = smin(s, ell(p, [0, 2.045, 0.47], [0.1, 0.062, 0.075]), 0.06);
  if (!lo) {
    s = smax(s, -sph(p, [0.046, 2.03, 0.55], 0.026), 0.02);
    const mx = p[0], my = 1.865 + mx * mx * 1.5; s = smax(s, -(len(0, p[1] - my, (p[2] - 0.51 + mx * mx * 1.6) * 0.5) - 0.017 + Math.max(0, mx - 0.19)), 0.025);
    s = smin(s, ell(p, [0, 1.79, 0.36], [0.14, 0.05, 0.11]), 0.05);
  }
  s = Math.min(s, ell(p, [0.465, 2.1, 0.035], [0.1, 0.125, 0.045]));
  let c = ell(p, [0.13, 1.42, 0.2], [0.24, 0.16, 0.135]); c = smin(c, ell(p, [0, 1.12, 0.19], [0.26, 0.28, 0.2]), 0.16); s = Math.min(s, c);
  const d = add(H, E, -1), l = len(...d), n = d.map(v => v / l), side = up ? [1, 0.1, 0] : [0.35, 0.3, 0.88];
  let hand = ell(p, add(H, n, 0.07), [0.125, 0.125, 0.115]);
  if (!lo) { for (let i = 0; i < 4; i++) { const b = add(add(H, n, 0.13), side, (i - 1.5) * 0.066), m = add(add(b, n, 0.1), [up ? 0 : -0.02, 0, up ? 0.03 : 0]), e = add(add(m, n, 0.055), up ? [0, 0, 0.05] : [-0.055, -0.02, 0]); hand = smin(hand, Math.min(cap(p, b, m, 0.042), cap(p, m, e, 0.04, 0.034)), 0.035); } hand = smin(hand, cap(p, add(H, n, 0.05), add(add(H, n, 0.12), up ? [-0.15, 0, 0.05] : [-0.03, 0.02, 0.17]), 0.046, 0.038), 0.04); }
  s = Math.min(s, hand);
  let ft = ell(p, [0.29, 0.085, 0.1], [0.135, 0.095, 0.23]);
  if (!lo) for (let i = 0; i < 4; i++) ft = smin(ft, sph(p, [0.2 + i * 0.062, 0.06, 0.315 - i * 0.018], 0.05), 0.03);
  s = Math.min(s, smax(ft, -p[1], 0.03));
  // Kind: 0 Fell, 1 Haut, 2 Shirt (Publikum)
  const skin = cl((f - s) / 0.06 + 0.5), shirt = lo && p[1] > 0.72 && p[1] < 1.7 && p[0] < 0.6 ? 1 : 0;
  return [smin(f, s, 0.035), shirt ? 0 : skin, shirt];
}

// Buehnenkopf: bruellender Gorilla, im Maul steht der DJ. Einheit = Meter.
function king(q) {
  const p = [Math.abs(q[0]), q[1], q[2]];
  let f = ell(p, [0, 9, -2.2], [4.9, 4.6, 4.4]);
  f = smin(f, ell(p, [0, 13, -2.8], [1.7, 2.3, 3.4]), 1.8);
  f = smin(f, ell(p, [3.6, 6, -1.6], [2.3, 3.6, 3]), 1.4);
  f = smin(f, cap(p, [0, 10.6, 2], [3.3, 11, 0.9], 1, 0.85), 0.9);
  f = smin(f, ell(p, [2.7, 7.8, 1.2], [1.5, 1.2, 1.3]), 0.7);
  f = smax(f, -ell(p, [1.75, 9.35, 2.75], [1.25, 0.72, 1.3]), 0.35);
  f = smin(f, ell(p, [0, 7.6, 1.7], [2.6, 1.7, 2]), 0.9);
  f = smin(f, ell(p, [0, 8.15, 3.2], [1.45, 0.85, 0.9]), 0.5);
  f = smin(f, ell(p, [0.85, 8, 3.15], [0.7, 0.62, 0.7]), 0.3);
  f = smax(f, -ell(p, [0.62, 7.85, 3.9], [0.36, 0.32, 0.6]), 0.2);
  f = smin(f, cap(p, [0, 6.65, 3], [2.5, 5.9, 1.6], 0.62, 0.6), 0.5);
  f = smin(f, cap(p, [2.5, 5.9, 1.6], [3, 2.6, 1.3], 0.62, 0.7), 0.5);
  f = smin(f, ell(p, [0, 0.9, 1.4], [3.7, 1.5, 2.9]), 0.7);
  f = smax(f, -ell(p, [0, 3.9, 2.4], [2.65, 2.35, 4.2]), 0.4);
  for (const [y, z, a] of [[10.2, 2.6, 0.13], [6.9, 3.4, 0.1]]) f += Math.sin(p[0] * 5 + p[1] * 3) * 0.02 * a;
  // Falten und Fellrillen
  const fur = cl((p[2] < 0.8 ? 0.8 - p[2] : 0) * 0.6) ; f += fur * 0.16 * Math.sin(p[1] * 2.6 + Math.atan2(p[0], 3) * 9 + Math.sin(p[2] * 2) * 1.4) * cl(p[1] / 4);
  const ear = smax(ell(p, [5.3, 8.6, -2.2], [1, 1.7, 0.7]), -ell(p, [5.6, 8.6, -1.4], [0.6, 1.2, 0.7]), 0.2); f = smin(f, ear, 0.3);
  let t = 9; for (let i = 0; i < 4; i++) { t = Math.min(t, ell(p, [0.38 + i * 0.68, 5.95 - i * 0.16, 3.05 - i * 0.28], i === 2 ? [0.4, 1.35, 0.4] : [0.34, 0.52, 0.3]), ell(p, [0.38 + i * 0.68, 2.25 + i * 0.12, 3.5 - i * 0.35], i === 2 ? [0.36, 1.05, 0.36] : [0.33, 0.42, 0.3])); }
  t = smax(t, -(p[2] + 1), 0.1);
  return [Math.min(f, t), t < f ? 1 : 0, 0];
}

function mesh(fn, lo, hi, st, aoR) { // Surface Nets, danach Punkte exakt auf die Flaeche ziehen
  const n = lo.map((a, i) => Math.ceil((hi[i] - a) / st) + 1), [X, Y, Z] = n, v = new Float32Array(X * Y * Z), id = (x, y, z) => x + X * (y + Y * z), at = (x, y, z) => [lo[0] + x * st, lo[1] + y * st, lo[2] + z * st];
  for (let z = 0; z < Z; z++) for (let y = 0; y < Y; y++) for (let x = 0; x < X; x++) v[id(x, y, z)] = fn(at(x, y, z))[0];
  const map = new Int32Array(X * Y * Z).fill(-1), P = [], I = [];
  for (let z = 0; z < Z - 1; z++) for (let y = 0; y < Y - 1; y++) for (let x = 0; x < X - 1; x++) {
    let c = 0, sx = 0, sy = 0, sz = 0; const g = (a, b, d) => v[id(x + a, y + b, z + d)];
    for (let a = 0; a < 2; a++) for (let b = 0; b < 2; b++) for (const [A, B] of [[[0, a, b], [1, a, b]], [[a, 0, b], [a, 1, b]], [[a, b, 0], [a, b, 1]]]) { const u = g(...A), w = g(...B); if (u < 0 !== w < 0) { const t = u / (u - w); c++; sx += mix(A[0], B[0], t); sy += mix(A[1], B[1], t); sz += mix(A[2], B[2], t); } }
    if (c) { map[id(x, y, z)] = P.length; P.push(at(x + sx / c, y + sy / c, z + sz / c)); }
  }
  for (let z = 1; z < Z - 1; z++) for (let y = 1; y < Y - 1; y++) for (let x = 1; x < X - 1; x++) {
    const a = v[id(x, y, z)] < 0; const q = (A, B, C, D, fl) => { if ([A, B, C, D].some(i => i < 0)) return; fl ? I.push(A, B, C, A, C, D) : I.push(A, C, B, A, D, C); };
    if (a !== v[id(x + 1, y, z)] < 0) q(map[id(x, y - 1, z - 1)], map[id(x, y, z - 1)], map[id(x, y, z)], map[id(x, y - 1, z)], a);
    if (a !== v[id(x, y + 1, z)] < 0) q(map[id(x - 1, y, z - 1)], map[id(x - 1, y, z)], map[id(x, y, z)], map[id(x, y, z - 1)], a);
    if (a !== v[id(x, y, z + 1)] < 0) q(map[id(x - 1, y - 1, z)], map[id(x, y - 1, z)], map[id(x, y, z)], map[id(x - 1, y, z)], a);
  }
  const e = st * 0.12, N = [], K = [], grad = p => { const g = [0, 1, 2].map(i => { const a = [...p], b = [...p]; a[i] += e; b[i] -= e; return fn(a)[0] - fn(b)[0]; }), l = len(...g) || 1; return [g.map(x => x / l), l / (2 * e)]; };
  P.forEach((p, i) => {
    for (let k = 0; k < 3; k++) { const [g, m] = grad(p), d = cl(fn(p)[0] / Math.max(0.5, m), -st * 0.4, st * 0.4); for (let j = 0; j < 3; j++) p[j] -= g[j] * d; }
    const [g] = grad(p); N.push(g); let ao = 0; for (let k = 1; k <= 5; k++) { const d = aoR * k / 5; ao += Math.max(0, d - fn(add(p, g, d))[0]) / d / 5; }
    const r = fn(p); K.push([r[1], cl(1 - ao * 1.15), r[2]]);
  });
  return { P, N, K, I };
}
function pack({ P, N, K, I }) {
  const m = Math.max(...P.flat().map(Math.abs)), n = P.length, wide = n > 65535, buf = Buffer.alloc(n * 12 + I.length * (wide ? 4 : 2)); let o = 0;
  P.forEach(p => p.forEach(x => { buf.writeInt16LE(Math.round(x / m * 32767), o); o += 2; })); N.forEach(p => p.forEach(x => { buf.writeInt8(Math.round(x * 127), o++); })); K.forEach(p => p.forEach(x => { buf.writeUInt8(Math.round(x * 255), o++); })); I.forEach(i => { buf.writeUInt16LE(i, o); o += 2; });
  return { n, m, i: I.length, d: buf.toString('base64') };
}
const out = { ape: mesh(p => ape(p, false, false), [-1.5, -0.1, -0.65], [1.5, 2.7, 0.8], 0.036, 0.22), mini: mesh(p => ape(p, false, false), [-1.5, -0.1, -0.65], [1.5, 2.7, 0.8], 0.08, 0.25), fan: mesh(p => ape(p, true, true), [-1.2, -0.2, -0.75], [1.2, 2.8, 0.9], 0.155, 0.35), king: mesh(king, [-7, -1.2, -7.2], [7, 16, 5], 0.24, 1.6) };
for (const k in out) { console.log(k, out[k].P.length, 'Punkte', out[k].I.length / 3, 'Dreiecke'); out[k] = pack(out[k]); }
writeFileSync(new URL('../src/models.js', import.meta.url), '// Erzeugt von tools/bake.mjs, nicht von Hand aendern\nexport default ' + JSON.stringify(out) + ';\n');
