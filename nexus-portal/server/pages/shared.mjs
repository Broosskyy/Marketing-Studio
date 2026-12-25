// What the private pages have in common: the current contents, the visit, covers, waiting items.
import { posix } from 'node:path';
import { h } from '../html.mjs';
import { html } from '../http.mjs';
import { compareVersions } from '../format.mjs';
import { page, pathsOf, pictureOf, icon, image } from '../layout.mjs';
import { markdown } from '../markdown.mjs';
import { STATUS, WAITING } from '../status.mjs';

const VISIT_GAP = 30 * 60_000;
// Tests, measurements and problems can be commented on, but nobody has to work through them one by one.
const REVIEWED = new Set(['eintrag', 'bild', 'video', 'vergleich', 'dokument', 'build']);
const ORDER = { ueberarbeitet: 0, offen: 1, neu: 2, in_pruefung: 3 };

export const judgeable = (item) => REVIEWED.has(item.kind) && WAITING.has(item.state.status);
// Only what needs the owner waits: a question was asked, a wish is done, or something already judged has changed since.
export const waiting = (item) => judgeable(item) && Boolean(item.data.decide || item.state.status === 'ueberarbeitet' || item.reviews.some((r) => r.by === 'owner' && r.status));

// What can be judged at a glance comes first, reading comes last.
const LOOK = ['eintrag', 'vergleich', 'video', 'bild', 'build', 'dokument'];
// Done wishes and changes of what was judged before, then the questions in their order, then the rest.
const place = (item) => (item.state.status === 'ueberarbeitet' || item.reviews.some((r) => r.by === 'owner' && r.status) ? -1 : item.data.decide_sort ?? 1e6);
export function queue(lib, which = waiting) {
  return lib.items.filter(which).sort((a, b) => a.spaeter - b.spaeter
    || place(a) - place(b) || ORDER[a.state.status] - ORDER[b.state.status] || LOOK.indexOf(a.kind) - LOOK.indexOf(b.kind) || Date.parse(b.revised_at) - Date.parse(a.revised_at) || a.sort - b.sort || a.id.localeCompare(b.id));
}

// A visit ends after half an hour without a page. "Since the last visit" counts from the end of the one before.
async function visit(ctx) {
  const old = ctx.settings.besuch ?? {};
  const last = Date.parse(old.last ?? '');
  const now = new Date(ctx.now).toISOString();
  if (!Number.isFinite(last)) ctx.visit = { last: now, before: null };
  else if (ctx.now - last > VISIT_GAP) ctx.visit = { last: now, before: old.last };
  else if (ctx.now - last > 5 * 60_000) ctx.visit = { ...old, last: now };
  else { ctx.visit = old; return; }
  await ctx.library.setting('besuch', ctx.visit);
}

// Wraps a page: loads what every page needs and answers with it inside the frame.
export function view(make) {
  return async (ctx) => {
    [ctx.lib] = await Promise.all([ctx.library.read(ctx.settings.stamp ?? null), ctx.request.method === 'GET' ? visit(ctx) : null]);
    ctx.waiting = ctx.lib.items.reduce((n, item) => n + (waiting(item) ? 1 : 0), 0);
    const made = await make(ctx);
    if (made instanceof Response) return made;
    return html(ctx, page(ctx, made));
  };
}

// The picture that stands for an entry: its own, or the first one below it.
export function coverOf(lib, item, depth = 0) {
  if (pictureOf(item)) return item;
  if (item.kind === 'vergleich') {
    for (const pair of item.data.pairs ?? []) {
      const side = lib.get(pair?.after) ?? lib.get(pair?.before);
      if (side && pictureOf(side)) return side;
    }
  }
  if (depth > 3) return null;
  for (const child of lib.children(item.id)) {
    const found = coverOf(lib, child, depth + 1);
    if (found) return found;
  }
  return null;
}

// The entry with the picture of its cover. The label then tells where the picture comes from.
export function dressed(lib, item) {
  const cover = coverOf(lib, item);
  if (!cover || cover === item) return item;
  return { ...item, files: cover.files, origin: cover.origin };
}

export const urlsFor = (ctx, items, ...roles) => ctx.library.urls(pathsOf(items, ...roles));

export function below(lib, item) {
  const out = [];
  const walk = (id, depth) => {
    for (const child of lib.children(id)) {
      out.push(child);
      if (depth < 4) walk(child.id, depth + 1);
    }
  };
  walk(item.id, 0);
  return out;
}

// Where a link or picture inside a document points to.
export function resolvePath(lib, item, href) {
  if (typeof item.data?.path !== 'string') return null;
  const [path, hash] = href.split('#');
  if (!path) return null;
  const full = posix.normalize(posix.join(posix.dirname(item.data.path), path));
  const found = lib.byPath.get(full) ?? lib.byPath.get(posix.normalize(path));
  return found ? { item: found, hash } : null;
}

// Pictures of a document have to be signed before the text is written.
export function picturesIn(lib, item, body) {
  const out = [];
  for (const [, href] of String(body ?? '').matchAll(/!\[[^\]]*\]\(\s*<?([^)\s>]+)/g)) {
    let path = href;
    try { path = decodeURIComponent(href); } catch { /* keep it as it is */ }
    const found = resolvePath(lib, item, path);
    if (found && pictureOf(found.item)) out.push(found.item);
  }
  return [...new Set(out)];
}

export async function renderDocument(ctx, item, body, options = {}) {
  const pictures = picturesIn(ctx.lib, item, body);
  const urls = await ctx.library.urls(pathsOf(pictures, 'view'));
  return markdown(body, {
    ...options,
    link(href) {
      const found = resolvePath(ctx.lib, item, href);
      return found ? { href: `/i/${found.item.id}${found.hash ? `#a-${found.hash}` : ''}` } : null;
    },
    image(src, alt) {
      const found = resolvePath(ctx.lib, item, src);
      const picture = found && image(found.item, urls, { role: 'view' });
      return picture && h`<figure class="karte" data-id="${found.item.id}" data-rev="${found.item.rev}" data-fest><a class="karte-bild" href="/i/${found.item.id}" data-schau>${picture}</a><figcaption>${alt || found.item.title}</figcaption></figure>`;
    },
  });
}

export const searchBox = (placeholder) => h`<div class="werkzeug" data-nur-skript hidden>${icon('suche')}<input type="search" data-filtern placeholder="${placeholder}" aria-label="${placeholder}" autocomplete="off" enterkeyhint="search"></div>`;

// Keeps the other parts of an address when one filter changes.
// Version and approval as two lists, for galleries and approvals. Shows itself only when there is something to choose from.
export function narrow(ctx, items, { status: withStatus = true } = {}) {
  const [version, status] = [ctx.query.get('version'), withStatus && Object.hasOwn(STATUS, ctx.query.get('freigabe') ?? '') ? ctx.query.get('freigabe') : null];
  const versions = [...new Set(items.map((i) => i.version).filter(Boolean))].sort(compareVersions).reverse();
  const states = withStatus ? Object.keys(STATUS).filter((s) => items.some((i) => i.state.status === s)) : [];
  const used = [version, status].filter(Boolean).length;
  const keep = [...ctx.query].filter(([name]) => !['version', 'freigabe'].includes(name));
  const pick = (name, label, entries, on) => h`<label>${label}<select name="${name}" data-sofort><option value=""${!on && h` selected`}>Alle</option>${entries.map(([v, text]) => h`<option value="${v}"${v === on && h` selected`}>${text}</option>`)}</select></label>`;
  return {
    version, status,
    fits: (i) => (!version || i.version === version) && (!status || i.state.status === status),
    box: (used > 0 || versions.length > 1 || states.length > 1) && h`<details class="filter"${used > 0 && h` open`}><summary>${icon('filter')}Filter${used > 0 && h` <span class="zahl-leise">${used} aktiv</span>`}<span class="runter">${icon('runter')}</span></summary>
<form action="${ctx.url.pathname}">${keep.map(([name, value]) => h`<input type="hidden" name="${name}" value="${value}">`)}
${pick('version', 'Version', versions.map((v) => [v, v]), version)}${withStatus && pick('freigabe', 'Freigabe', states.map((s) => [s, STATUS[s]]), status)}
<button class="knopf klein" type="submit">Anwenden</button>${used > 0 && h`<a class="knopf klein" href="${withQuery(ctx, { version: null, freigabe: null })}">Zurücksetzen</a>`}</form></details>`,
  };
}

export function withQuery(ctx, changes) {
  const query = new URLSearchParams(ctx.query);
  for (const [name, value] of Object.entries(changes)) {
    if (value === null || value === '') query.delete(name);
    else query.set(name, value);
  }
  const text = query.toString();
  return `${ctx.url.pathname}${text ? `?${text}` : ''}`;
}
