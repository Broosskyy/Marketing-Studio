// The way in on Vercel: api/index.mjs with nothing but environment variables.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import entry from '../api/index.mjs';

test('without settings it says so and shows nothing, with settings it opens', async (t) => {
  for (const name of ['NEXUS_GATEWAY_URL', 'NEXUS_GATEWAY_KEY', 'NEXUS_PORTAL_DATA', 'NEXUS_PORTAL_ORIGIN', 'NEXUS_SYNC_KEY']) delete process.env[name];
  const quiet = t.mock.method(console, 'error', () => {});
  const ask = (path, headers) => entry.fetch(new Request(`http://innen.local${path}`, { headers: { 'x-forwarded-host': 'portal.example', 'x-forwarded-proto': 'https', ...headers } }));
  assert.equal((await ask('/')).status, 503);
  assert.ok(quiet.mock.callCount() > 0);

  const folder = await mkdtemp(join(tmpdir(), 'nexus-portal-'));
  process.env.NEXUS_PORTAL_DATA = folder;
  process.env.NEXUS_SYNC_KEY = 'nur-fuer-die-pruefung-0123456789';
  assert.equal((await ask('/')).headers.get('location'), '/anmelden');
  const page = await (await ask('/anmelden')).text();
  for (const [, file, hash] of page.matchAll(/"\/static\/([^"?]+)\?v=([0-9a-f]+)/g)) assert.ok(readFileSync(new URL(`../public/static/${file}`, import.meta.url)).length && hash.length === 10, file);
  // Links carry the address people see, not the inner one.
  const made = await entry.fetch(new Request('http://innen.local/api/sync/pair', { method: 'POST', headers: { 'x-forwarded-host': 'portal.example', 'x-forwarded-proto': 'https', authorization: `Bearer ${process.env.NEXUS_SYNC_KEY}` }, body: '{}' }));
  const { url } = await made.json();
  assert.match(url, /^https:\/\/portal\.example\/koppeln\//);
  const press = (origin) => entry.fetch(new Request(url.replace('https://portal.example', 'http://innen.local'), { method: 'POST', headers: { origin, 'x-forwarded-host': 'portal.example', 'x-forwarded-proto': 'https' } }));
  assert.equal((await press('https://boese.example')).status, 403);
  assert.equal((await press('https://portal.example')).status, 303);
  await rm(folder, { recursive: true, force: true });
});

test('vercel.json sends everything to the one function in Frankfurt and never deploys on its own', () => {
  const config = JSON.parse(readFileSync(new URL('../vercel.json', import.meta.url), 'utf8'));
  assert.deepEqual(config.rewrites, [{ source: '/(.*)', destination: '/api/index' }]);
  assert.deepEqual(config.functions['api/index.mjs'].regions, ['fra1']);
  assert.equal(config.git.deploymentEnabled, false);
  assert.match(JSON.stringify(config.headers), /noindex/);
});
