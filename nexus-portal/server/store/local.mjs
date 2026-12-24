// Tables and files in a folder: for development and for the tests. One process at a time.
import { createHmac, randomBytes, timingSafeEqual } from 'node:crypto';
import { createReadStream } from 'node:fs';
import { mkdir, readFile, readdir, rename, rm, stat as fsStat, writeFile } from 'node:fs/promises';
import { dirname, join } from 'node:path';
import { Readable } from 'node:stream';
import { TABLES, MAX_FILE, PATH, StoreError, checkColumns, checkPaths, checkTable, checkWhere } from './schema.mjs';

const TYPES = {
  webp: 'image/webp', jpg: 'image/jpeg', jpeg: 'image/jpeg', png: 'image/png', mp4: 'video/mp4',
  csv: 'text/csv; charset=utf-8', json: 'application/json', txt: 'text/plain; charset=utf-8',
};

const isObject = (v) => v !== null && typeof v === 'object';

function compare(a, b) {
  if (a === b) return 0;
  // Empty values last, like "nulls last" in the database.
  if (a === null || a === undefined) return 1;
  if (b === null || b === undefined) return -1;
  return a < b ? -1 : 1;
}

function matches(row, entries) {
  return entries.every(([name, cond]) => {
    const value = row[name] ?? null;
    if (cond === null) return value === null;
    if (Array.isArray(cond)) return cond.includes(value);
    if (!isObject(cond)) return value === cond;
    if (value === null) return false;
    return Object.entries(cond).every(([op, other]) => {
      const c = compare(value, other);
      return op === 'gt' ? c > 0 : op === 'gte' ? c >= 0 : op === 'lt' ? c < 0 : op === 'lte' ? c <= 0 : c !== 0;
    });
  });
}

export async function createLocalStore(dir) {
  const tablesDir = join(dir, 'tables');
  const filesDir = join(dir, 'files');
  await mkdir(tablesDir, { recursive: true });
  await mkdir(filesDir, { recursive: true });

  const secretFile = join(dir, 'secret');
  let secret = await readFile(secretFile).catch(() => null);
  if (!secret) await writeFile(secretFile, (secret = randomBytes(32)));

  const data = {};
  for (const name of Object.keys(TABLES)) {
    const text = await readFile(join(tablesDir, `${name}.json`), 'utf8').catch(() => '[]');
    data[name] = JSON.parse(text);
  }

  const writing = {};
  const save = (table) => {
    const job = (writing[table] ?? Promise.resolve()).then(async () => {
      const target = join(tablesDir, `${table}.json`);
      const temp = `${target}.${process.pid}.tmp`;
      await writeFile(temp, JSON.stringify(data[table]));
      await rename(temp, target);
    });
    writing[table] = job.catch(() => {});
    return job;
  };

  const full = (table, row) => Object.fromEntries(TABLES[table].columns.map((c) => [c, structuredClone(row[c] ?? null)]));
  const sameKey = (table, a, b) => TABLES[table].key.every((k) => a[k] === b[k]);

  const checkRows = (table, rows) => {
    const { key } = checkTable(table);
    if (!Array.isArray(rows)) throw new StoreError('rows must be a list', 400);
    for (const row of rows) {
      checkColumns(table, Object.keys(row));
      for (const k of key) if (row[k] === undefined || row[k] === null) throw new StoreError(`${table}.${k} is missing`, 400);
    }
  };

  const sign = (verb, path, until) =>
    createHmac('sha256', secret).update(`${verb}\n${path}\n${until}`).digest('base64url');
  const signed = (verb, path, seconds) => {
    const until = Date.now() + Math.round(seconds * 1000);
    return `/lokal/${verb}/${path}?bis=${until}&s=${sign(verb, path, until)}`;
  };
  const allowed = (verb, path, query) => {
    const until = Number(query.get('bis'));
    const given = Buffer.from(query.get('s') ?? '');
    const wanted = Buffer.from(sign(verb, path, until));
    return until > Date.now() && given.length === wanted.length && timingSafeEqual(given, wanted);
  };

  const fileOf = (path) => join(filesDir, ...path.split('/'));

  async function serve(request, url) {
    const [, , verb, ...rest] = url.pathname.split('/');
    const path = rest.join('/');
    if (!PATH.test(path) || !allowed(verb, path, url.searchParams)) return new Response('Nicht erlaubt', { status: 403 });
    if (verb === 'hochladen' && request.method === 'PUT') {
      const bytes = Buffer.from(await request.arrayBuffer());
      if (bytes.length > MAX_FILE) return new Response('Zu groß', { status: 413 });
      await mkdir(dirname(fileOf(path)), { recursive: true });
      await writeFile(fileOf(path), bytes);
      return new Response(null, { status: 200 });
    }
    if (verb !== 'datei' || !['GET', 'HEAD'].includes(request.method)) return new Response('Nicht erlaubt', { status: 405 });
    const info = await fsStat(fileOf(path)).catch(() => null);
    if (!info) return new Response('Fehlt', { status: 404 });
    const headers = {
      'content-type': TYPES[path.split('.').pop()] ?? 'application/octet-stream',
      'cache-control': 'private, max-age=31536000, immutable',
      'accept-ranges': 'bytes',
      'x-content-type-options': 'nosniff',
    };
    // The same parameter as in Supabase: the browser saves the file instead of showing it.
    const name = url.searchParams.get('download');
    if (name) headers['content-disposition'] = `attachment; filename*=UTF-8''${encodeURIComponent(name)}`;
    const range = /^bytes=(\d*)-(\d*)$/.exec(request.headers.get('range') ?? '');
    let from = 0;
    let to = info.size - 1;
    let status = 200;
    if (range && (range[1] || range[2])) {
      from = range[1] ? Number(range[1]) : Math.max(0, info.size - Number(range[2]));
      if (range[1] && range[2]) to = Math.min(to, Number(range[2]));
      if (from > to) return new Response(null, { status: 416, headers: { 'content-range': `bytes */${info.size}` } });
      status = 206;
      headers['content-range'] = `bytes ${from}-${to}/${info.size}`;
    }
    headers['content-length'] = String(info.size ? to - from + 1 : 0);
    if (request.method === 'HEAD' || !info.size) return new Response(null, { status, headers });
    return new Response(Readable.toWeb(createReadStream(fileOf(path), { start: from, end: to })), { status, headers });
  }

  return {
    kind: 'local',
    mediaOrigin: null,
    serve,

    async select(table, { where, order, limit, columns } = {}) {
      checkTable(table);
      const entries = checkWhere(table, where);
      if (columns) checkColumns(table, columns);
      const sorting = (order ? [order].flat() : []).map((o) => (o.startsWith('-') ? [o.slice(1), -1] : [o, 1]));
      checkColumns(table, sorting.map(([name]) => name));
      let rows = data[table].filter((row) => matches(row, entries));
      if (sorting.length) {
        rows = rows.toSorted((a, b) => {
          for (const [name, dir2] of sorting) {
            const [x, y] = [a[name] ?? null, b[name] ?? null];
            if (x === null || y === null) { if (x !== y) return compare(x, y); continue; }
            const c = compare(x, y) * dir2;
            if (c) return c;
          }
          return 0;
        });
      }
      if (limit !== undefined) rows = rows.slice(0, limit);
      return rows.map((row) => {
        const all = full(table, row);
        return columns ? Object.fromEntries(columns.map((c) => [c, all[c]])) : all;
      });
    },

    async insert(table, rows) {
      checkRows(table, rows);
      for (const row of rows) {
        if (data[table].some((other) => sameKey(table, row, other))) throw new StoreError(`${table}: exists already`, 409);
      }
      const added = rows.map((row) => full(table, row));
      data[table].push(...added);
      await save(table);
      return structuredClone(added);
    },

    async upsert(table, rows) {
      checkRows(table, rows);
      if (checkTable(table).appendOnly) throw new StoreError(`${table} is only added to`, 400);
      const out = [];
      for (const row of rows) {
        const old = data[table].find((other) => sameKey(table, row, other));
        if (old) Object.assign(old, structuredClone(row));
        else data[table].push(full(table, row));
        out.push(full(table, old ?? data[table].at(-1)));
      }
      await save(table);
      return out;
    },

    async update(table, where, values) {
      const entries = checkWhere(table, where, { needed: true });
      checkColumns(table, Object.keys(values));
      if (checkTable(table).appendOnly) throw new StoreError(`${table} is only added to`, 400);
      const hit = data[table].filter((row) => matches(row, entries));
      for (const row of hit) Object.assign(row, structuredClone(values));
      if (hit.length) await save(table);
      return hit.map((row) => full(table, row));
    },

    async remove(table, where) {
      const entries = checkWhere(table, where, { needed: true });
      if (checkTable(table).appendOnly) throw new StoreError(`${table} is only added to`, 400);
      const gone = data[table].filter((row) => matches(row, entries));
      if (gone.length) {
        data[table] = data[table].filter((row) => !gone.includes(row));
        await save(table);
      }
      return gone.map((row) => full(table, row));
    },

    async signUploads(paths) {
      return checkPaths(paths).map((path) => ({
        path,
        url: signed('hochladen', path, 2 * 3600),
        headers: { 'content-type': (TYPES[path.split('.').pop()] ?? 'application/octet-stream').split(';')[0] },
      }));
    },

    async signUrls(paths, seconds) {
      return Object.fromEntries(checkPaths(paths).map((path) => [path, signed('datei', path, seconds)]));
    },

    async stat(paths) {
      const out = {};
      for (const path of checkPaths(paths)) {
        const info = await fsStat(fileOf(path)).catch(() => null);
        if (info) out[path] = info.size;
      }
      return out;
    },

    async deleteFiles(paths) {
      for (const path of checkPaths(paths)) await rm(fileOf(path), { force: true });
    },

    async usage() {
      let files = 0;
      let bytes = 0;
      for (const entry of await readdir(filesDir, { recursive: true, withFileTypes: true })) {
        if (!entry.isFile()) continue;
        files += 1;
        bytes += (await fsStat(join(entry.parentPath, entry.name))).size;
      }
      let database = 0;
      for (const name of await readdir(tablesDir)) database += (await fsStat(join(tablesDir, name))).size;
      return { files, bytes, database };
    },

    // The file behind a signed address, for review packs.
    async open(link) {
      const url = new URL(link, 'http://lokal');
      return serve(new Request(url), url);
    },

    // Waits until everything is on the disk.
    async close() {
      await Promise.all(Object.values(writing));
    },
  };
}
