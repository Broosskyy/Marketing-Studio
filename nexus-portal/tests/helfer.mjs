// A whole portal in memory or in a temporary folder, with a phone and the tool as its two visitors.
import { createHash } from 'node:crypto';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { createApp } from '../server/app.mjs';
import { createGatewayStore } from '../server/store/gateway.mjs';
import { createLocalStore } from '../server/store/local.mjs';
import { createHandler } from '../supabase/functions/nexus-gateway/index.ts';
import { createSupabase } from './supabase.mjs';

export const HOME = 'http://127.0.0.1:4317';
export const SYNC_KEY = 'nur-fuer-die-pruefung-0123456789';
const DOOR_KEY = 'tuer-nur-fuer-die-pruefung-0123456789';
export const sha = (v) => createHash('sha256').update(v).digest('hex');
export const KINDS_OF_STORE = ['local', 'gateway'];

export async function openStore(kind) {
  if (kind === 'local') {
    const folder = await mkdtemp(join(tmpdir(), 'nexus-portal-'));
    const store = await createLocalStore(folder);
    const reach = (url, init) => store.serve(new Request(new URL(url, HOME), init), new URL(url, HOME));
    return { store, reach, end: async () => { await store.close(); await rm(folder, { recursive: true, force: true }); } };
  }
  const supabase = createSupabase({ keySha: sha(DOOR_KEY) });
  const door = createHandler({ url: supabase.url, serviceKey: supabase.serviceKey, fetch: supabase.fetch });
  const doorUrl = `${supabase.url}/functions/v1/nexus-gateway`;
  const send = (url, init) => (url === doorUrl ? door(new Request(url, init)) : supabase.fetch(url, init));
  const store = createGatewayStore({ url: doorUrl, key: DOOR_KEY, fetch: send });
  return { store, supabase, door, doorUrl, doorKey: DOOR_KEY, reach: (url, init) => supabase.fetch(url, init), end: async () => {} };
}

// A file as the tool describes it. The bytes are no real picture, nobody looks at them here.
export function file(role, text, more = {}) {
  const body = Buffer.from(`${role}:${text}`);
  const [type, ending] = { video: ['video/mp4', 'mp4'], data: ['text/csv', 'csv'] }[role] ?? ['image/webp', 'webp'];
  return { body, entry: { role, path: `${sha(body).slice(0, 16)}/${role}.${ending}`, type, bytes: body.length, ...(type.startsWith('image/') || role === 'video' ? { w: 480, h: 270 } : {}), ...more } };
}

export function picture(id, { rev = 1, ...more } = {}) {
  const files = ['thumb', 'view', 'full'].map((role) => file(role, `${id} ${rev}`));
  return { item: { id, section: 'medien', kind: 'bild', title: `Bild ${id}`, origin: 'spielbild', stage: 'implementiert', version: '0.2.4', ...more, sha: sha(`${id} ${rev}`), files: files.map((f) => f.entry) }, bodies: files };
}

export async function openPortal(kind = 'local', { syncKey = SYNC_KEY, monthly } = {}) {
  const opened = await openStore(kind);
  const handle = createApp({ store: opened.store, config: { origin: null, syncKey, monthly } });

  const call = (method, path, { cookie, origin = HOME, headers = {}, form, body } = {}) => {
    const h = new Headers(headers);
    if (cookie) h.set('cookie', cookie);
    if (origin && method !== 'GET' && method !== 'HEAD') h.set('origin', origin);
    if (form) { h.set('content-type', 'application/x-www-form-urlencoded'); body = new URLSearchParams(form).toString(); }
    else if (body !== undefined && typeof body !== 'string') { h.set('content-type', 'application/json'); body = JSON.stringify(body); }
    return handle(new Request(new URL(path, HOME), { method, headers: h, body, redirect: 'manual' }));
  };
  const tool = async (method, what, body, key = SYNC_KEY) => {
    const response = await call(method, `/api/sync/${what}`, { origin: null, headers: { authorization: `Bearer ${key}` }, body });
    return { status: response.status, ...(await response.json()) };
  };
  const bring = async (...things) => {
    const items = things.map((t) => t.item ?? t);
    const bodies = new Map(things.flatMap((t) => t.bodies ?? []).map((f) => [f.entry.path, f.body]));
    const plan = await tool('POST', 'plan', { items });
    if (plan.status !== 200) return plan;
    for (const up of plan.uploads) {
      const done = await opened.reach(up.url, { method: up.method, headers: up.headers, body: bodies.get(up.path) });
      if (!done.ok) throw new Error(`upload ${done.status}`);
    }
    return { plan, ...(await tool('POST', 'commit', { items })) };
  };
  const cookieOf = (response) => response.headers.getSetCookie()[0]?.split(';')[0];
  const couple = async () => {
    const { url } = await tool('POST', 'pair', { hours: 1 });
    return cookieOf(await call('POST', new URL(url).pathname));
  };
  const judge = async (cookie, body) => {
    const response = await call('POST', '/aktion/beurteilen', { cookie, body, headers: { accept: 'application/json' } });
    return { code: response.status, ...(await response.json()) };
  };
  const pack = async (cookie, form) => {
    const response = await call('POST', '/aktion/paket', { cookie, body: { title: 'Paket', ablauf: '7', ...form }, headers: { accept: 'application/json' } });
    return { code: response.status, ...(await response.json()) };
  };
  return { ...opened, handle, call, tool, bring, couple, cookieOf, judge, pack, text: async (...args) => (await call(...args)).text() };
}

// The tags of a page as a browser would find them: [name, attributes].
export function tags(html) {
  const out = [];
  const source = html.replace(/<!--[\s\S]*?-->/g, '');
  const pattern = /<([a-z][a-z0-9-]*)((?:\s+[^\s=>"'/]+(?:\s*=\s*(?:"[^"]*"|'[^']*'|[^\s>"']+))?)*)\s*\/?>/gi;
  let hit;
  while ((hit = pattern.exec(source))) {
    const name = hit[1].toLowerCase();
    out.push([name, Object.fromEntries([...hit[2].matchAll(/([^\s=>"'/]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>"']+)))?/g)].map((m) => [m[1].toLowerCase(), m[2] ?? m[3] ?? m[4] ?? '']))]);
    if (name === 'script' || name === 'style') {
      const end = source.toLowerCase().indexOf(`</${name}`, pattern.lastIndex);
      pattern.lastIndex = end < 0 ? source.length : end;
    }
  }
  return out;
}
