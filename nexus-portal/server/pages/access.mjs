// Everything one sees without a session: sign in, couple a device, errors.
import { h } from '../html.mjs';
import { html, readForm, redirect, HttpError } from '../http.mjs';
import { dropCookie, guarded, addDevice, pairState, passwordFits, usePair, findDevice, deviceName } from '../auth.mjs';
import { doorPage, icon } from '../layout.mjs';

// Only addresses of the portal itself, never "//other.example" or "/\other.example".
export const ownPath = (text) => (typeof text === 'string' && /^\/(?![/\\])[^\s\\]*$/.test(text) ? text : '/');

export async function loginPage(ctx, { message = null, status = 200, headers } = {}) {
  if (await findDevice(ctx)) return redirect(ownPath(ctx.query.get('weiter')));
  const { password } = await ctx.library.settings();
  const next = ownPath(ctx.query.get('weiter'));
  return html(ctx, doorPage(ctx, {
    title: 'Anmelden',
    body: h`
      <h1>Nexus Ascension</h1>
      <p class="tuer-text">Entwicklung und Freigaben. Dieses Portal ist privat.</p>
      ${message && h`<p class="meldung schlecht" role="alert">${icon('warnung')}<span>${message}</span></p>`}
      ${password ? h`
        <form method="post" action="/anmelden" class="tuer-form">
          <input type="hidden" name="weiter" value="${next}">
          <input type="text" name="user" value="nexus" autocomplete="username" hidden>
          <label for="pw">Passwort</label>
          <input id="pw" type="password" name="passwort" autocomplete="current-password" required maxlength="200" autofocus>
          <button class="knopf haupt" type="submit">Anmelden</button>
        </form>
        <p class="leise">Neues Gerät ohne Passwort? Erzeuge am PC einen Kopplungslink und öffne ihn hier.</p>`
    : h`<p>Es gibt noch kein Passwort. Erzeuge am PC einen Kopplungslink und öffne ihn auf diesem Gerät. Danach kannst du in den Einstellungen ein Passwort festlegen.</p>`}`,
  }), { status, headers });
}

export async function login(ctx) {
  const form = await readForm(ctx.request, 8 * 1024);
  ctx.query.set('weiter', ownPath(form.weiter));
  let fits;
  try {
    fits = await guarded(ctx, () => passwordFits(ctx, form.passwort ?? ''));
  } catch (error) {
    if (!(error instanceof HttpError)) throw error;
    return loginPage(ctx, { message: error.message, status: error.status, headers: error.extra.headers });
  }
  if (!fits) return loginPage(ctx, { message: 'Das Passwort stimmt nicht.', status: 403 });
  const { header } = await addDevice(ctx, 'passwort');
  return redirect(ownPath(form.weiter), { headers: { 'set-cookie': header } });
}

export async function logout(ctx) {
  await ctx.store.update('np_devices', { id: ctx.device.id }, { revoked_at: new Date(ctx.now).toISOString() });
  return redirect('/anmelden', { headers: { 'set-cookie': dropCookie(ctx), 'clear-site-data': '"cache", "storage"' } });
}

const PAIR_TEXT = {
  unbekannt: 'Diesen Kopplungslink gibt es nicht. Prüfe, ob er vollständig kopiert wurde.',
  benutzt: 'Dieser Kopplungslink wurde schon benutzt. Erzeuge am PC einen neuen.',
  abgelaufen: 'Dieser Kopplungslink ist abgelaufen. Erzeuge am PC einen neuen.',
};

export async function pairPage(ctx, lost = null) {
  const state = lost ?? await pairState(ctx, ctx.params.code);
  const good = state === 'gut';
  return html(ctx, doorPage(ctx, {
    title: 'Gerät verbinden',
    body: good ? h`
      <h1>Dieses Gerät verbinden</h1>
      <p class="tuer-text">${deviceName(ctx.request.headers.get('user-agent') ?? '')} bekommt Zugang zum Nexus-Portal und bleibt angemeldet. In den Einstellungen kannst du den Zugang jederzeit beenden.</p>
      <form method="post" class="tuer-form"><button class="knopf haupt" type="submit">Dieses Gerät verbinden</button></form>
      <p class="leise">Der Link gilt für ein einziges Gerät und wird erst mit dem Knopf verbraucht.</p>`
      : h`
      <h1>Verbinden nicht möglich</h1>
      <p class="meldung schlecht" role="alert">${icon('warnung')}<span>${PAIR_TEXT[state]}</span></p>
      <p><a class="knopf" href="/anmelden">Zur Anmeldung</a></p>`,
  }), { status: good ? 200 : state === 'unbekannt' ? 404 : 410 });
}

export async function pair(ctx) {
  const made = await usePair(ctx, ctx.params.code);
  if (!made) {
    const state = await pairState(ctx, ctx.params.code);
    return pairPage(ctx, state === 'gut' ? 'benutzt' : state);
  }
  return redirect('/?willkommen=1', { headers: { 'set-cookie': made.header } });
}

const TITLES = { 403: 'Nicht erlaubt', 404: 'Nicht gefunden', 410: 'Nicht mehr verfügbar', 413: 'Zu groß', 429: 'Kurz warten', 500: 'Fehler im Portal' };

export function errorPage(ctx, status, message, headers) {
  return html(ctx, doorPage(ctx, {
    title: TITLES[status] ?? 'Fehler',
    body: h`<h1>${TITLES[status] ?? 'Das ging nicht'}</h1><p class="tuer-text">${message}</p>
      ${ctx.device && h`<p><a class="knopf" href="/">Zur Übersicht</a></p>`}`,
  }), { status, headers });
}
