// The tables both stores know. The edge function carries the same list, a test compares the three places
// (here, index.ts, 0001_portal.sql).

export const TABLES = {
  np_items: {
    key: ['id'],
    columns: ['id', 'section', 'kind', 'title', 'summary', 'body', 'tags', 'origin', 'stage', 'maturity', 'version',
      'parent', 'sort', 'data', 'rev', 'captured_at', 'created_at', 'updated_at', 'removed_at'],
  },
  np_revs: {
    key: ['item', 'rev'],
    columns: ['item', 'rev', 'sha', 'version', 'files', 'content', 'note', 'created_at'],
  },
  np_reviews: {
    key: ['id'],
    columns: ['id', 'item', 'rev', 'status', 'text', 'spot', 'by', 'created_at'],
    appendOnly: true,
  },
  np_marks: { key: ['item', 'kind'], columns: ['item', 'kind', 'created_at'] },
  np_packs: {
    key: ['token'],
    columns: ['token', 'title', 'text', 'items', 'created_at', 'expires_at', 'revoked_at', 'opened', 'last_opened'],
  },
  np_devices: {
    key: ['id'],
    columns: ['id', 'name', 'token_sha', 'via', 'created_at', 'last_seen', 'revoked_at'],
  },
  np_pairs: { key: ['code_sha'], columns: ['code_sha', 'created_at', 'expires_at', 'used_at', 'device'] },
  np_settings: { key: ['key'], columns: ['key', 'value', 'updated_at'] },
  np_runs: {
    key: ['id'],
    columns: ['id', 'started_at', 'finished_at', 'created', 'revised', 'updated', 'unchanged', 'uploads', 'bytes', 'errors'],
  },
  np_tries: { key: ['id'], columns: ['id', 'who', 'at', 'ok'] },
  np_links: { key: ['path'], columns: ['path', 'url', 'expires_at'] },
  np_traffic: { key: ['id'], columns: ['id', 'month', 'bytes', 'updated_at'] },
};

export const OPERATORS = ['gt', 'gte', 'lt', 'lte', 'neq'];
export const MAX_IN = 200;
export const MAX_FILE = 50 * 1024 * 1024;

// <16 hex>/<role>.<ending>, nothing else ever reaches the storage.
export const PATH = /^[0-9a-f]{16}\/[a-z]{1,16}\.[a-z0-9]{2,5}$/;

export class StoreError extends Error {
  constructor(message, status = 500) {
    super(message);
    this.name = 'StoreError';
    this.status = status;
  }
}

export function checkTable(table) {
  if (!Object.hasOwn(TABLES, table)) throw new StoreError(`unknown table ${table}`, 400);
  return TABLES[table];
}

export function checkColumns(table, names) {
  const { columns } = checkTable(table);
  for (const name of names) if (!columns.includes(name)) throw new StoreError(`unknown column ${table}.${name}`, 400);
}

export function checkWhere(table, where, { needed = false } = {}) {
  const entries = Object.entries(where ?? {});
  checkColumns(table, entries.map(([name]) => name));
  if (needed && !entries.length) throw new StoreError('a condition is needed', 400);
  for (const [name, cond] of entries) {
    if (Array.isArray(cond)) {
      if (cond.length > MAX_IN) throw new StoreError(`more than ${MAX_IN} values for ${name}`, 400);
      if (cond.some((v) => v === null || typeof v === 'object')) throw new StoreError(`bad value for ${name}`, 400);
    } else if (cond !== null && typeof cond === 'object') {
      const ops = Object.entries(cond);
      if (!ops.length) throw new StoreError(`bad condition for ${name}`, 400);
      for (const [op, value] of ops) {
        if (!OPERATORS.includes(op)) throw new StoreError(`unknown operator ${op}`, 400);
        if (value === null || typeof value === 'object') throw new StoreError(`bad value for ${name}`, 400);
      }
    } else if (cond === undefined) {
      throw new StoreError(`undefined condition for ${name}`, 400);
    }
  }
  return entries;
}

export function checkPaths(paths) {
  if (!Array.isArray(paths)) throw new StoreError('paths must be a list', 400);
  for (const path of paths) if (typeof path !== 'string' || !PATH.test(path)) throw new StoreError('bad path', 400);
  return paths;
}
