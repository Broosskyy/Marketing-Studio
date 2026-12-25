// Speaks with the edge function nexus-gateway. Same interface as local.mjs, checked by the same tests.
import { StoreError, checkColumns, checkPaths, checkTable, checkWhere } from './schema.mjs';

const REPEATABLE = new Set(['select', 'upsert', 'signUploads', 'signUrls', 'stat', 'usage', 'deleteFiles']);

export function createGatewayStore({ url, key, fetch: send = globalThis.fetch, timeout = 20000 }) {
  if (!url || !key) throw new StoreError('NEXUS_GATEWAY_URL and NEXUS_GATEWAY_KEY are needed');
  const origin = new URL(url).origin;

  async function call(op, body) {
    let last;
    for (let attempt = 0; attempt < (REPEATABLE.has(op) ? 3 : 1); attempt += 1) {
      if (attempt) await new Promise((done) => setTimeout(done, 150 * 3 ** (attempt - 1)));
      let response;
      try {
        response = await send(url, {
          method: 'POST',
          headers: { authorization: `Bearer ${key}`, 'content-type': 'application/json' },
          body: JSON.stringify({ op, ...body }),
          signal: AbortSignal.timeout(timeout),
        });
      } catch (error) {
        last = new StoreError(`gateway not reachable: ${error.name}`, 503);
        continue;
      }
      const answer = await response.json().catch(() => null);
      if (response.ok && answer) return answer.data;
      last = new StoreError(`gateway ${op}: ${answer?.error ?? response.status}`, response.status);
      if (response.status < 500) throw last;
    }
    throw last;
  }

  const rowsOk = (table, rows) => {
    const { key: keys } = checkTable(table);
    if (!Array.isArray(rows)) throw new StoreError('rows must be a list', 400);
    for (const row of rows) {
      checkColumns(table, Object.keys(row));
      for (const k of keys) if (row[k] === undefined || row[k] === null) throw new StoreError(`${table}.${k} is missing`, 400);
    }
  };
  // The database writes 2026-12-25T10:00:00.5+00:00, the portal uses toISOString() everywhere.
  const TIME = /_at$|^at$|^last_/;
  const tidy = (rows) => rows.map((row) => Object.fromEntries(Object.entries(row).map(([name, value]) =>
    [name, typeof value === 'string' && TIME.test(name) ? new Date(value).toISOString() : value])));
  const chunks = (list, size) => Array.from({ length: Math.ceil(list.length / size) }, (_, i) => list.slice(i * size, (i + 1) * size));
  const absolute = (path) => (path.startsWith('/') ? origin + path : path);

  return {
    kind: 'gateway',
    mediaOrigin: origin,

    async select(table, { where, order, limit, columns } = {}) {
      checkTable(table);
      checkWhere(table, where);
      if (columns) checkColumns(table, columns);
      const sorting = order ? [order].flat() : undefined;
      if (sorting) checkColumns(table, sorting.map((o) => o.replace(/^-/, '')));
      return tidy(await call('select', { table, where: where ?? {}, order: sorting, limit, columns }));
    },
    async insert(table, rows) {
      rowsOk(table, rows);
      return rows.length ? tidy(await call('insert', { table, rows })) : [];
    },
    async upsert(table, rows) {
      rowsOk(table, rows);
      if (checkTable(table).appendOnly) throw new StoreError(`${table} is only added to`, 400);
      return rows.length ? tidy(await call('upsert', { table, rows })) : [];
    },
    async update(table, where, values) {
      checkWhere(table, where, { needed: true });
      checkColumns(table, Object.keys(values));
      if (checkTable(table).appendOnly) throw new StoreError(`${table} is only added to`, 400);
      return tidy(await call('update', { table, where, values }));
    },
    async remove(table, where) {
      checkWhere(table, where, { needed: true });
      if (checkTable(table).appendOnly) throw new StoreError(`${table} is only added to`, 400);
      return tidy(await call('remove', { table, where }));
    },
    async signUploads(paths) {
      const parts = await Promise.all(chunks(checkPaths(paths), 100).map((part) => call('signUploads', { paths: part })));
      return parts.flat().map((entry) => ({ ...entry, url: absolute(entry.url) }));
    },
    async signUrls(paths, seconds) {
      const parts = await Promise.all(chunks(checkPaths(paths), 200).map((part) => call('signUrls', { paths: part, seconds })));
      return Object.fromEntries(Object.entries(Object.assign({}, ...parts)).map(([path, link]) => [path, absolute(link)]));
    },
    async stat(paths) {
      const parts = await Promise.all(chunks(checkPaths(paths), 500).map((part) => call('stat', { paths: part })));
      return Object.assign({}, ...parts);
    },
    async deleteFiles(paths) {
      for (const part of chunks(checkPaths(paths), 100)) await call('deleteFiles', { paths: part });
    },
    async usage() {
      return call('usage', {});
    },
    async open(link) {
      try {
        return await send(link, { signal: AbortSignal.timeout(timeout) });
      } catch (error) {
        throw new StoreError(`file not reachable: ${error.name}`, 503);
      }
    },
    async close() {},
  };
}
