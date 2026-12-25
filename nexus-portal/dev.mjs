// Runs the portal on this PC only: node dev.mjs
// NEXUS_PORTAL_DATA: folder for tables and files (default: ./.daten, not in Git). NEXUS_SYNC_KEY: at least 24 characters.
import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { randomBytes } from 'node:crypto';
import { extname, join, normalize, sep } from 'node:path';
import { Readable } from 'node:stream';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('.', import.meta.url));
const port = Number(process.env.PORT ?? 4317);
process.env.NEXUS_PORTAL_DATA ??= join(root, '.daten');
process.env.NEXUS_PORTAL_LIVE_ASSETS = '1';
if (!process.env.NEXUS_SYNC_KEY) {
  process.env.NEXUS_SYNC_KEY = randomBytes(24).toString('base64url');
  console.log(`NEXUS_SYNC_KEY für diesen Lauf: ${process.env.NEXUS_SYNC_KEY}`);
}
const { handle } = await import('./server/app.mjs');

const TYPES = {
  '.css': 'text/css; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.svg': 'image/svg+xml', '.png': 'image/png',
  '.woff2': 'font/woff2', '.webmanifest': 'application/manifest+json', '.txt': 'text/plain; charset=utf-8',
};

async function staticFile(path) {
  const file = normalize(join(root, 'public', path));
  if (!file.startsWith(join(root, 'public') + sep) || !TYPES[extname(file)]) return null;
  const body = await readFile(file).catch(() => null);
  return body && { body, type: TYPES[extname(file)] };
}

const server = createServer(async (req, res) => {
  try {
    const url = new URL(req.url, `http://127.0.0.1:${port}`);
    const found = req.method === 'GET' && await staticFile(url.pathname);
    if (found) {
      res.writeHead(200, { 'content-type': found.type, 'cache-control': 'no-cache', 'x-content-type-options': 'nosniff' });
      return res.end(found.body);
    }
    const headers = new Headers();
    for (const [name, value] of Object.entries(req.headers)) if (!name.startsWith('x-forwarded')) headers.set(name, [value].flat().join(', '));
    const hasBody = !['GET', 'HEAD'].includes(req.method);
    const response = await handle(new Request(url, { method: req.method, headers, body: hasBody ? Readable.toWeb(req) : undefined, duplex: 'half' }));
    const out = Object.fromEntries(response.headers);
    if (response.headers.getSetCookie().length) out['set-cookie'] = response.headers.getSetCookie();
    res.writeHead(response.status, out);
    if (!response.body) return res.end();
    const body = Readable.fromWeb(response.body);
    // A video player breaks off requests all the time, that is no error.
    body.on('error', () => res.destroy());
    res.on('close', () => body.destroy());
    body.pipe(res);
  } catch (error) {
    console.error(error);
    if (!res.headersSent) res.writeHead(500);
    res.end();
  }
});
server.listen(port, '127.0.0.1', () => console.log(`Portal: http://127.0.0.1:${port}  Daten: ${process.env.NEXUS_PORTAL_DATA}`));
