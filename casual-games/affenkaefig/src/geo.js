// Amtliche Geodaten (c) GeoBasis-DE / LVermGeoRP, dl-de/by-2-0, bearbeitet. Erzeugt von tools/bake-geo.py
const inflate = async s => new Uint8Array(await new Response(new Blob([Uint8Array.from(atob(s), c => c.charCodeAt(0))]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer());
export const GEO = { ready: false };
let job; const subs = [];
export function loadGeo(onPart) {
  if (onPart) subs.push(onPart);
  return job ||= (async () => {
    let n = 0; const tick = p => p.then(v => { n++; subs.forEach(f => f(n / 5)); return v; }), js = f => tick(fetch(`geo/${f}.json`).then(r => { if (!r.ok) throw Error(f); return r.json(); }));
    const img = new Image(); img.src = 'geo/karte.webp'; const [H, B, T, K] = await Promise.all([js('hoehe'), js('haus'), js('baum'), js('kacheln'), tick(img.decode())]);
    { const b = await inflate(H.d), N = H.w * H.h, q = new Int32Array(N), f = new Float32Array(N); for (let i = 0; i < N; i++) { const v = b[i] | b[N + i] << 8, d = v >> 1 ^ -(v & 1), x = i % H.w, y = i >= H.w; q[i] = d + (x ? q[i - 1] : 0) + (y ? q[i - H.w] : 0) - (x && y ? q[i - H.w - 1] : 0); f[i] = q[i] / 10; } Object.assign(GEO, { H: f, w: H.w, hh: H.h, x0: H.x, z0: H.z, s: H.s }); }
    { const b = await inflate(B.d), v = new DataView(b.buffer), L = []; let o = 0; for (let k = 0; k < B.n; k++) { const x = v.getInt16(o, true) / 4, z = v.getInt16(o + 2, true) / 4, t = b[o + 4], c = [b[o + 5], b[o + 6], b[o + 7]], nv = b[o + 8], np = b[o + 9]; o += 10; const V = []; for (let i = 0; i < nv; i++, o += 6) V.push([v.getInt16(o, true) / 10, v.getInt16(o + 4, true) / 10, v.getInt16(o + 2, true) / 10]); const P = []; for (let i = 0; i < np; i++) { const h = b[o++], kd = h >> 6; let n = h & 63; if (n === 63) n = b[o++]; P.push([kd, Array.from(b.subarray(o, o + n))]); o += n; } L.push({ x, z, t, c, V, P }); } GEO.haus = L; }
    { const b = await inflate(T.d), nx = 29, nz = 32, cnt = new Uint16Array(b.buffer.slice(0, nx * nz * 2)), n = T.n, a = nx * nz * 2, f = i => b.subarray(a + n * i, a + n * (i + 1)); const start = new Uint32Array(nx * nz + 1); for (let i = 0; i < nx * nz; i++) start[i + 1] = start[i] + cnt[i]; GEO.trees = { start, nz, x: f(0), z: f(1), h: f(2), c: f(3), t: f(4) }; }
    GEO.tiles = new Set(K.k); GEO.karte = img; GEO.ready = true; return GEO;
  })();
}
// Gelaendehoehe, gleiche Dreiecke wie das gezeichnete Netz
export function groundH(x, z) {
  const G = GEO; if (!G.H) return 0; const fx = Math.max(0, Math.min(G.w - 1.001, (x - G.x0) / G.s)), fz = Math.max(0, Math.min(G.hh - 1.001, (z - G.z0) / G.s)), i = fx | 0, j = fz | 0, u = fx - i, v = fz - j, k = j * G.w + i, b = G.H[k + 1], c = G.H[k + G.w];
  if (u + v < 1) { const a = G.H[k]; return a + (b - a) * u + (c - a) * v; } const d = G.H[k + G.w + 1]; return d + (c - d) * (1 - u) + (b - d) * (1 - v);
}
// Ruhige Flughoehe: hoch oben zaehlt nicht mehr jede Bodenwelle
const wide = (x, z) => { let s = 0; for (let i = 0; i < 8; i++) s += groundH(x + Math.sin(i * 0.785) * 130, z + Math.cos(i * 0.785) * 130); return s / 8; };
export function alt(x, z, y = 0) { const h = groundH(x, z); if (y <= 0) return h; const k = Math.min(1, y / 40); return Math.max(h + y * 0.35, h + (wide(x, z) - h) * k + y); }
