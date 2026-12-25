// Things that have to stay in step with each other.
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { readFileSync, readdirSync } from 'node:fs';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { TABLES, MAX_FILE } from '../server/store/schema.mjs';
import { BUCKET, TABLES as DOOR } from '../supabase/functions/nexus-gateway/index.ts';

const root = new URL('../', import.meta.url);
const read = (name) => readFileSync(new URL(name, root), 'utf8');
const all = (folder, ending) => readdirSync(new URL(folder, root), { recursive: true }).map((n) => `${folder}${String(n).replaceAll('\\', '/')}`).filter((n) => n.endsWith(ending));
const sql = read('supabase/migrations/0001_portal.sql');

test('portal, edge function and database know the same tables, columns and keys', () => {
  assert.deepEqual(DOOR, TABLES);
  const found = {};
  for (const [, name, body] of sql.matchAll(/create table if not exists public\.(np_\w+) \(\n([\s\S]*?)\n\);/g)) {
    const columns = [...body.matchAll(/^ {2}([a-z_0-9]+)\s+(?:text|jsonb|integer|bigint|boolean|double precision|timestamptz)\b/gm)].map((m) => m[1]);
    const key = /^ {2}primary key \(([^)]+)\)/m.exec(body)?.[1].split(', ') ?? [/^ {2}([a-z_0-9]+)\s.*primary key/m.exec(body)[1]];
    found[name] = { key, columns };
  }
  const { np_gateway: lock, ...rest } = found;
  assert.deepEqual(rest, Object.fromEntries(Object.entries(TABLES).map(([name, { key, columns }]) => [name, { key, columns }])));
  assert.ok(lock && !('np_gateway' in DOOR), 'the lock is not behind its own door');
});

test('row level security on every table, no policy, private bucket', () => {
  const locked = /foreach t in array array\[([\s\S]*?)\]/.exec(sql)[1].match(/np_\w+/g).sort();
  assert.deepEqual(locked, [...Object.keys(TABLES), 'np_gateway'].sort());
  assert.match(sql, /enable row level security/);
  assert.doesNotMatch(sql, /create policy|to anon|to authenticated|disable row level/i);
  assert.match(sql, new RegExp(`'${BUCKET}', '${BUCKET}', false, ${MAX_FILE},`));
  assert.match(sql, /set public = false/);
});

test('the list of static files is up to date', () => {
  execFileSync(process.execPath, [fileURLToPath(new URL('tools/assets.mjs', root)), '--check']);
});

test('every symbol that is used exists', () => {
  const there = new Set([...read('public/static/symbole.svg').matchAll(/<symbol[^>]* id="([^"]+)"/g)].map((m) => m[1]));
  assert.ok(there.size > 40);
  for (const name of [...all('server/', '.mjs'), ...all('public/static/', '.js')]) {
    for (const [, used] of read(name).matchAll(/\bicon\('([a-z_0-9]+)'/g)) assert.ok(there.has(used), `${name}: ${used}`);
  }
});

test('no inline style, no inline handler, no foreign address in the pages', () => {
  for (const name of all('server/', '.mjs')) {
    const code = read(name);
    assert.doesNotMatch(code, /<[a-z]+[^>`]*\sstyle="/, name);
    assert.doesNotMatch(code, /<[a-z]+[^>`]*\son[a-z]+="/, name);
    for (const [, host] of code.matchAll(/https?:\/\/([a-z0-9.-]+)/g)) assert.ok(['schema.org', 'lokal'].includes(host), `${name}: ${host}`);
  }
  assert.doesNotMatch(read('public/static/portal.css'), /url\(["']?(https?:)?\/\//);
});

test('nothing private in the public repository', () => {
  const files = ['api/', 'server/', 'public/static/', 'supabase/', 'tests/', 'tools/'].flatMap((f) => ['.mjs', '.js', '.ts', '.sql', '.css', '.json'].flatMap((e) => all(f, e)));
  assert.ok(files.length > 30);
  for (const name of [...files, 'README.md', 'ARCHITEKTUR.md', 'vercel.json', 'dev.mjs', 'package.json']) {
    const text = read(name);
    assert.doesNotMatch(text, /[A-Z]:[\\/](?:Users|Nexus)/i, `${name}: a path of a PC`);
    assert.doesNotMatch(text, /[\w.+-]+@(?!example)[\w-]+\.(?:com|de|net|org)\b/, `${name}: an address of a person`);
    assert.doesNotMatch(text, /[a-z]{20}\.supabase\.co|eyJ[A-Za-z0-9_-]{20,}|sb_secret_[A-Za-z0-9]|\bprj_\w{10,}/, `${name}: a key or the id of a project`);
  }
});
