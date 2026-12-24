// Addresses of the static files with a piece of their hash, so they may stay in the cache for a year.
// server/assets.json is written by "npm run assets"; a test fails when it is out of date.
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';

const live = process.env.NEXUS_PORTAL_LIVE_ASSETS === '1';
const known = JSON.parse(readFileSync(new URL('./assets.json', import.meta.url), 'utf8'));

export const hashOf = (body) => createHash('sha256').update(body).digest('hex').slice(0, 10);

export function asset(name) {
  const hash = live ? hashOf(readFileSync(new URL(`../public/static/${name}`, import.meta.url))) : known[name];
  if (!hash) throw new Error(`static file ${name} is not listed, run "npm run assets"`);
  return `/static/${name}?v=${hash}`;
}
