// The edge function itself, asked directly: it is the only door to the data.
import assert from 'node:assert/strict';
import { beforeEach, describe, mock, test } from 'node:test';
import { createHandler } from '../supabase/functions/nexus-gateway/index.ts';
import { openStore, sha } from './helfer.mjs';

describe('gateway door', () => {
  let at;
  beforeEach(async () => { at = await openStore('gateway'); at.supabase.requests.length = 0; });
  const ask = async (body, { key = at.doorKey, method = 'POST', headers = {} } = {}) => {
    const response = await at.door(new Request(at.doorUrl, {
      method, headers: { ...(key === null ? {} : { authorization: `Bearer ${key}` }), ...headers },
      body: method === 'POST' ? (typeof body === 'string' ? body : JSON.stringify(body)) : undefined,
    }));
    return { status: response.status, ...(await response.json()) };
  };
  const select = { op: 'select', table: 'np_items' };

  test('nobody enters without the right key, and nothing but the lock is read for it', async () => {
    for (const key of [null, '', 'kurz', `${at.doorKey}x`, at.doorKey.slice(0, -1), at.doorKey.toUpperCase(), at.supabase.serviceKey, sha(at.doorKey)]) {
      assert.equal((await ask(select, { key })).status, 401, String(key));
    }
    assert.equal((await ask(select, { key: null, headers: { apikey: at.doorKey } })).status, 401);
    assert.deepEqual([...new Set(at.supabase.requests)], ['GET /rest/v1/np_gateway']);
    assert.equal((await ask(select)).status, 200);
    assert.equal((await ask(null, { method: 'GET' })).status, 405);
  });

  test('without a stored key the door stays shut', async () => {
    at.supabase.tables.np_gateway.length = 0;
    assert.equal((await ask(select)).status, 401);
    at.supabase.tables.np_gateway.push({ id: true, key_sha256: 'kein hash' });
    assert.equal((await ask(select)).status, 401);
  });

  test('a changed key counts after a minute at the latest', async () => {
    const start = Date.now();
    mock.timers.enable({ apis: ['Date'], now: start });
    try {
      assert.equal((await ask(select)).status, 200);
      at.supabase.tables.np_gateway[0].key_sha256 = sha('ein ganz anderer schluessel');
      mock.timers.setTime(start + 61_000);
      assert.equal((await ask(select)).status, 401);
      assert.equal((await ask(select, { key: 'ein ganz anderer schluessel' })).status, 200);
    } finally { mock.timers.reset(); }
  });

  test('only the listed tables, columns, operators and operations', async () => {
    const refused = [
      { op: 'select', table: 'np_gateway' }, { op: 'select', table: 'auth.users' }, { op: 'select', table: '../rpc/np_usage' }, { op: 'select' },
      { op: 'select', table: 'toString' }, { op: 'constructor' }, { op: 'sql', text: 'select 1' }, {},
      { ...select, columns: ['id', 'data->>secret'] }, { ...select, columns: 'id' }, { ...select, columns: ['*'] },
      { ...select, order: ['id.desc,(select 1)'] }, { ...select, limit: 'x' }, { ...select, limit: -1 },
      { ...select, where: { or: '(id.eq.a)' } }, { ...select, where: { id: { like: '*' } } }, { ...select, where: { id: {} } }, { ...select, where: { id: { gt: { a: 1 } } } },
      { ...select, where: ['id'] }, { ...select, where: { id: Array(201).fill('a') } },
      { op: 'insert', table: 'np_items', rows: [{ id: 'a', evil: 1 }] }, { op: 'insert', table: 'np_items', rows: [] }, { op: 'insert', table: 'np_items', rows: [{ title: 'x' }] },
      { op: 'upsert', table: 'np_reviews', rows: [{ id: 'a' }] }, { op: 'update', table: 'np_reviews', where: { id: 'a' }, values: { status: null } }, { op: 'remove', table: 'np_reviews', where: { id: 'a' } },
      { op: 'update', table: 'np_items', values: { title: 'x' } }, { op: 'update', table: 'np_items', where: {}, values: { title: 'x' } }, { op: 'update', table: 'np_items', where: { id: 'a' }, values: {} },
      { op: 'remove', table: 'np_items' }, { op: 'remove', table: 'np_items', where: {} },
      { op: 'signUrls', paths: ['../../np_items'], seconds: 60 }, { op: 'signUrls', paths: ['0123456789abcdef/view.webp'], seconds: 86401 }, { op: 'signUrls', paths: ['0123456789abcdef/view.webp'], seconds: 'x' },
      { op: 'signUploads', paths: ['a/b'] }, { op: 'stat', paths: 'x' }, { op: 'deleteFiles', paths: [''] }, { op: 'deleteFiles', paths: Array(101).fill('0123456789abcdef/view.webp') },
    ];
    for (const body of refused) assert.equal((await ask(body)).status, 400, JSON.stringify(body).slice(0, 120));
    assert.equal((await ask('kein json')).status, 400);
    assert.deepEqual([...new Set(at.supabase.requests)], ['GET /rest/v1/np_gateway'], 'none of them reached the database');
  });

  test('values stay values', async () => {
    const odd = '*,removed_at)&select=*&or=(id.not.is.null';
    await ask({ op: 'insert', table: 'np_items', rows: [{ id: 'a', section: 's', kind: 'k', title: odd }, { id: 'b', section: 's', kind: 'k', title: 'b' }] });
    assert.deepEqual((await ask({ ...select, where: { title: odd }, columns: ['id'] })).data, [{ id: 'a' }]);
    assert.deepEqual((await ask({ ...select, where: { title: [odd, 'c")'] }, columns: ['id'] })).data, [{ id: 'a' }]);
  });

  test('errors say nothing about the inside', async () => {
    const quiet = mock.method(console, 'error', () => {});
    try {
      const door = createHandler({ url: at.supabase.url, serviceKey: at.supabase.serviceKey, fetch: (u, i) => (String(u).includes('np_items') ? Promise.resolve(new Response('{"message":"password for postgres"}', { status: 500 })) : at.supabase.fetch(u, i)) });
      const response = await door(new Request(at.doorUrl, { method: 'POST', headers: { authorization: `Bearer ${at.doorKey}` }, body: JSON.stringify(select) }));
      assert.equal(response.status, 502);
      assert.doesNotMatch(await response.text(), /postgres|dienst/);
    } finally { quiet.mock.restore(); }
  });

  test('too large a body is refused', async () => {
    assert.equal((await ask({ op: 'insert', table: 'np_items', rows: [{ id: 'a', body: 'x'.repeat(6 * 1024 * 1024) }] })).status, 413);
  });
});
