// Gemeinsamer Speicher aller Threads: Ort und Zustand je Spieler. Wer einen Platz (slot) hat, steht hier, alle Threads lesen mit.
export const BOX = { x: [-5400, 2100], z: [-6900, 1450], y: [-60, 1500] };
export const FIRST = ['Wilder', 'Goldener', 'Lauter', 'Schneller', 'Frecher', 'Dicker', 'Tanzender', 'Rasender', 'Kosmischer', 'Mutiger', 'Flinker', 'Starker', 'Cooler', 'Nasser', 'Heller', 'Listiger'];
export const LAST = ['Gorilla', 'Schimpanse', 'Pavian', 'Kapuziner', 'Orang-Utan', 'Makake', 'Gibbon', 'Brüllaffe', 'Mandrill', 'Bonobo', 'Lemur', 'Tamarin', 'Langur', 'Nasenaffe', 'Totenkopfaffe', 'Husarenaffe'];
export const SICHT = 420, MEISTE = 64, NAH = 16, TAKT = 100;      // m, Mitspieler je Bild, davon jedes Mal, ms
export function speicher(n) { return { n, pos: new SharedArrayBuffer(n * 20), zahl: new SharedArrayBuffer(n * 12), klein: new SharedArrayBuffer(n * 8), look: new SharedArrayBuffer(n * 16) }; }
export function sicht(s) { return { n: s.n, P: new Float32Array(s.pos), I: new Int32Array(s.zahl), B: new Int8Array(s.klein), L: new Uint8Array(s.look) }; }
// P: x y z Richtung Tempo | I: Nummer (0 = frei), Raum, Name | B: da, Auto, Tanz, Waffe, Schalter, Neigung*80, draussen
export const nameVon = i => `${FIRST[i & 15]} ${LAST[(i >> 4) & 15]}${i >> 8 ? ' ' + (i >> 8) : ''}`;
// Raster ueber alle Spieler: verkettete Listen je Zelle von 12 m
const Z = 12, NX = Math.ceil((BOX.x[1] - BOX.x[0]) / Z), NZ = Math.ceil((BOX.z[1] - BOX.z[0]) / Z), kopf = new Int32Array(NX * NZ); let naechster = new Int32Array(0);
const kl = (v, hi) => v < 0 ? 0 : v > hi ? hi : v;
export function raster({ n, P, I, B }) {
  if (naechster.length < n) naechster = new Int32Array(n);
  kopf.fill(-1);
  for (let i = 0; i < n; i++) if (I[i * 3] && B[i * 8]) { const c = kl((P[i * 5 + 2] - BOX.z[0]) / Z | 0, NZ - 1) * NX + kl((P[i * 5] - BOX.x[0]) / Z | 0, NX - 1); naechster[i] = kopf[c]; kopf[c] = i; }
}
// Die naechsten hoechstens k Spieler im selben Raum. Sucht ringweise nach aussen und hoert auf, sobald sicher keiner naeher liegt.
const D = new Float64Array(8192), W = new Int32Array(8192), R = new Int32Array(8192);
export function naechste({ P, I }, x, z, raum, selbst, k, weit) {
  const cx = kl((x - BOX.x[0]) / Z | 0, NX - 1), cz = kl((z - BOX.z[0]) / Z | 0, NZ - 1), rm = Math.ceil(weit / Z), w2 = weit * weit; let m = 0;
  for (let r = 0; r <= rm; r++) {
    for (let q = Math.max(0, cz - r); q <= Math.min(NZ - 1, cz + r); q++) {
      const rand = q === cz - r || q === cz + r;
      for (let p = cx - r; p <= cx + r; p += rand || !r ? 1 : 2 * r) { if (p < 0 || p >= NX) continue;
        for (let i = kopf[q * NX + p]; i >= 0 && m < 8192; i = naechster[i]) { if (i === selbst || I[i * 3 + 1] !== raum) continue; const a = P[i * 5] - x, b = P[i * 5 + 2] - z, d = a * a + b * b; if (d < w2) { W[m] = i; D[m++] = d; } } }
    }
    if (m >= k) { const s = r * Z; let c = 0; for (let i = 0; i < m; i++) if (D[i] <= s * s) c++; if (c >= k) break; }
  }
  for (let i = 0; i < m; i++) R[i] = i;
  // k kleinste nach vorn (Quickselect), dann nur diese sortieren
  let lo = 0, hi = m - 1; while (m > k && lo < hi) { const t = D[R[(lo + hi) >> 1]]; let a = lo, b = hi; while (a <= b) { while (D[R[a]] < t) a++; while (D[R[b]] > t) b--; if (a <= b) { const h = R[a]; R[a++] = R[b]; R[b--] = h; } } if (k - 1 <= b) hi = b; else if (k - 1 >= a) lo = a; else break; }
  const aus = R.subarray(0, Math.min(m, k)).sort((a, b) => D[a] - D[b]); return Array.from(aus, i => W[i]);
}
