// Every address of the portal. Without "open" a session is needed; "token" marks requests that carry their own key.
import { login, loginPage, logout, pair, pairPage } from './pages/access.mjs';
import { judge, mark, password, revokeDevice } from './pages/actions.mjs';
import { approvals, single } from './pages/approvals.mjs';
import { itemPage, revisionsPage } from './pages/item.mjs';
import { builds, comparisons, documents, search } from './pages/lists.mjs';
import { media, viewerData } from './pages/media.mjs';
import { overview } from './pages/overview.mjs';
import { createPack, newPack, packPage, packs, revokePack } from './pages/packs.mjs';
import { jsonView, markdownView, packFile, packView, plainView } from './pages/public.mjs';
import { quality } from './pages/quality.mjs';
import { contents, section } from './pages/sections.mjs';
import { settings, statusFile } from './pages/settings.mjs';
import { plain } from './http.mjs';
import { sync } from './sync.mjs';

const route = (method, path, handler, flags = {}) => ({
  method, path, handler, ...flags,
  pattern: new RegExp(`^${path.replace(/\./g, '\\.').replace(/:([a-z]+)/g, '(?<$1>[^/]+)')}$`),
});

export const ROUTES = [
  // open
  route('GET', '/anmelden', (ctx) => loginPage(ctx), { open: true }),
  route('POST', '/anmelden', login, { open: true }),
  route('GET', '/koppeln/:code', (ctx) => pairPage(ctx), { open: true }),
  route('POST', '/koppeln/:code', pair, { open: true }),
  // Review packs may be read by assistants, everything else is closed. noindex still holds everywhere.
  route('GET', '/robots.txt', () => plain('User-agent: *\nAllow: /s/\nAllow: /static/\nDisallow: /\n', 'text/plain; charset=utf-8'), { open: true }),
  // open to whoever has the token of the pack
  route('GET', '/s/:token.json', jsonView, { open: true }),
  route('GET', '/s/:token.md', markdownView, { open: true }),
  route('GET', '/s/:token', packView, { open: true }),
  route('GET', '/s/:token/einfach', plainView, { open: true }),
  route('GET', '/s/:token/datei/:item/:role', packFile, { open: true }),
  // open to the tool with its key
  route('GET', '/api/sync/:what', sync, { open: true, token: true }),
  route('POST', '/api/sync/:what', sync, { open: true, token: true }),

  // private
  route('GET', '/', overview),
  route('GET', '/inhalte', contents),
  ...['vorschau', 'figuren', 'welten', 'piloten', 'einstiege', 'waffen', 'ausruestung', 'faehigkeiten'].map((name) => route('GET', `/${name}`, section(name))),
  route('GET', '/medien', media),
  route('GET', '/vergleiche', comparisons),
  route('GET', '/qualitaet', quality),
  route('GET', '/dokumente', documents),
  route('GET', '/builds', builds),
  route('GET', '/i/:id', itemPage),
  route('GET', '/i/:id/fassungen', revisionsPage),
  route('GET', '/freigaben', approvals),
  route('GET', '/freigaben/einzeln', single),
  route('GET', '/pakete', packs),
  route('GET', '/pakete/neu', newPack),
  route('GET', '/pakete/:token', packPage),
  route('GET', '/suche', search),
  route('GET', '/einstellungen', settings),
  route('GET', '/stand.md', statusFile),
  route('GET', '/daten/schau', viewerData),
  route('POST', '/aktion/beurteilen', judge),
  route('POST', '/aktion/merken', mark),
  route('POST', '/aktion/paket', createPack),
  route('POST', '/aktion/paket-widerruf', revokePack),
  route('POST', '/aktion/passwort', password),
  route('POST', '/aktion/geraet', revokeDevice),
  route('POST', '/abmelden', logout),
];
