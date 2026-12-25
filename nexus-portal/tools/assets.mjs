// Writes server/assets.json: name of every static file -> piece of its hash. "--check" only compares.
import { readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { hashOf } from '../server/assets.mjs';

const folder = new URL('../public/static/', import.meta.url);
const target = new URL('../server/assets.json', import.meta.url);
const list = {};
for (const name of readdirSync(folder).sort()) {
  const body = readFileSync(new URL(name, folder));
  // Git may check text files out with other line endings on Windows, Vercel gets them with LF.
  const text = /\.(css|js|svg|txt|webmanifest)$/.test(name);
  list[name] = hashOf(text ? body.toString('utf8').replaceAll('\r\n', '\n') : body);
}
const wanted = `${JSON.stringify(list, null, 2)}\n`;
const now = (() => { try { return readFileSync(target, 'utf8').replaceAll('\r\n', '\n'); } catch { return ''; } })();
if (process.argv.includes('--check')) {
  if (now !== wanted) { console.error('server/assets.json is out of date, run: npm run assets'); process.exit(1); }
} else {
  writeFileSync(target, wanted);
  console.log(`${Object.keys(list).length} files`);
}
