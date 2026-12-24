// Every address of the portal. Without "open" a session is needed; "token" marks requests that carry their own key.
import { login, loginPage, logout, pair, pairPage } from './pages/access.mjs';
import { plain } from './http.mjs';
import { sync } from './sync.mjs';

const route = (method, path, handler, flags = {}) => ({
  method, path, handler, ...flags,
  pattern: new RegExp(`^${path.replace(/\./g, '\\.').replace(/:([a-z]+)/g, '(?<$1>[^/]+)')}$`),
});

export const ROUTES = [
  route('GET', '/anmelden', (ctx) => loginPage(ctx), { open: true }),
  route('POST', '/anmelden', login, { open: true }),
  route('GET', '/koppeln/:code', (ctx) => pairPage(ctx), { open: true }),
  route('POST', '/koppeln/:code', pair, { open: true }),
  route('POST', '/abmelden', logout),
  // Review packs may be read by assistants, everything else is closed. noindex still holds everywhere.
  route('GET', '/robots.txt', () => plain('User-agent: *\nAllow: /s/\nAllow: /static/\nDisallow: /\n', 'text/plain; charset=utf-8'), { open: true }),
  route('GET', '/api/sync/:what', sync, { open: true, token: true }),
  route('POST', '/api/sync/:what', sync, { open: true, token: true }),
  route('GET', '/', () => plain('Übersicht folgt', 'text/plain; charset=utf-8')),
];
