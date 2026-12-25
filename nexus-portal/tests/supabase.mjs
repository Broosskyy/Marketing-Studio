// Stands in for Supabase in the tests: as much of PostgREST and of the storage API as the edge function uses, in memory.
// It behaves like the real ones where that matters: times come back as +00:00, jsonb loses the order of its keys, a double
// key answers 409, a signed address needs its token.
import { TABLES } from '../server/store/schema.mjs';

const JSONB = new Set(['tags', 'data', 'files', 'content', 'spot', 'items', 'value', 'errors']);
const TIME = /_at$|^at$|^last_/;
const ISO = /^\d{4}-\d\d-\d\dT[\d:.]+(Z|\+00:00)$/;

const jsonb = (v) => (Array.isArray(v) ? v.map(jsonb) : v && typeof v === 'object'
  ? Object.fromEntries(Object.keys(v).sort((a, b) => a.length - b.length || (a < b ? -1 : 1)).map((k) => [k, jsonb(v[k])])) : v);

const answer = (status, body) => new Response(body === undefined ? null : JSON.stringify(body), { status, headers: { 'content-type': 'application/json' } });

export function createSupabase({ url = 'https://beispiel.test', serviceKey = 'dienst', keySha }) {
  const tables = Object.fromEntries(Object.keys(TABLES).map((name) => [name, []]));
  tables.np_gateway = [{ id: true, key_sha256: keySha }];
  const files = new Map();
  const requests = [];

  const store = (name, value) => (value === null || value === undefined ? null : JSONB.has(name) ? jsonb(value)
    : TIME.test(name) ? new Date(value).toISOString().replace(/\.?0*Z$/, '+00:00') : value);

  const scalar = (name, value) => (typeof value === 'string' && (TIME.test(name) || ISO.test(value)) ? Date.parse(value) : value);
  const typed = (name, text, sample) => (TIME.test(name) ? Date.parse(text) : typeof sample === 'number' ? Number(text) : typeof sample === 'boolean' ? text === 'true' : text);

  function list(text) {
    const out = [];
    const body = text.slice(1, -1);
    for (const [, quoted] of body.matchAll(/"((?:[^"\\]|\\.)*)"(?:,|$)/g)) out.push(quoted.replace(/\\(.)/g, '$1'));
    return out;
  }

  function where(params) {
    const tests = [];
    for (const [name, cond] of params) {
      if (['select', 'order', 'limit', 'offset', 'on_conflict'].includes(name)) continue;
      const at = cond.indexOf('.');
      const [op, rest] = [cond.slice(0, at), cond.slice(at + 1)];
      tests.push((row) => {
        const have = row[name];
        if (op === 'is') return have === null;
        if (have === null) return false;
        const value = scalar(name, have);
        if (op === 'in') return list(rest).some((v) => typed(name, v, value) === value);
        const other = typed(name, rest, value);
        return { eq: value === other, neq: value !== other, gt: value > other, gte: value >= other, lt: value < other, lte: value <= other }[op];
      });
    }
    return (row) => tests.every((t) => t(row));
  }

  function sorted(rows, order) {
    const rules = (order ?? '').split(',').filter(Boolean).map((r) => r.split('.'));
    return rows.toSorted((a, b) => {
      for (const [name, dir, nulls] of rules) {
        if (nulls !== 'nullslast') throw new Error('nulls must be last');
        const [x, y] = [scalar(name, a[name]), scalar(name, b[name])];
        if (x === y) continue;
        if (x === null) return 1;
        if (y === null) return -1;
        return (x < y ? -1 : 1) * (dir === 'desc' ? -1 : 1);
      }
      return 0;
    });
  }

  function rest(method, name, params, body) {
    if (!tables[name]) return answer(404, { message: 'relation does not exist' });
    const columns = [...(TABLES[name]?.columns ?? ['id', 'key_sha256'])];
    if (method === 'GET') {
      const from = Number(params.get('offset') ?? 0);
      const rows = sorted(tables[name].filter(where(params)), params.get('order')).slice(from, from + Math.min(1000, Number(params.get('limit') ?? 1000)));
      const names = params.get('select') === '*' ? columns : params.get('select').split(',');
      return answer(200, rows.map((row) => Object.fromEntries(names.map((c) => [c, row[c]]))));
    }
    if (method === 'POST') {
      const shapes = new Set(body.map((row) => Object.keys(row).sort().join()));
      if (shapes.size > 1) return answer(400, { message: 'All object keys must match' });
      const key = TABLES[name].key;
      const merge = params.get('on_conflict') === key.join(',');
      const same = (a, b) => key.every((k) => a[k] === b[k]);
      if (!merge && body.some((row) => tables[name].some((other) => same(row, other)))) return answer(409, { message: 'duplicate key' });
      return answer(201, body.map((row) => {
        const values = Object.fromEntries(Object.entries(row).map(([c, v]) => [c, store(c, v)]));
        let target = tables[name].find((other) => same(row, other));
        if (target) Object.assign(target, values);
        else tables[name].push(target = { ...Object.fromEntries(columns.map((c) => [c, null])), ...values });
        return { ...target };
      }));
    }
    const hit = tables[name].filter(where(params));
    if (method === 'PATCH') for (const row of hit) for (const [c, v] of Object.entries(body)) row[c] = store(c, v);
    if (method === 'DELETE') tables[name] = tables[name].filter((row) => !hit.includes(row));
    return answer(200, hit.map((row) => ({ ...row })));
  }

  async function fetch(input, init = {}) {
    const request = new Request(input, init);
    const at = new URL(request.url);
    requests.push(`${request.method} ${at.pathname}`);
    if (at.origin !== url) throw new Error(`unexpected address ${at.origin}`);

    // What a browser or the tool reaches with a signed address, without the service key.
    const signed = /^\/storage\/v1\/object\/(upload\/)?sign\/nexus-media\/(.+)$/.exec(at.pathname);
    if (signed && at.searchParams.has('token')) {
      const [, up, path] = signed;
      if (at.searchParams.get('token') !== `${up ? 'hoch' : 'lies'}-${path}`) return answer(400, { message: 'invalid signature' });
      if (up && request.method === 'PUT') { files.set(path, { type: request.headers.get('content-type'), body: Buffer.from(await request.arrayBuffer()) }); return answer(200, { Key: path }); }
      const file = files.get(path);
      return file ? new Response(file.body, { headers: { 'content-type': file.type, 'content-length': String(file.body.length) } }) : answer(400, { message: 'not found' });
    }

    if (request.headers.get('apikey') !== serviceKey || request.headers.get('authorization') !== `Bearer ${serviceKey}`) return answer(401, { message: 'no key' });
    const text = await request.text();
    const body = text ? JSON.parse(text) : undefined;
    if (at.pathname === '/rest/v1/rpc/np_stat') return answer(200, body.paths.filter((p) => files.has(p)).map((p) => ({ path: p, bytes: files.get(p).body.length })));
    if (at.pathname === '/rest/v1/rpc/np_usage') return answer(200, [{ files: files.size, bytes: [...files.values()].reduce((n, f) => n + f.body.length, 0), database: 4096 }]);
    const table = /^\/rest\/v1\/(\w+)$/.exec(at.pathname)?.[1];
    if (table) return rest(request.method, table, at.searchParams, body);
    if (signed?.[1]) return answer(200, { url: `/object/upload/sign/nexus-media/${signed[2]}?token=hoch-${signed[2]}` });
    if (at.pathname === '/storage/v1/object/sign/nexus-media') {
      return answer(200, body.paths.map((path) => (files.has(path) ? { path, error: null, signedURL: `/object/sign/nexus-media/${path}?token=lies-${path}` } : { path, error: 'Either the object does not exist or you do not have access to it', signedURL: null })));
    }
    if (at.pathname === '/storage/v1/object/nexus-media' && request.method === 'DELETE') { for (const p of body.prefixes) files.delete(p); return answer(200, []); }
    return answer(404, { message: 'unknown' });
  }

  return { url, serviceKey, fetch, tables, files, requests };
}
