// The portal at home: started for real on the address of this PC, used by a phone over http.
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { mkdtemp, rm } from 'node:fs/promises';
import { request } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { after, before, describe, test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { homeAddress, inNetwork } from '../heimnetz.mjs';
import { SYNC_KEY, file, picture, sha } from './helfer.mjs';

const home = await homeAddress();
const PORT = 4391;

test('only the own network counts', () => {
  const net = { address: '192.168.1.20', netmask: '255.255.255.0' };
  for (const ip of ['127.0.0.1', '::ffff:127.0.0.1', '192.168.1.99', '::ffff:192.168.1.1']) assert.equal(inNetwork(ip, net), true, ip);
  for (const ip of ['192.168.2.1', '10.0.0.1', '8.8.8.8', '100.101.1.1', '::1', 'fe80::1', '', null]) assert.equal(inNetwork(ip, net), false, String(ip));
});

describe('at home', { skip: home ? false : 'kein Heimnetz' }, () => {
  const base = `http://${home?.address}:${PORT}`;
  let folder; let child; let cookie;
  const tool = async (what, body) => (await fetch(`http://127.0.0.1:${PORT}/api/sync/${what}`, { method: 'POST', headers: { authorization: `Bearer ${SYNC_KEY}`, 'content-type': 'application/json' }, body: JSON.stringify(body) })).json();
  const phone = (path, { body, ...more } = {}) => fetch(base + path, { redirect: 'manual', method: body ? 'POST' : 'GET', headers: { cookie, origin: base, accept: body ? 'application/json' : 'text/html', ...(body && { 'content-type': 'application/json' }), ...more }, body: body && JSON.stringify(body) });

  before(async () => {
    folder = await mkdtemp(join(tmpdir(), 'nexus-heim-'));
    child = spawn(process.execPath, [fileURLToPath(new URL('../dev.mjs', import.meta.url))], { stdio: 'ignore', env: { ...process.env, PORT: String(PORT), NEXUS_PORTAL_HEIM: `${home.address}/${home.netmask}`, NEXUS_PORTAL_DATA: folder, NEXUS_SYNC_KEY: SYNC_KEY } });
    for (let i = 0; i < 40 && !await fetch(`${base}/anmelden`).catch(() => null); i++) await new Promise((r) => setTimeout(r, 100));
    const film = file('video', 'film', { seconds: 3, fps: 30, audio: true });
    const things = [picture('bild.a'), { item: { id: 'film', section: 'medien', kind: 'video', title: 'Film', origin: 'spielbild', sha: sha('film'), files: [film.entry] }, bodies: [film] }];
    const items = things.map((t) => t.item);
    const plan = await tool('plan', { items });
    for (const up of plan.uploads) {
      assert.ok(up.url.startsWith(base), 'uploads go to the home address');
      assert.equal((await fetch(up.url, { method: up.method, headers: up.headers, body: things.flatMap((t) => t.bodies).find((f) => f.entry.path === up.path).body })).status, 200);
    }
    await tool('commit', { items });
    const { url } = await tool('pair', { hours: 1 });
    assert.ok(url.startsWith(`${base}/koppeln/`));
    const answer = await fetch(url, { method: 'POST', redirect: 'manual', headers: { origin: base } });
    const set = answer.headers.get('set-cookie');
    assert.match(set, /^nexus-heim=[\w-]{43}; Path=\/; Max-Age=\d+; HttpOnly; SameSite=Lax$/, 'a cookie that a browser keeps without https');
    cookie = set.split(';')[0];
  });
  after(async () => { child?.kill(); await new Promise((r) => setTimeout(r, 200)); await rm(folder, { recursive: true, force: true }); });

  test('pages, pictures, films with jumping, downloads', async () => {
    const page = await (await phone('/i/film')).text();
    assert.doesNotMatch(page, /127\.0\.0\.1|localhost/);
    const at = /(\/lokal\/datei\/[^"]+\.mp4[^"]*)"/.exec(page)[1].replaceAll('&amp;', '&');
    const part = await phone(at, { range: 'bytes=0-3' });
    assert.equal(part.status, 206);
    assert.equal(part.headers.get('content-type'), 'video/mp4');
    const picturePage = await (await phone('/i/bild.a')).text();
    const load = /href="(\/lokal\/datei\/[^"]*download=[^"]*)"/.exec(picturePage)[1].replaceAll('&amp;', '&');
    assert.match((await phone(load)).headers.get('content-disposition'), /^attachment/);
  });

  test('comment, approval and review pack', async () => {
    const said = await phone('/aktion/beurteilen', { body: { item: 'bild.a', rev: 1, status: 'freigegeben', text: 'Gefällt mir' } });
    assert.equal(said.status, 200, await said.clone().text());
    assert.match(await (await phone('/i/bild.a')).text(), /Gefällt mir/);
    const pack = await (await phone('/aktion/paket', { body: { title: 'Paket', ablauf: '7', items: ['bild.a', 'film'] } })).json();
    const seen = await (await fetch(`${base}/s/${pack.token}.json`)).json();
    assert.equal(seen.items.length, 2);
    for (const f of seen.items.flatMap((i) => i.files)) { assert.ok(f.url.startsWith(base), f.url); assert.equal((await fetch(f.url)).status, 200); }
  });

  test('a password set on one device opens the portal on the next one', async () => {
    const send = (path, form, own) => fetch(base + path, { method: 'POST', redirect: 'manual', headers: { origin: base, 'content-type': 'application/x-www-form-urlencoded', ...(own && { cookie }) }, body: new URLSearchParams(form).toString() });
    assert.match(await (await phone('/einstellungen')).text(), /name="neu"[\s\S]*name="nochmal"/);
    assert.match((await send('/aktion/passwort', { user: 'nexus', neu: 'nur-zur-probe-1', nochmal: 'nur-zur-probe-1' }, true)).headers.get('location'), /gut=passwort/);
    const other = await send('/anmelden', { user: 'nexus', weiter: '/', passwort: 'nur-zur-probe-1' });
    assert.equal(other.status, 303);
    assert.match(other.headers.get('set-cookie'), /^nexus-heim=/);
    assert.equal((await send('/anmelden', { user: 'nexus', weiter: '/', passwort: 'falsch-falsch' })).status, 403);
  });

  test('foreign names, foreign pages and no session get nothing', async () => {
    const foreign = await new Promise((done, no) => request({ host: home.address, port: PORT, path: '/', headers: { host: 'boese.example' } }, (r) => { r.resume(); done(r.statusCode); }).on('error', no).end());
    assert.equal(foreign, 403);
    assert.equal((await fetch(`${base}/aktion/beurteilen`, { method: 'POST', headers: { cookie, origin: 'http://boese.example', 'content-type': 'application/json' }, body: '{}' })).status, 403);
    assert.equal((await fetch(`${base}/`, { redirect: 'manual' })).status, 303);
    assert.equal((await fetch(`http://127.0.0.1:${PORT}/heim/ende`, { method: 'POST' })).ok, false);
  });
});
