// Packs a TrueType font as WOFF2 without changing a glyph: node tools/woff2.mjs in.ttf out.woff2
// Uses the "null transform" of the format, so tables go into one Brotli stream as they are.
import { readFileSync, writeFileSync } from 'node:fs';
import { brotliCompressSync, constants } from 'node:zlib';

const KNOWN = ['cmap', 'head', 'hhea', 'hmtx', 'maxp', 'name', 'OS/2', 'post', 'cvt ', 'fpgm', 'glyf', 'loca', 'prep', 'CFF ',
  'VORG', 'EBDT', 'EBLC', 'gasp', 'hdmx', 'kern', 'LTSH', 'PCLT', 'VDMX', 'vhea', 'vmtx', 'BASE', 'GDEF', 'GPOS', 'GSUB'];

const base128 = (n) => {
  const out = [n & 127];
  while ((n >>>= 7)) out.unshift((n & 127) | 128);
  return out;
};

const [input, output] = process.argv.slice(2);
const font = readFileSync(input);
const tables = Array.from({ length: font.readUInt16BE(4) }, (_, i) => {
  const at = 12 + i * 16;
  const offset = font.readUInt32BE(at + 8);
  return { tag: font.toString('latin1', at, at + 4), body: font.subarray(offset, offset + font.readUInt32BE(at + 12)) };
}).filter((t) => t.tag !== 'DSIG');
// loca has to follow glyf.
tables.sort((a, b) => (a.tag < b.tag ? -1 : 1));
const loca = tables.splice(tables.findIndex((t) => t.tag === 'loca'), 1);
tables.splice(tables.findIndex((t) => t.tag === 'glyf') + 1, 0, ...loca);

const directory = Buffer.from(tables.flatMap(({ tag, body }) => {
  const index = KNOWN.indexOf(tag);
  const transform = tag === 'glyf' || tag === 'loca' ? 3 << 6 : 0;
  return [transform | (index < 0 ? 63 : index), ...(index < 0 ? Buffer.from(tag, 'latin1') : []), ...base128(body.length)];
}));
const stream = brotliCompressSync(Buffer.concat(tables.map((t) => t.body)), {
  params: { [constants.BROTLI_PARAM_QUALITY]: 11, [constants.BROTLI_PARAM_MODE]: constants.BROTLI_MODE_FONT, [constants.BROTLI_PARAM_LGWIN]: 22 },
});
const header = Buffer.alloc(48);
const length = Math.ceil((48 + directory.length + stream.length) / 4) * 4;
header.write('wOF2', 0, 'latin1');
font.copy(header, 4, 0, 4);
header.writeUInt32BE(length, 8);
header.writeUInt16BE(tables.length, 12);
header.writeUInt32BE(12 + 16 * tables.length + tables.reduce((n, t) => n + Math.ceil(t.body.length / 4) * 4, 0), 16);
header.writeUInt32BE(stream.length, 20);
header.writeUInt16BE(1, 24);
const out = Buffer.alloc(length);
Buffer.concat([header, directory, stream]).copy(out);
writeFileSync(output, out);
console.log(`${output}: ${font.length} -> ${length} bytes`);
