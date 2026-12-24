// One picture of all contents without their long texts, kept in memory and read again only when something changed.
import { randomBytes } from 'node:crypto';
import { posix } from 'node:path';
import { TABLES, MAX_IN } from './store/schema.mjs';
import { statusOf } from './status.mjs';

const without = (table, ...names) => TABLES[table].columns.filter((c) => !names.includes(c));
const ITEM_COLUMNS = without('np_items', 'body');
const REV_COLUMNS = without('np_revs', 'content');

const LINK_SECONDS = 24 * 3600;
const LINK_REST = 6 * 3600_000;

export async function selectIn(store, table, column, values, options = {}) {
  const unique = [...new Set(values)];
  const parts = [];
  for (let i = 0; i < unique.length; i += MAX_IN) {
    parts.push(store.select(table, { ...options, where: { ...options.where, [column]: unique.slice(i, i + MAX_IN) } }));
  }
  return (await Promise.all(parts)).flat();
}

function group(rows, name) {
  const out = new Map();
  for (const row of rows) {
    if (!out.has(row[name])) out.set(row[name], []);
    out.get(row[name]).push(row);
  }
  return out;
}

const bySort = (a, b) => (a.sort ?? 1e9) - (b.sort ?? 1e9) || a.title.localeCompare(b.title, 'de', { numeric: true });

function build(rows, revs, reviews, marks) {
  const revsOf = group(revs.sort((a, b) => a.rev - b.rev), 'item');
  const reviewsOf = group(reviews.sort((a, b) => Date.parse(a.created_at) - Date.parse(b.created_at)), 'item');
  const marked = { favorit: new Set(), spaeter: new Set() };
  for (const mark of marks) marked[mark.kind]?.add(mark.item);

  const all = new Map();
  for (const row of rows) {
    // A revision above item.rev comes from a commit that broke off, nobody has seen it.
    const own = (revsOf.get(row.id) ?? []).filter((r) => r.rev <= row.rev);
    const current = own.at(-1);
    const notes = reviewsOf.get(row.id) ?? [];
    all.set(row.id, {
      ...row,
      tags: row.tags ?? [],
      data: row.data ?? {},
      revs: own,
      reviews: notes,
      files: Object.fromEntries((current?.files ?? []).map((f) => [f.role, f])),
      revised_at: current?.created_at ?? row.updated_at,
      state: statusOf(row.rev, notes),
      favorit: marked.favorit.has(row.id),
      spaeter: marked.spaeter.has(row.id),
    });
  }
  const items = [...all.values()].filter((i) => !i.removed_at).sort(bySort);
  const children = group(items.filter((i) => i.parent), 'parent');
  const byPath = new Map(items.filter((i) => typeof i.data.path === 'string').map((i) => [posix.normalize(i.data.path), i]));
  return {
    items,
    all,
    byPath,
    get: (id) => { const item = all.get(id); return item && !item.removed_at ? item : null; },
    children: (id) => children.get(id) ?? [],
    section: (...names) => items.filter((i) => names.includes(i.section)),
    // Tests and measurements count from when they were taken, not from when they arrived here.
    taken: (list) => list.toSorted((a, b) => Date.parse(b.captured_at ?? b.revised_at) - Date.parse(a.captured_at ?? a.revised_at) || bySort(a, b)),
    newest: (list) => list.toSorted((a, b) => Date.parse(b.revised_at) - Date.parse(a.revised_at) || bySort(a, b)),
  };
}

export function createLibrary(store) {
  let cached = null;
  let texts = null;
  const links = new Map();

  return {
    async settings() {
      return Object.fromEntries((await store.select('np_settings')).map((row) => [row.key, row.value]));
    },

    async setting(key, value) {
      await store.upsert('np_settings', [{ key, value, updated_at: new Date().toISOString() }]);
    },

    // Every change of contents, reviews or marks calls this. Other instances see the new stamp with their next request.
    async touch() {
      await this.setting('stamp', randomBytes(9).toString('base64url'));
    },

    async read(stamp = null) {
      if (cached?.stamp === stamp) return cached.value;
      const value = Promise.all([
        store.select('np_items', { columns: ITEM_COLUMNS }),
        store.select('np_revs', { columns: REV_COLUMNS }),
        store.select('np_reviews'),
        store.select('np_marks'),
      ]).then((parts) => build(...parts));
      cached = { stamp, value };
      value.catch(() => { if (cached?.value === value) cached = null; });
      return value;
    },

    // What exactly this revision said: title, text, values, files.
    async revision(item, rev) {
      const [row] = await store.select('np_revs', { where: { item, rev } });
      return row ?? null;
    },

    // pairs: [{item, rev}] -> Map "item@rev" -> row
    async revisions(pairs) {
      const rows = await selectIn(store, 'np_revs', 'item', pairs.map((p) => p.item));
      const wanted = new Set(pairs.map((p) => `${p.item}@${p.rev}`));
      return new Map(rows.map((r) => [`${r.item}@${r.rev}`, r]).filter(([key]) => wanted.has(key)));
    },

    // All revisions of some items with their values, for the history.
    async histories(ids) {
      const rows = ids.length ? await selectIn(store, 'np_revs', 'item', ids) : [];
      return rows.sort((a, b) => Date.parse(a.created_at) - Date.parse(b.created_at));
    },

    async texts(stamp = null) {
      if (texts?.stamp !== stamp) {
        const rows = await store.select('np_items', { columns: ['id', 'body'], where: { removed_at: null } });
        texts = { stamp, value: new Map(rows.filter((r) => r.body).map((r) => [r.id, r.body])) };
      }
      return texts.value;
    },

    // Signed addresses. The same picture keeps its address for most of a day, so the browser does not load it again and the
    // free amount of traffic lasts longer.
    async urls(paths) {
      const now = Date.now();
      const good = (entry) => entry && Date.parse(entry.expires_at) - now > LINK_REST;
      const unique = [...new Set(paths.filter(Boolean))];
      let missing = unique.filter((path) => !good(links.get(path)));
      if (missing.length) {
        for (const row of await selectIn(store, 'np_links', 'path', missing)) if (good(row)) links.set(row.path, row);
        missing = missing.filter((path) => !good(links.get(path)));
      }
      if (missing.length) {
        const signed = await store.signUrls(missing, LINK_SECONDS);
        const expires_at = new Date(now + LINK_SECONDS * 1000).toISOString();
        const rows = Object.entries(signed).map(([path, url]) => ({ path, url, expires_at }));
        for (const row of rows) links.set(row.path, row);
        for (let i = 0; i < rows.length; i += 200) await store.upsert('np_links', rows.slice(i, i + 200));
      }
      return Object.fromEntries(unique.map((path) => [path, links.get(path)?.url]).filter(([, url]) => url));
    },
  };
}
