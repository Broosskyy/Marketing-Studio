// Runs the portal on this PC only: node dev.mjs. For the phone at home: heimnetz.mjs, it starts this file with NEXUS_PORTAL_HEIM.
// NEXUS_PORTAL_DATA: folder for tables and files (default: ./.daten, not in Git). NEXUS_SYNC_KEY: at least 24 characters.
import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { randomBytes } from 'node:crypto';
import { extname, join, normalize, sep } from 'node:path';
import { Readable } from 'node:stream';
import { fileURLToPath } from 'node:url';
import { inNetwork } from './heimnetz.mjs';

const root = fileURLToPath(new URL('.', import.meta.url));
const port = Number(process.env.PORT ?? 4317);
process.env.NEXUS_PORTAL_DATA ??= join(root, '.daten');
const [address, netmask] = (process.env.NEXUS_PORTAL_HEIM ?? '').split('/');
const home = address ? { address, netmask } : null;
if (home) process.env.NEXUS_PORTAL_ORIGIN = `http://${address}:${port}`;
else process.env.NEXUS_PORTAL_LIVE_ASSETS = '1';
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

// Only these names count: a foreign page that points its own name at this PC gets nothing.
const HOSTS = new Set([`127.0.0.1:${port}`, `localhost:${port}`, home && `${address}:${port}`]);

// At home a short record helps when a phone does not get in. Only the first part of an address: the rest may be a key.
const note = (req, res) => res.on('finish', () => {
  const first = `/${req.url.split(/[/?]/)[1] ?? ''}`;
  if (!['/static', '/lokal', '/heim', '/api'].includes(first)) console.log(new Date().toLocaleTimeString('de-DE'), String(req.socket.remoteAddress).replace(/^::ffff:/, ''), req.method, first, res.statusCode);
});

async function answer(req, res) {
  if (home) note(req, res);
  try {
    if (!HOSTS.has(req.headers.host) || (home && !inNetwork(req.socket.remoteAddress, home))) {
      res.writeHead(403, { 'content-type': 'text/plain; charset=utf-8' });
      return res.end('Nur im Heimnetz.');
    }
    const url = new URL(req.url, `http://${req.headers.host}`);
    if (home && url.pathname.startsWith('/heim/') && /127\.0\.0\.1$/.test(req.socket.remoteAddress)) {
      if (url.pathname === '/heim/stand') {
        res.writeHead(200, { 'content-type': 'application/json' });
        return res.end(JSON.stringify({ adresse: process.env.NEXUS_PORTAL_ORIGIN, speicher_mb: Math.round(process.memoryUsage().rss / 1e6) }));
      }
      if (url.pathname === '/heim/ende' && req.method === 'POST' && req.headers.authorization === `Bearer ${process.env.NEXUS_SYNC_KEY}`) {
        res.end('ok', () => setTimeout(() => process.exit(0), 200));
        return;
      }
    }
    const found = req.method === 'GET' && await staticFile(url.pathname);
    if (found) {
      res.writeHead(200, { 'content-type': found.type, 'cache-control': home ? 'max-age=3600' : 'no-cache', 'x-content-type-options': 'nosniff' });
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
}
if (home) createServer(answer).listen(port, address, () => console.log(`Heimnetz: http://${address}:${port}`));
createServer(answer).listen(port, '127.0.0.1', () => console.log(`Portal: http://127.0.0.1:${port}  Daten: ${process.env.NEXUS_PORTAL_DATA}`));
