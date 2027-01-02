// Ortsmeldungen lesen und schreiben, Aufbau wie in server/leitung.mjs
export function ortBytes(p) { const b = Buffer.alloc(22); b[0] = 1; b.writeFloatLE(p[0], 1); b.writeFloatLE(p[1], 5); b.writeFloatLE(p[2], 9); b.writeInt16LE(p[3] * 10000, 13); b.writeInt16LE(p[4] * 100, 15); for (let i = 0; i < 4; i++) b.writeInt8(p[5 + i], 17 + i); b.writeInt8(Math.round(p[9] * 80), 21); return b; }
export function lies(d, bin) {
  if (!bin) return JSON.parse(d);
  if (d[0] === 3) { const felder = []; for (let i = 5; i < d.length; i += 3) felder.push([d[i], d[i + 1], d[i + 2]]); return { t: 'karte', n: d.readUInt32LE(1), felder }; }
  const x = d.readFloatLE(1), y = d.readFloatLE(5), z = d.readFloatLE(9), p = []; for (let i = 13; i < d.length; i += 20) p.push([d.readUInt32LE(i), x + d.readInt16LE(i + 4) / 64, y + d.readInt16LE(i + 6) / 20, z + d.readInt16LE(i + 8) / 64, d.readInt16LE(i + 10) / 5000, d.readInt16LE(i + 12) / 100, ...[14, 15, 16, 17].map(q => d.readInt8(i + q)), d.readInt8(i + 18) / 80, d.readInt8(i + 19)]);
  return { t: 's', p };
}
