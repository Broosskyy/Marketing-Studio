// What the owner does: judge, mark, set a password, end the access of a device. Works as a form and as JSON.
import { HttpError, json, readForm, redirect } from '../http.mjs';
import { dropCookie, guarded, passwordFits, secretText, setPassword } from '../auth.mjs';
import { BY_OWNER, STATUS, statusOf } from '../status.mjs';
import { ID } from '../sync.mjs';
import { ownPath } from './access.mjs';

const wantsJson = (ctx) => (ctx.request.headers.get('accept') ?? '').startsWith('application/json');

function spotOf(form) {
  if ([form.x, form.y].some((v) => v === undefined || v === null || v === '')) return null;
  const [x, y] = [Number(form.x), Number(form.y)];
  if (![x, y].every((v) => v >= 0 && v <= 1)) throw new HttpError(400, 'Die Stelle liegt nicht im Bild.');
  return { x: Math.round(x * 1e4) / 1e4, y: Math.round(y * 1e4) / 1e4 };
}

export async function judge(ctx) {
  const form = await readForm(ctx.request);
  const status = form.status ? String(form.status) : null;
  if (status !== null && !BY_OWNER.has(status)) throw new HttpError(400, 'Diesen Stand gibt es nicht.');
  const text = String(form.text ?? '').trim().slice(0, 8000) || null;
  const rev = Number(form.rev);
  const [item] = ID.test(form.item ?? '') ? await ctx.store.select('np_items', { where: { id: form.item, removed_at: null }, columns: ['id', 'rev'] }) : [];
  if (!item) throw new HttpError(404, 'Diesen Inhalt gibt es nicht mehr.');
  if (!Number.isInteger(rev) || rev < 1 || rev > item.rev) throw new HttpError(400, 'Diese Fassung gibt es nicht.');
  if (status === null && !text) throw new HttpError(400, 'Schreibe zuerst einen Kommentar.');
  if (status === 'ueberarbeitung' && !text) throw new HttpError(400, 'Schreibe kurz dazu, was sich ändern soll.');
  const review = { id: `o-${secretText(12)}`, item: item.id, rev, status, text, spot: spotOf(form), by: 'owner', created_at: new Date(ctx.now).toISOString() };
  await ctx.store.insert('np_reviews', [review]);
  await ctx.library.touch();
  const reviews = (await ctx.store.select('np_reviews', { where: { item: item.id } })).sort((a, b) => Date.parse(a.created_at) - Date.parse(b.created_at));
  const state = statusOf(item.rev, reviews);
  const message = status === null ? 'Kommentar gespeichert.' : `Fassung ${rev}: ${STATUS[status]}.${rev < item.rev ? ` Inzwischen gibt es Fassung ${item.rev}, für sie zählt das nicht.` : ''}`;
  if (wantsJson(ctx)) return json({ id: review.id, item: item.id, rev, current: rev === item.rev, status: state.status, statusText: STATUS[state.status], message });
  return redirect(form.weiter ? ownPath(form.weiter) : `/i/${item.id}${rev < item.rev ? `?fassung=${rev}` : ''}#verlauf`);
}

export async function mark(ctx) {
  const form = await readForm(ctx.request);
  if (!ID.test(form.item ?? '') || !['favorit', 'spaeter'].includes(form.kind)) throw new HttpError(400, 'Unbekannte Markierung.');
  const on = form.an === true || form.an === '1';
  if (on) await ctx.store.upsert('np_marks', [{ item: form.item, kind: form.kind, created_at: new Date(ctx.now).toISOString() }]);
  else await ctx.store.remove('np_marks', { item: form.item, kind: form.kind });
  await ctx.library.touch();
  if (wantsJson(ctx)) return json({ item: form.item, kind: form.kind, on });
  return redirect(ownPath(form.weiter ?? `/i/${form.item}`));
}

export async function password(ctx) {
  const form = await readForm(ctx.request, 8 * 1024);
  const fresh = String(form.neu ?? '');
  const back = (what) => redirect(`/einstellungen?${what}#passwort`);
  if (fresh.length < 10 || fresh.length > 200) return back('fehler=kurz');
  if (fresh !== form.nochmal) return back('fehler=ungleich');
  // A device coupled within the last hour may set a new password without the old one. That is the way back when it is lost.
  const justCoupled = ctx.device.via === 'koppeln' && ctx.now - Date.parse(ctx.device.created_at) < 3_600_000;
  if (ctx.settings.password && !justCoupled && !(await guarded(ctx, () => passwordFits(ctx, form.alt ?? '')))) return back('fehler=alt');
  await setPassword(ctx, fresh);
  if (form.andere) await ctx.store.update('np_devices', { id: { neq: ctx.device.id }, revoked_at: null }, { revoked_at: new Date(ctx.now).toISOString() });
  return back('gut=passwort');
}

export async function revokeDevice(ctx) {
  const form = await readForm(ctx.request, 8 * 1024);
  await ctx.store.update('np_devices', { id: String(form.id ?? ''), revoked_at: null }, { revoked_at: new Date(ctx.now).toISOString() });
  if (form.id === ctx.device.id) return redirect('/anmelden', { headers: { 'set-cookie': dropCookie(ctx) } });
  return redirect('/einstellungen#geraete');
}

