// Devices, coupling links and the owner's own password.
import { createHash, randomBytes, scrypt as scryptCallback, timingSafeEqual } from 'node:crypto';
import { promisify } from 'node:util';
import { HttpError, readCookies } from './http.mjs';

const scrypt = promisify(scryptCallback);
const COST = { N: 32768, r: 8, p: 1, maxmem: 96 * 1024 * 1024 };

const COOKIE = '__Host-nexus';
export const cookieName = (ctx) => (ctx.config.home ? 'nexus-heim' : COOKIE);
const DAYS = 180;
const SEEN_EVERY = 10 * 60_000;

// After five wrong passwords from one place, or thirty from anywhere, nobody gets in by password for a quarter of an hour.
const WINDOW = 15 * 60_000;
const TRIES_HERE = 5;
const TRIES_ALL = 30;

export const sha = (text) => createHash('sha256').update(text).digest('hex');
export const secretText = (bytes = 32) => randomBytes(bytes).toString('base64url');

export function sameText(a, b) {
  return timingSafeEqual(createHash('sha256').update(String(a)).digest(), createHash('sha256').update(String(b)).digest());
}

const cookie = (ctx, value, seconds) =>
  `${cookieName(ctx)}=${value}; Path=/; Max-Age=${seconds}; HttpOnly;${ctx.config.home ? '' : ' Secure;'} SameSite=Lax`;
export const dropCookie = (ctx) => cookie(ctx, '', 0);

export async function findDevice(ctx) {
  const token = readCookies(ctx.request)[cookieName(ctx)];
  if (!token || token.length > 200) return null;
  const [device] = await ctx.store.select('np_devices', { where: { token_sha: sha(token), revoked_at: null } });
  if (!device) return null;
  const seen = Date.parse(device.last_seen ?? device.created_at);
  if (ctx.now - seen > DAYS * 86_400_000) return null;
  if (ctx.now - seen > SEEN_EVERY) {
    await ctx.store.update('np_devices', { id: device.id }, { last_seen: new Date(ctx.now).toISOString() });
  }
  return device;
}

export function deviceName(agent = '') {
  const system = /iPhone/.test(agent) ? 'iPhone' : /iPad/.test(agent) ? 'iPad' : /Android/.test(agent) ? 'Android-Gerät'
    : /Windows/.test(agent) ? 'Windows-PC' : /Macintosh/.test(agent) ? 'Mac' : /Linux/.test(agent) ? 'Linux-PC' : 'Gerät';
  const browser = /Edg\//.test(agent) ? 'Edge' : /SamsungBrowser/.test(agent) ? 'Samsung Internet' : /Firefox|FxiOS/.test(agent) ? 'Firefox'
    : /Chrome|CriOS/.test(agent) ? 'Chrome' : /Safari/.test(agent) ? 'Safari' : '';
  return browser ? `${system}, ${browser}` : system;
}

export async function addDevice(ctx, via) {
  const token = secretText();
  const at = new Date(ctx.now).toISOString();
  const device = {
    id: secretText(9), name: deviceName(ctx.request.headers.get('user-agent') ?? ''), token_sha: sha(token), via,
    created_at: at, last_seen: at, revoked_at: null,
  };
  await ctx.store.insert('np_devices', [device]);
  return { device, header: cookie(ctx, token, DAYS * 86_400) };
}

// Coupling: looking at the link changes nothing, only the button uses it up.

export async function makePair(ctx, hours) {
  const code = secretText(24);
  const expires = new Date(ctx.now + hours * 3_600_000).toISOString();
  await ctx.store.insert('np_pairs', [{ code_sha: sha(code), created_at: new Date(ctx.now).toISOString(), expires_at: expires, used_at: null, device: null }]);
  return { url: `${ctx.origin}/koppeln/${code}`, expires_at: expires };
}

const goodCode = (code) => /^[A-Za-z0-9_-]{20,64}$/.test(code);

export async function pairState(ctx, code) {
  if (!goodCode(code)) return 'unbekannt';
  const [pair] = await ctx.store.select('np_pairs', { where: { code_sha: sha(code) } });
  if (!pair) return 'unbekannt';
  if (pair.used_at) return 'benutzt';
  return Date.parse(pair.expires_at) > ctx.now ? 'gut' : 'abgelaufen';
}

export async function usePair(ctx, code) {
  if (!goodCode(code)) return null;
  const at = new Date(ctx.now).toISOString();
  // The condition and the change are one step in the store: of two presses at the same time only one gets a row back.
  const [pair] = await ctx.store.update('np_pairs', { code_sha: sha(code), used_at: null, expires_at: { gt: at } }, { used_at: at });
  if (!pair) return null;
  const made = await addDevice(ctx, 'koppeln');
  await ctx.store.update('np_pairs', { code_sha: pair.code_sha }, { device: made.device.id });
  return made;
}

// Password

async function hashPassword(password, salt) {
  return (await scrypt(password.normalize('NFC'), salt, 32, COST)).toString('base64url');
}

export async function setPassword(ctx, password) {
  const salt = secretText(16);
  const value = { salt, hash: await hashPassword(password, salt), set_at: new Date(ctx.now).toISOString() };
  await ctx.store.upsert('np_settings', [{ key: 'password', value, updated_at: value.set_at }]);
}

export async function passwordFits(ctx, password) {
  const [row] = await ctx.store.select('np_settings', { where: { key: 'password' } });
  if (!row?.value) return false;
  return sameText(await hashPassword(String(password), row.value.salt), row.value.hash);
}

// The try is written down before it is checked and counted together with all others, so many requests at once do not get
// more than the allowed number of guesses.
export async function guarded(ctx, check) {
  const address = (ctx.request.headers.get('x-real-ip') ?? ctx.request.headers.get('x-forwarded-for')?.split(',')[0] ?? 'lokal').trim();
  const who = sha(`${ctx.origin} ${address}`).slice(0, 24);
  const at = new Date(ctx.now).toISOString();
  const id = secretText(12);
  await ctx.store.insert('np_tries', [{ id, who, at, ok: null }]);
  const since = new Date(ctx.now - WINDOW).toISOString();
  const tries = (await ctx.store.select('np_tries', { where: { at: { gte: since } }, columns: ['id', 'who', 'ok'], limit: 1000 })).filter((t) => t.ok !== true);
  if (tries.filter((t) => t.who === who).length > TRIES_HERE || tries.length > TRIES_ALL) {
    // A refused try does not make the wait longer.
    await ctx.store.remove('np_tries', { id });
    throw new HttpError(429, 'Zu viele Fehlversuche. Versuche es in 15 Minuten noch einmal.', { headers: { 'retry-after': '900' } });
  }
  const fits = await check();
  if (fits) {
    await ctx.store.remove('np_tries', { who });
    await ctx.store.remove('np_tries', { at: { lt: since } });
  } else {
    await ctx.store.update('np_tries', { id }, { ok: false });
  }
  return fits;
}
