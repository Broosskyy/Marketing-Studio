// Writes public/static/portal.css from tools/portal.css plus the edges, materials and ratio classes that are easier to
// calculate than to type.
import { readFileSync, writeFileSync } from 'node:fs';

const svg = (w, h, inner) => `url("data:image/svg+xml,${encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${inner}</svg>`)
  .replaceAll('%20', ' ').replaceAll('%3D', '=').replaceAll('%3A', ':').replaceAll('%2F', '/').replaceAll('%22', "'").replaceAll('%2C', ',')}")`;
const cut = (w, d) => svg(w, 16, `<path d="${d}"/>`);
const line = (w, h, d, width = 1) => svg(w, h, `<path d="${d}" fill="none" stroke="#141d33" stroke-opacity=".13" stroke-width="${width}"/>`);

// colour, edge (tile width, shape hanging down from y 0), material (pattern on the plate)
const WORLDS = {
  // a gate: arches with light between them
  vorschau: ['#8f9ce0', [56, 'M0 0h56v5h-8a20 9 0 0 1-40 0H0z'], line(56, 28, 'M8 28a20 20 0 0 1 40 0M16 28a12 12 0 0 1 24 0')],
  // heads of all kinds: round, square, pointed
  figuren: ['#d9825b', [96, 'M0 0h96v6H88a8 8 0 0 1-16 0H60v8H46V6H34l-8 9-8-9H0z'], line(12, 12, 'M0 3h6M6 9h6M3 6v6M9 0v6')],
  welten: ['#93b262', [120, 'M0 0h120v5c-14 0-16 8-30 8S70 4 54 4 32 11 20 11 8 5 0 5z'], line(120, 40, 'M0 10c20 0 20 9 40 9s20-9 40-9 20 9 40 9M0 30c20 0 20 9 40 9s20-9 40-9 20 9 40 9')],
  piloten: ['#9db4c9', [32, 'M0 0h32v6h-6l-4 8H10L6 6H0z'], line(24, 24, 'M.5 0v24M0 .5h24')],
  einstiege: ['#dfb155', [40, 'M0 0h40v14h-6a14 11 0 0 0-28 0H0z'], line(90, 36, 'M0 .5h90M0 12.500h90M0 24.500h90M20 0v12M66 12v12M40 24v12')],
  waffen: ['#b9bfc6', [28, 'M0 0h28v3L0 15z'], line(8, 8, 'M-2 6 6-2M2 10 10 2')],
  ausruestung: ['#c89c6d', [30, 'M0 0h30v5h-3v5a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4V5H0z'], line(20, 14, 'M2 7h9', 2)],
  medien: ['#bfa0bd', [90, 'M0 0h90v7l-7 4-6-3-9 6-8-7-7 3-6-5-9 8-8-4-7 3-8-5-7 4-8-4z'], svg(14, 14, '<g fill="#141d33" fill-opacity=".13"><circle cx="3" cy="3" r="1.200"/><circle cx="10" cy="10" r="1.200"/></g>')],
  vergleiche: ['#6fb3aa', [64, 'M0 0h64v5H32v9H0z'], line(64, 8, 'M0 4.500h32')],
  faehigkeiten: ['#e6907f', [48, 'M0 0h48v7c-6 0-6 7-12 7s-6-7-12-7-6 7-12 7S6 7 0 7z'], line(60, 60, 'M30 30m-8 0a8 8 0 1 0 16 0a8 8 0 1 0-16 0M30 30m-20 0a20 20 0 1 0 40 0a20 20 0 1 0-40 0')],
  qualitaet: ['#86bba6', [50, 'M0 0h50v5h-4v9h-2V5h-8v4h-2V5h-8v4h-2V5h-8v4h-2V5h-8v4H4V5H0z'], line(10, 10, 'M.5 0v10M0 .5h10', 0.7)],
  dokumente: ['#e6dabf', [16, 'M0 0h16v12h-4a4 4 0 0 0-8 0H0z'], line(20, 14, 'M0 .5h20')],
  builds: ['#d2b27f', [40, 'M0 0h40v6H30v8H10V6H0z'], line(40, 24, 'M0 .5h40M0 12.500h40M10 0v12M30 12v12')],
};

let out = readFileSync(new URL('./portal.css', import.meta.url), 'utf8').replaceAll('\r\n', '\n');
out += '\n/* one block per section, written by tools/stil.mjs */\n';
out += Array.from({ length: 13 }, (_, i) => `.z${i + 1}{z-index:${i + 1}}`).join('') + '\n';
for (const [name, [colour, [width, shape], stuff]] of Object.entries(WORLDS)) {
  out += `[data-welt="${name}"]{--farbe:${colour};--kante:${cut(width, shape)};--kante-b:${width}px;--stoff:${stuff}}\n`;
}
out += '\n/* ratio of a picture in steps of 0.05 */\n';
for (let r = 40; r <= 300; r += 5) out += `.r${r}{--r:${r / 100}}\n`;
writeFileSync(new URL('../public/static/portal.css', import.meta.url), out.replaceAll(/(\d\.\d*?[1-9])0+(?!\d)/g, "$1"));
console.log(`portal.css: ${out.length} bytes`);
export { WORLDS };
