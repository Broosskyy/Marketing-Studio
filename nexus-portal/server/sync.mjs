// The API for the local tool. Every request may be repeated as often as one likes.
import { isDeepStrictEqual } from 'node:util';
import { HttpError, json, readJson } from './http.mjs';
import { makePair, sameText, sha } from './auth.mjs';
import { selectIn } from './content.mjs';
import { slim } from './slim.mjs';
import { BY_TOOL } from './status.mjs';
import { PATH, MAX_FILE } from './store/schema.mjs';
import { KINDS, MATURITIES, ORIGINS, ROLES, SECTIONS, STAGES } from './words.mjs';

const MAX_BODY = 4 * 1024 * 1024;
const MAX_ITEMS = 100;
const BUDGET = 800_000_000;
export const ID = /^[a-z0-9][a-z0-9._-]{0,119}$/;

const TEXT_LIMITS = { title: 300, summary: 4000, body: 1_000_000, version: 60, parent: 120, note: 4000 };
const ONE_OF = { section: SECTIONS, kind: KINDS, origin: ORIGINS, stage: STAGES, maturity: MATURITIES };
const isObject = (v) => v !== null && typeof v === 'object' && !Array.isArray(v);
function isText(v) { return typeof v === 'string' || typeof v === 'number'; }
const isTime = (v) => typeof v === 'string' && Number.isFinite(Date.parse(v));
// Drive letters, UNC paths and home folders do not belong into the portal.
// Lists the pages walk through. Checked here, so that one odd content never takes a whole page down.
const LISTS = { pairs: isObject, metrics: isObject, rows: isObject, facts: isObject, compare: isObject, changes: isText, problems: isText };
const LOCAL_PATH = /^(?:[a-z]:|[\\/~])|\\|(?:^|\/)\.\.(?:\/|$)/i;

function readItem(raw, problems) {
  const id = typeof raw?.id === 'string' ? raw.id : '?';
  const bad = (field, message) => problems.push({ id, field, message });
  if (!isObject(raw)) return bad('', 'kein Objekt');
  if (!ID.test(id)) return bad('id', 'nur Kleinbuchstaben, Ziffern, Punkt, Unterstrich und Bindestrich, höchstens 120 Zeichen');

  const item = { id };
  for (const [field, values] of Object.entries(ONE_OF)) {
    const value = raw[field] ?? null;
    if (value === null && !['section', 'kind'].includes(field)) item[field] = null;
    else if (typeof value === 'string' && Object.hasOwn(values, value)) item[field] = value;
    else bad(field, `erlaubt: ${Object.keys(values).join(', ')}`);
  }
  for (const [field, most] of Object.entries(TEXT_LIMITS)) {
    const value = raw[field] ?? null;
    if (value !== null && typeof value !== 'string') bad(field, 'muss Text sein');
    else if (value !== null && value.length > most) bad(field, `höchstens ${most} Zeichen`);
    else item[field] = value;
  }
  if (!raw.title) bad('title', 'fehlt');
  if (item.parent && (!ID.test(item.parent) || item.parent === id)) bad('parent', 'keine gültige id');
  const tags = raw.tags ?? [];
  if (!Array.isArray(tags) || tags.length > 40 || tags.some((t) => typeof t !== 'string' || t.length > 60)) bad('tags', 'Liste aus höchstens 40 kurzen Texten');
  item.tags = tags;
  if (raw.sort !== undefined && raw.sort !== null && !Number.isFinite(raw.sort)) bad('sort', 'muss eine Zahl sein');
  item.sort = raw.sort ?? null;
  const data = raw.data ?? {};
  if (!isObject(data)) bad('data', 'muss ein Objekt sein');
  else if (data.decide !== undefined && data.decide !== null && (typeof data.decide !== 'string' || data.decide.length > 400)) bad('data.decide', 'muss ein Text mit höchstens 400 Zeichen sein');
  else if (JSON.stringify(data).length > 400_000) bad('data', 'zu groß');
  else if (data.path !== undefined && data.path !== null && (typeof data.path !== 'string' || LOCAL_PATH.test(data.path))) bad('data.path', 'nur ein Pfad innerhalb des Projekts mit /');
  else for (const [name, fits] of Object.entries(LISTS)) if (data[name] !== undefined && data[name] !== null && !(Array.isArray(data[name]) && data[name].every(fits))) bad(`data.${name}`, fits === isText ? 'muss eine Liste aus Texten sein' : 'muss eine Liste aus Objekten sein');
  item.data = data;
  if (raw.captured_at && !isTime(raw.captured_at)) bad('captured_at', 'keine Zeitangabe');
  else item.captured_at = raw.captured_at ? new Date(raw.captured_at).toISOString() : null;
  if (typeof raw.sha !== 'string' || !/^[0-9a-f]{16,64}$/.test(raw.sha)) bad('sha', '16 bis 64 Hexziffern');
  item.sha = raw.sha;

  const files = raw.files ?? [];
  if (!Array.isArray(files) || files.length > 12) { bad('files', 'Liste mit höchstens 12 Dateien'); return item; }
  item.files = files.map((file) => {
    if (!isObject(file) || !ROLES.includes(file.role)) { bad('files', `Rolle: ${ROLES.join(', ')}`); return null; }
    if (typeof file.path !== 'string' || !PATH.test(file.path)) { bad('files', `Pfad von ${file.role}: <16 Hexziffern>/<rolle>.<endung>`); return null; }
    if (typeof file.type !== 'string' || !/^[a-z]+\/[a-z0-9.+-]+$/.test(file.type)) { bad('files', `Art von ${file.role} fehlt`); return null; }
    if (!Number.isInteger(file.bytes) || file.bytes < 1 || file.bytes > MAX_FILE) { bad('files', `Größe von ${file.role}: 1 Byte bis 50 MB`); return null; }
    const out = { role: file.role, path: file.path, type: file.type, bytes: file.bytes };
    for (const name of ['w', 'h', 'seconds', 'fps']) if (Number.isFinite(file[name]) && file[name] > 0) out[name] = file[name];
    if (typeof file.audio === 'boolean') out.audio = file.audio;
    return out;
  }).filter(Boolean);
  if (new Set(item.files.map((f) => f.role)).size !== item.files.length) bad('files', 'jede Rolle nur einmal');
  return item;
}

function readItems(body) {
  if (!Array.isArray(body.items) || body.items.length > MAX_ITEMS) throw new HttpError(400, `items: Liste mit höchstens ${MAX_ITEMS} Inhalten`);
  const problems = [];
  const items = body.items.map((raw) => readItem(raw, problems));
  const seen = new Set();
  for (const item of items) {
    if (!item) continue;
    if (seen.has(item.id)) problems.push({ id: item.id, field: 'id', message: 'kommt im Päckchen zweimal vor' });
    seen.add(item.id);
  }
  if (problems.length) throw new HttpError(400, 'Einige Inhalte sind nicht richtig beschrieben.', { body: { error: 'inhalt', problems } });
  return items;
}

const CONTENT = ['section', 'kind', 'title', 'summary', 'body', 'tags', 'origin', 'stage', 'maturity', 'version', 'parent', 'sort', 'data', 'captured_at'];
const contentOf = (item) => Object.fromEntries(CONTENT.map((name) => [name, item[name] ?? null]));

async function current(store, ids) {
  const items = new Map((await selectIn(store, 'np_items', 'id', ids)).map((row) => [row.id, row]));
  const revs = await selectIn(store, 'np_revs', 'item', ids);
  return new Map([...items].map(([id, row]) => [id, { row, rev: revs.find((r) => r.item === id && r.rev === row.rev) ?? null }]));
}

async function plan(ctx) {
  const items = readItems(await readJson(ctx.request, MAX_BODY));
  const files = new Map(items.flatMap((i) => i.files).map((f) => [f.path, f]));
  const [there, have] = await Promise.all([ctx.store.stat([...files.keys()]), current(ctx.store, items.map((i) => i.id))]);
  const missing = [...files.values()].filter((f) => there[f.path] !== f.bytes).map((f) => f.path);
  const uploads = missing.length ? await ctx.store.signUploads(missing) : [];
  const out = { uploads: uploads.map((u) => ({ path: u.path, url: new URL(u.url, ctx.origin).href, method: 'PUT', headers: u.headers })), known: [], changed: [], created: [] };
  for (const item of items) {
    const old = have.get(item.id);
    (!old ? out.created : old.rev?.sha === item.sha ? out.known : out.changed).push(item.id);
  }
  return json(out);
}

async function commit(ctx) {
  const items = readItems(await readJson(ctx.request, MAX_BODY));
  const files = new Map(items.flatMap((i) => i.files).map((f) => [f.path, f]));
  const [there, have] = await Promise.all([ctx.store.stat([...files.keys()]), current(ctx.store, items.map((i) => i.id))]);
  const missing = [...files.values()].filter((f) => there[f.path] !== f.bytes).map((f) => f.path);
  if (missing.length) {
    throw new HttpError(409, 'Dateien fehlen im Speicher oder haben eine andere Größe. Nichts wurde übernommen.', { body: { error: 'dateien_fehlen', missing } });
  }

  const at = new Date(ctx.now).toISOString();
  const out = { created: [], revised: [], updated: [], unchanged: [] };
  const newItems = [];
  const newRevs = [];
  for (const item of items) {
    const old = have.get(item.id);
    const content = contentOf(item);
    const number = !old ? 1 : old.rev?.sha === item.sha ? old.row.rev : old.row.rev + (old.rev ? 1 : 0);
    const revision = {
      item: item.id, rev: number, sha: item.sha, version: item.version, files: item.files, content, note: item.note,
      created_at: old && number === old.row.rev && old.rev ? old.rev.created_at : at,
    };
    if (old && number === old.row.rev && old.rev) {
      const same = isDeepStrictEqual(old.rev.content, content) && isDeepStrictEqual(old.rev.files, item.files)
        && isDeepStrictEqual(contentOf(old.row), content) && !old.row.removed_at && (item.note === null || item.note === old.rev.note);
      if (same) { out.unchanged.push(item.id); continue; }
      revision.note = item.note ?? old.rev.note;
      out.updated.push(item.id);
    } else (old ? out.revised : out.created).push(item.id);
    newRevs.push(revision);
    newItems.push({ id: item.id, ...content, rev: number, created_at: old?.row.created_at ?? at, updated_at: at, removed_at: null });
  }
  // Revisions first: if the second step fails, the new revision is not visible yet and the next try writes it again.
  if (newRevs.length) {
    await ctx.store.upsert('np_revs', newRevs);
    await ctx.store.upsert('np_items', newItems);
    await ctx.library.touch();
  }
  await ctx.library.setting('last_sync', at);
  return json(out);
}

const shortText = (value, most) => (typeof value === 'string' && value ? value.slice(0, most) : null);

function workList(list, name, extra = {}) {
  if (list === undefined || list === null) return [];
  if (!Array.isArray(list) || list.length > 200) throw new HttpError(400, `${name}: Liste mit höchstens 200 Einträgen`);
  return list.map((entry) => {
    if (!isObject(entry) || typeof entry.title !== 'string' || !entry.title) throw new HttpError(400, `${name}: jeder Eintrag braucht title`);
    const out = { title: entry.title.slice(0, 300), text: shortText(entry.text, 2000), item: typeof entry.item === 'string' && ID.test(entry.item) ? entry.item : null };
    for (const [field, fits] of Object.entries(extra)) if (fits(entry[field])) out[field] = entry[field];
    return out;
  });
}

async function board(ctx) {
  const body = await readJson(ctx.request, MAX_BODY);
  const phase = isObject(body.phase) ? body.phase : {};
  const count = (v) => (Number.isInteger(v) && v >= 0 ? v : null);
  const value = {
    version: shortText(body.version, 60),
    summary: shortText(body.summary, 2000),
    phase: { name: shortText(phase.name, 200), text: shortText(phase.text, 1000), done: count(phase.done), total: count(phase.total) },
    running: workList(body.running, 'running'),
    done: workList(body.done, 'done', { at: isTime }),
    open: workList(body.open, 'open'),
    problems: workList(body.problems, 'problems', { severity: (v) => ['hoch', 'mittel', 'niedrig'].includes(v) }),
  };
  const { board: old } = await ctx.library.settings();
  const { updated_at: _, ...before } = old ?? {};
  const changed = !isDeepStrictEqual(before, value);
  const at = new Date(ctx.now).toISOString();
  if (changed) await ctx.library.setting('board', { ...value, updated_at: at });
  await ctx.library.setting('last_sync', at);
  return json({ ok: true, changed });
}

async function feedback(ctx) {
  const since = ctx.query.get('since');
  if (since && !isTime(since)) throw new HttpError(400, 'since: Zeitangabe erwartet');
  const { stamp } = await ctx.library.settings();
  const library = await ctx.library.read(stamp);
  const after = since ? Date.parse(since) : -Infinity;
  const reviews = [];
  const states = {};
  const marks = [];
  for (const item of library.all.values()) {
    for (const r of item.reviews) {
      if (Date.parse(r.created_at) <= after) continue;
      const { id, rev, status, text, spot, by, created_at } = r;
      reviews.push({ id, item: item.id, title: item.title, rev, current_rev: item.rev, current: rev === item.rev, status, text, spot, by, created_at });
    }
    if (item.removed_at) continue;
    if (!item.state.derived || item.state.status !== 'neu') states[item.id] = { rev: item.rev, status: item.state.status };
    if (item.favorit) marks.push({ item: item.id, kind: 'favorit' });
    if (item.spaeter) marks.push({ item: item.id, kind: 'spaeter' });
  }
  reviews.sort((a, b) => Date.parse(a.created_at) - Date.parse(b.created_at));
  return json({ now: new Date(ctx.now).toISOString(), reviews, states, marks });
}

async function answerReview(ctx) {
  const body = await readJson(ctx.request, MAX_BODY);
  const status = body.status ?? null;
  const text = shortText(body.text, 8000);
  if (status !== null && !BY_TOOL.has(status)) throw new HttpError(400, `status: nur ${[...BY_TOOL].join(', ')} oder null. Freigeben kann nur der Besitzer.`);
  if (status === null && !text) throw new HttpError(400, 'text fehlt');
  const [revision] = await ctx.store.select('np_revs', { where: { item: String(body.item ?? ''), rev: Number(body.rev) || 0 }, columns: ['item', 'rev'] });
  if (!revision) throw new HttpError(404, 'Diese Fassung gibt es nicht.');
  const id = body.id === undefined ? `c-${sha(JSON.stringify([revision.item, revision.rev, status, text])).slice(0, 24)}` : `c-${String(body.id)}`;
  if (!/^c-[A-Za-z0-9_-]{1,80}$/.test(id)) throw new HttpError(400, 'id: höchstens 80 Buchstaben, Ziffern, _ und -');
  const [old] = await ctx.store.select('np_reviews', { where: { id }, columns: ['id'] });
  if (!old) {
    await ctx.store.insert('np_reviews', [{ id, item: revision.item, rev: revision.rev, status, text, spot: null, by: 'claude', created_at: new Date(ctx.now).toISOString() }]);
    await ctx.library.touch();
  }
  return json({ id, created: !old });
}

async function pair(ctx) {
  const { hours } = await readJson(ctx.request, MAX_BODY);
  return json(await makePair(ctx, Number.isFinite(hours) && hours >= 1 && hours <= 168 ? hours : 24));
}

async function run(ctx) {
  const body = await readJson(ctx.request, MAX_BODY);
  if (typeof body.id !== 'string' || !/^[A-Za-z0-9_.:-]{1,80}$/.test(body.id)) throw new HttpError(400, 'id fehlt');
  const row = { id: body.id };
  for (const name of ['started_at', 'finished_at']) row[name] = isTime(body[name]) ? new Date(body[name]).toISOString() : null;
  for (const name of ['created', 'revised', 'updated', 'unchanged', 'uploads', 'bytes']) row[name] = Number.isSafeInteger(body[name]) ? body[name] : null;
  row.errors = (Array.isArray(body.errors) ? body.errors : []).slice(0, 50).map((e) => String(e).slice(0, 500));
  await ctx.store.upsert('np_runs', [row]);
  await ctx.library.setting('last_sync', new Date(ctx.now).toISOString());
  return json({ ok: true });
}

async function usage(ctx) {
  return json({ ...(await ctx.store.usage()), budget: BUDGET });
}

async function makeRoom(ctx) {
  const { need, coming = [] } = await readJson(ctx.request, MAX_BODY);
  if (!Number.isSafeInteger(need) || need < 0) throw new HttpError(400, 'need: Anzahl der Bytes');
  if (!Array.isArray(coming) || coming.some((id) => typeof id !== 'string' || !ID.test(id))) throw new HttpError(400, 'coming: Liste aus ids');
  return json(await slim(ctx, { need, coming }));
}

async function remove(ctx) {
  const { ids } = await readJson(ctx.request, MAX_BODY);
  if (!Array.isArray(ids) || ids.length > MAX_ITEMS || ids.some((id) => typeof id !== 'string' || !ID.test(id))) throw new HttpError(400, `ids: Liste mit höchstens ${MAX_ITEMS} ids`);
  const at = new Date(ctx.now).toISOString();
  const gone = ids.length ? await ctx.store.update('np_items', { id: ids, removed_at: null }, { removed_at: at, updated_at: at }) : [];
  if (gone.length) await ctx.library.touch();
  return json({ removed: gone.map((row) => row.id) });
}

const ROUTES = {
  'POST plan': plan, 'POST commit': commit, 'POST board': board, 'GET feedback': feedback, 'POST answer': answerReview,
  'POST pair': pair, 'POST run': run, 'GET usage': usage, 'POST remove': remove, 'POST slim': makeRoom,
};

export async function sync(ctx) {
  const given = /^Bearer (.+)$/.exec(ctx.request.headers.get('authorization') ?? '')?.[1];
  if (!ctx.config.syncKey || ctx.config.syncKey.length < 24 || !given || !sameText(given, ctx.config.syncKey)) {
    return json({ error: 'schluessel', message: 'Schlüssel fehlt oder ist falsch.' }, 401);
  }
  const handler = ROUTES[`${ctx.request.method} ${ctx.params.what}`];
  if (!handler) return json({ error: 'unbekannt', message: 'Diese Anfrage gibt es nicht.' }, 404);
  try {
    return await handler(ctx);
  } catch (error) {
    if (!(error instanceof HttpError)) throw error;
    const names = { 400: 'inhalt', 404: 'fehlt', 409: 'konflikt', 413: 'zu_gross' };
    return json({ error: names[error.status] ?? 'fehler', message: error.message, ...error.extra.body }, error.status);
  }
}
export { BUDGET };
