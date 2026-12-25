// Looks at a running portal from outside, without any login: what is closed, what is open, what a review link gives away.
//   node tools/aussen.mjs https://<portal> [https://<portal>/s/<token>] [https://<project>.supabase.co]
// Reads only. Exit code 1 if anything is wrong.
import { ROUTES } from '../server/routes.mjs';

const [portal, pack, base] = process.argv.slice(2).map((a) => a.replace(/\/+$/, ''));
if (!portal) { console.error('Adresse des Portals fehlt.'); process.exit(2); }
let bad = 0;
const check = (name, ok, more = '') => { if (!ok) bad += 1; console.log(`${ok ? 'ja  ' : 'NEIN'}  ${name}${more ? `   (${more})` : ''}`); };
const get = (url, init = {}) => fetch(url, { redirect: 'manual', ...init, headers: { 'user-agent': 'nexus-aussen/1', ...init.headers } });

// 1. every private address of the portal, taken from the list the portal itself works with
const sample = { id: 'gibt-es-nicht', token: 'A'.repeat(22), code: 'B'.repeat(32), what: 'usage', item: 'x', role: 'thumb' };
const fill = (path) => path.replace(/:([a-z]+)/g, (_, name) => sample[name]);
const closed = ROUTES.filter((r) => !r.open);
const answers = await Promise.all(closed.map(async (r) => {
  const response = await get(portal + fill(r.path), { method: r.method });
  const text = await response.text();
  const to = response.headers.get('location') ?? '';
  const ok = r.method === 'GET' ? [302, 303, 307].includes(response.status) && new URL(to, portal).pathname === '/anmelden' && text.length < 300 : response.status === 401;
  return { r, ok, status: response.status };
}));
const wrong = answers.filter((a) => !a.ok);
check(`${closed.length} geschützte Adressen verlangen eine Anmeldung`, !wrong.length, wrong.map((a) => `${a.r.method} ${a.r.path}: ${a.status}`).join(', '));
const unknown = await get(`${portal}/gibt-es-nicht`);
check('eine unbekannte Adresse verrät nichts', [302, 303, 307].includes(unknown.status), unknown.status);

// 2. the entrance of the tool
const doors = ROUTES.filter((r) => r.token);
const words = ['plan', 'commit', 'board', 'feedback', 'answer', 'pair', 'run', 'usage', 'remove'];
const tool = await Promise.all(doors.flatMap((r) => words.flatMap((w) => [{}, { authorization: `Bearer ${'x'.repeat(40)}` }].map((headers) =>
  get(`${portal}/api/sync/${w}`, { method: r.method, headers, body: r.method === 'POST' ? '{}' : undefined }).then((a) => a.status)))));
check(`${tool.length} Anfragen an die Synchronisierung ohne richtigen Schlüssel werden abgelehnt`, tool.every((s) => s === 401), [...new Set(tool)].join(', '));

// 3. headers of the open pages
const login = await get(`${portal}/anmelden`);
const page = await login.text();
const csp = login.headers.get('content-security-policy') ?? '';
check('die Anmeldeseite ist da', login.status === 200 && page.includes('Nexus'), login.status);
check('keine Suchmaschine nimmt sie auf', (login.headers.get('x-robots-tag') ?? '').includes('noindex'));
check('fremde Skripte sind gesperrt', /script-src [^;]*'nonce-/.test(csp) && !/script-src[^;]*unsafe-inline/.test(csp));
const invented = await get(`${portal}/s/${'A'.repeat(22)}`);
check('ein erfundener Paketlink gibt nichts her', invented.status === 404, invented.status);
for (const path of ['/server/app.mjs', '/.env', '/vercel.json', '/sync/freigabe.json', '/package.json']) {
  const { status } = await get(portal + path);
  check(`${path} ist nicht erreichbar`, status !== 200, status);
}

// 4. a review link: everything on it works without login, nothing else hangs on it
if (pack) {
  const [full, plain, md, data] = await Promise.all(['', '/einfach', '.md', '.json'].map((x) => get(pack + x)));
  const [fullText, plainText, mdText, dataText] = await Promise.all([full, plain, md, data].map((a) => a.text()));
  check('Paketseite, schlichte Seite, Text und Daten sind ohne Anmeldung lesbar', [full, plain, md, data].every((a) => a.status === 200), [full, plain, md, data].map((a) => a.status).join(', '));
  const files = [...new Set([fullText, plainText, mdText, dataText].flatMap((t) => t.match(/https?:\/\/[^\s"'<>()\\]+\/datei\/[^\s"'<>()\\]+/g) ?? []))];
  let bytes = 0;
  const results = [];
  for (let i = 0; i < files.length; i += 4) {
    results.push(...await Promise.all(files.slice(i, i + 4).map(async (f) => {
      const a = await fetch(f, { headers: { 'user-agent': 'nexus-aussen/1' } });
      const size = (await a.arrayBuffer()).byteLength; bytes += size;
      return { f, ok: a.status === 200 && size > 0, type: a.headers.get('content-type') ?? '?' };
    })));
  }
  const kinds = results.reduce((all, r) => ({ ...all, [r.type]: (all[r.type] ?? 0) + 1 }), {});
  check(`${files.length} Dateien des Pakets laden ohne Anmeldung`, files.length > 0 && results.every((r) => r.ok), `${Object.entries(kinds).map(([k, n]) => `${n}x ${k}`).join(', ')}, ${(bytes / 1e6).toFixed(1)} MB`);
  const film = results.find((r) => r.type.startsWith('video/'));
  if (film) {
    const part = await fetch(film.f, { headers: { range: 'bytes=0-1023' } });
    check('Videos lassen sich stückweise laden (Springen im Film)', part.status === 206 && (await part.arrayBuffer()).byteLength === 1024, part.status);
  }
  const foreign = [...new Set((fullText + plainText).match(/(?:href|src)="\/[^"]*"/g) ?? [])].filter((x) => !/"\/(static\/|s\/)/.test(x));
  check('das Paket verweist auf keine geschützte Seite', !foreign.length, foreign.slice(0, 5).join(' '));
  check('im Paket steht kein Pfad des PCs', ![fullText, plainText, mdText, dataText].some((t) => /[A-Za-z]:[\\/]{1,2}(Users|Nexus)/.test(t)));
}

// 5. the database behind it
if (base) {
  const at = async (path, init) => (await get(base + path, init)).status;
  const door = await at('/functions/v1/nexus-gateway', { method: 'POST', body: '{"op":"usage"}' });
  check('der Datenbankzugang ist ohne Schlüssel zu', door === 401, door);
  const table = await at('/rest/v1/np_items?select=id&limit=1');
  check('die Tabellen sind von außen nicht lesbar', [401, 403, 404].includes(table), table);
  const file = await at('/storage/v1/object/public/nexus-media/0000000000000000/thumb.webp');
  check('der Dateispeicher ist nicht öffentlich', [400, 401, 403, 404].includes(file), file);
}
console.log(bad ? `\n${bad} Punkte sind nicht in Ordnung.` : '\nAlles in Ordnung.');
process.exit(bad ? 1 : 0);
