// The portal in the home network, without any service outside: node heimnetz.mjs start | stopp | stand | passwort
// Only the own network gets an answer. There is no https at home, so whoever is in this network could read along.
import { spawn } from 'node:child_process';
import { existsSync, mkdirSync, openSync, readFileSync } from 'node:fs';
import { createSocket } from 'node:dgram';
import { networkInterfaces } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const root = fileURLToPath(new URL('.', import.meta.url));
export const PORT = Number(process.env.PORT ?? 4317);
const number = (ip) => ip.split('.').reduce((n, part) => n * 256 + Number(part), 0);

// The address the PC uses towards its router. Connecting a UDP socket sends nothing, it only asks for the way.
export async function homeAddress() {
  const way = await new Promise((done) => {
    const socket = createSocket('udp4');
    socket.on('error', () => { socket.close(); done(null); });
    socket.connect(9, '192.0.2.1', () => { const { address } = socket.address(); socket.close(); done(address); });
  });
  const all = Object.values(networkInterfaces()).flat().filter((n) => n.family === 'IPv4' && !n.internal);
  const found = all.find((n) => n.address === way);
  return found && /^(10\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.)/.test(found.address) ? { address: found.address, netmask: found.netmask } : null;
}

export function inNetwork(ip, home) {
  const from = String(ip ?? '').replace(/^::ffff:/, '');
  if (from === '127.0.0.1') return true;
  if (!/^\d+\.\d+\.\d+\.\d+$/.test(from)) return false;
  const size = 2 ** 32 - number(home.netmask);
  return Math.floor(number(from) / size) === Math.floor(number(home.address) / size);
}

const settings = join(root, '..', 'project-nexus', '.pipeline', 'portal');
const ask = (path, options) => fetch(`http://127.0.0.1:${PORT}${path}`, { signal: AbortSignal.timeout(2500), ...options }).catch(() => null);
const running = async () => { const r = await ask('/heim/stand'); return r?.ok ? r.json() : null; };

async function start() {
  const home = await homeAddress();
  if (!home) throw new Error('Kein Heimnetz gefunden. Ist der PC mit dem Router verbunden?');
  const now = await running();
  if (now?.adresse === `http://${home.address}:${PORT}`) return now;
  if (now) await stop();
  const keyFile = join(settings, 'schluessel.txt');
  if (!existsSync(keyFile)) throw new Error(`Es fehlt ${keyFile}. Einmal "sync/nexus-sync einrichten" ausführen.`);
  mkdirSync(join(settings, 'daten'), { recursive: true });
  const log = openSync(join(settings, 'heimnetz.log'), 'w');
  spawn(process.execPath, ['--max-old-space-size=256', join(root, 'dev.mjs')], {
    detached: true, windowsHide: true, stdio: ['ignore', log, log], cwd: root,
    env: { ...process.env, PORT: String(PORT), NEXUS_PORTAL_HEIM: `${home.address}/${home.netmask}`, NEXUS_PORTAL_DATA: join(settings, 'daten'), NEXUS_SYNC_KEY: readFileSync(keyFile, 'utf8').trim() },
  }).unref();
  for (let i = 0; i < 40; i++) {
    await new Promise((r) => setTimeout(r, 250));
    const up = await running();
    if (up) return up;
  }
  throw new Error(`Das Portal startet nicht, siehe ${join(settings, 'heimnetz.log')}`);
}

async function stop() {
  if (!await running()) return false;
  await ask('/heim/ende', { method: 'POST', headers: { authorization: `Bearer ${readFileSync(join(settings, 'schluessel.txt'), 'utf8').trim()}` } });
  for (let i = 0; i < 20 && await running(); i++) await new Promise((r) => setTimeout(r, 150));
  return true;
}

// On this PC the way in is one press: a fresh link for the browser here, from there the settings with the password.
async function here() {
  const { adresse } = await start();
  const answer = await ask('/api/sync/pair', { method: 'POST', headers: { authorization: `Bearer ${readFileSync(join(settings, 'schluessel.txt'), 'utf8').trim()}`, 'content-type': 'application/json' }, body: '{"hours":1}' });
  if (!answer?.ok) throw new Error('Das Portal gibt gerade keinen Anmeldelink aus.');
  const { url } = await answer.json();
  if (!process.env.NEXUS_NICHT_OEFFNEN) spawn('explorer.exe', [url], { detached: true, stdio: 'ignore' }).unref();
  return `Im Browser geht jetzt das Portal auf.\n1. "Dieses Gerät verbinden" anklicken\n2. In der grünen Meldung auf "Einstellungen" klicken\n3. Passwort zweimal eingeben, mindestens 10 Zeichen\nDanach am Handy ${adresse} öffnen und mit dem Passwort anmelden.\n\nGeht kein Browser auf, diesen Link öffnen:\n${url}`;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const what = process.argv[2] ?? 'start';
  try {
    if (what === 'start') { const s = await start(); console.log(`Portal läuft: ${s.adresse}\nAm Handy im selben WLAN öffnen. Neues Handy: portal-link.cmd`); }
    else if (what === 'stopp') console.log(await stop() ? 'Portal ist beendet.' : 'Das Portal lief nicht.');
    else if (what === 'stand') { const s = await running(); console.log(s ? `Portal läuft: ${s.adresse}, ${s.speicher_mb} MB Arbeitsspeicher` : 'Das Portal läuft nicht.'); }
    else if (what === 'passwort') console.log(await here());
    else throw new Error('Aufruf: node heimnetz.mjs start | stopp | stand | passwort');
  } catch (error) { console.error(error.message); process.exitCode = 1; }
}
