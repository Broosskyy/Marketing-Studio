import { h } from '../html.mjs';
import { plain } from '../http.mjs';
import { ago, bytes, count, date, number, time } from '../format.mjs';
import { heading, icon, table } from '../layout.mjs';
import { KINDS, RESULTS, SEVERITIES } from '../words.mjs';
import { BUDGET } from '../sync.mjs';
import { STATUS } from '../status.mjs';
import { nextMonth } from '../traffic.mjs';
import { sumOf } from './quality.mjs';
import { queue, view } from './shared.mjs';

const MISTAKES = {
  kurz: 'Das neue Passwort braucht mindestens 10 Zeichen.', ungleich: 'Die beiden neuen Passwörter sind nicht gleich.', alt: 'Das bisherige Passwort stimmt nicht.',
};

export const settings = view(async (ctx) => {
  const [devices, runs, usage, sent] = await Promise.all([
    ctx.store.select('np_devices', { where: { revoked_at: null }, order: ['-last_seen'] }),
    ctx.store.select('np_runs', { order: ['-finished_at'], limit: 8 }),
    ctx.store.usage().catch(() => null),
    ctx.traffic.used(ctx.now),
  ]);
  const mistake = MISTAKES[ctx.query.get('fehler')];
  const has = Boolean(ctx.settings.password);
  const free = ctx.device.via === 'koppeln' && ctx.now - Date.parse(ctx.device.created_at) < 3_600_000;
  const text = statusText(ctx);
  return {
    title: 'Einstellungen', active: '/einstellungen',
    body: h`<div class="stueck-kopf"><h1>Einstellungen</h1></div>
<section>${heading('Entwicklungsstand als Text')}<p class="lang">Eine kurze Zusammenfassung zum Einfügen in ChatGPT oder eine Nachricht. Sie enthält keine Links in das Portal.</p>
<div class="knopf-reihe"><button class="knopf haupt" type="button" data-kopieren="${text}" data-nur-skript hidden>${icon('kopieren')}Stand kopieren</button><button class="knopf" type="button" data-text-teilen="${text}" data-nur-skript hidden>${icon('teilen')}Teilen</button><a class="knopf" href="/stand.md">${icon('text')}Ansehen</a></div></section>
<section id="passwort">${heading('Passwort')}
${mistake && h`<p class="meldung schlecht" role="alert">${icon('warnung')}<span>${mistake}</span></p>`}${ctx.query.get('gut') && h`<p class="meldung gut" role="status">${icon('bestanden')}<span>Das Passwort ist gespeichert.</span></p>`}
<p class="lang">${has ? `Festgelegt am ${date(ctx.settings.password.set_at)}. Nur du kennst es, gespeichert ist ein Prüfwert, aus dem es sich nicht zurückrechnen lässt.` : 'Noch keines festgelegt. Mit einem Passwort kommst du auf jedem Gerät hinein, ohne am PC einen Kopplungslink zu erzeugen.'}</p>
<form class="schmal-form" method="post" action="/aktion/passwort"><input type="text" name="user" value="nexus" autocomplete="username" hidden>
${has && !free && h`<div class="feld"><label for="alt">Bisheriges Passwort</label><input id="alt" type="password" name="alt" autocomplete="current-password" required maxlength="200"></div>`}
<div class="feld"><label for="neu">Neues Passwort, mindestens 10 Zeichen</label><input id="neu" type="password" name="neu" autocomplete="new-password" required minlength="10" maxlength="200"></div>
<div class="feld"><label for="nochmal">Noch einmal</label><input id="nochmal" type="password" name="nochmal" autocomplete="new-password" required minlength="10" maxlength="200"></div>
<label class="wahl"><input type="checkbox" name="andere" value="1">Alle anderen Geräte abmelden</label>
<button class="knopf" type="submit">${icon('schluessel')}${has ? 'Passwort ändern' : 'Passwort festlegen'}</button></form></section>
<section id="geraete">${heading('Geräte mit Zugang')}
${devices.map((d) => h`<div class="eintrag-zeile"><div><b>${icon('geraet')} ${d.name}</b><small>${d.via === 'koppeln' ? 'Per Kopplungslink' : 'Per Passwort'} seit ${date(d.created_at)}, zuletzt ${ago(d.last_seen, ctx.now)}</small></div>
${d.id === ctx.device.id ? h`<span class="schild h-spielbild">Dieses Gerät</span>` : h`<form method="post" action="/aktion/geraet" data-frage="${d.name} abmelden?" data-ja="Abmelden"><input type="hidden" name="id" value="${d.id}"><button class="knopf klein" type="submit">Abmelden</button></form>`}</div>`)}
<form method="post" action="/abmelden" class="knopf-reihe"><button class="knopf" type="submit">${icon('abmelden')}Dieses Gerät abmelden</button></form>
<p class="leise absatz">Neues Gerät ohne Passwort: am PC einen Kopplungslink erzeugen und auf dem Gerät öffnen.</p></section>
<section>${heading('Synchronisierung')}
<p>Zuletzt ${ctx.settings.last_sync ? `${ago(ctx.settings.last_sync, ctx.now)} (${time(ctx.settings.last_sync)})` : 'noch nie'}.</p>
${runs.length > 0 && table(['Lauf', { text: 'Neu', num: true }, { text: 'Neue Fassung', num: true }, { text: 'Hochgeladen', num: true }, 'Fehler'], runs.map((r) => [time(r.finished_at ?? r.started_at), number(r.created ?? 0), number(r.revised ?? 0), bytes(r.bytes ?? 0), r.errors?.length ? r.errors.join(' ') : 'keine']), { caption: 'Letzte Läufe' })}</section>
<section>${heading('Speicher')}
${usage ? h`<p>${bytes(usage.bytes)} von ${bytes(BUDGET)} belegt, ${count(usage.files, 'Datei', 'Dateien')}. Datenbank: ${bytes(usage.database)}.</p>
${bar(usage.bytes, BUDGET)}` : h`<p class="leise">Der Speicherverbrauch lässt sich gerade nicht abfragen.</p>`}</section>
<section id="datenvolumen">${heading('Datenvolumen der Freigabelinks')}
<p>${bytes(sent)} von ${bytes(ctx.traffic.limit)} in diesem Monat.${sent >= ctx.traffic.limit && ` Bilder und Filme in den Paketen pausieren bis zum ${date(nextMonth(ctx.now))}, Texte bleiben lesbar.`}</p>
${bar(sent, ctx.traffic.limit)}
<p class="leise">Die Grenze schützt das kostenlose Kontingent von 5 GB im Monat. Was du selbst im Portal ansiehst, zählt dort auch, wird hier aber nicht mitgezählt.</p></section>`,
  };
});

const bar = (value, most) => h`<svg class="balken" viewBox="0 0 100 10" preserveAspectRatio="none" aria-hidden="true"><path class="spur" d="M0 0h100v10H0z"/><path class="gut" d="M0 0h${Math.min(100, (value / most) * 100).toFixed(2)}v10H0z"/></svg>`;

// The state of development as plain text, for copying. No addresses of the portal, nobody else could open them.
export function statusText(ctx) {
  const { lib } = ctx;
  const board = ctx.settings.board ?? {};
  const list = (title, entries) => (entries?.length ? [`## ${title}`, ...entries.slice(0, 30).map((e) => `- ${e.title}${e.severity ? ` (${SEVERITIES[e.severity]})` : ''}${e.text ? `: ${e.text}` : ''}`), ''] : []);
  const kinds = Object.entries(KINDS).map(([k, name]) => [name, lib.items.filter((i) => i.kind === k).length]).filter(([, n]) => n);
  const states = Object.entries(STATUS).map(([s, name]) => [name, lib.items.filter((i) => i.state.status === s).length]).filter(([, n]) => n);
  const wishes = lib.items.filter((i) => i.state.status === 'ueberarbeitung');
  return [
    '# Nexus Ascension: Entwicklungsstand', `Stand ${time(new Date(ctx.now).toISOString())}`, '',
    ...(board.version ? [`Version: ${board.version}`] : []), ...(board.phase?.name ? [`Phase: ${board.phase.name}${Number.isInteger(board.phase.total) ? ` (${board.phase.done ?? 0} von ${board.phase.total} Schritten fertig)` : ''}`] : []),
    ...(board.summary ? ['', board.summary] : []), '',
    ...list('Läuft gerade', board.running), ...list('Fertig geworden', board.done), ...list('Noch offen', board.open), ...list('Probleme', board.problems),
    ...list('Gewünschte Änderungen', wishes.map((i) => ({ title: i.title, text: i.state.review?.text }))),
    ...list('Letzte Prüfungen', lib.taken(lib.items.filter((i) => i.kind === 'pruefung')).slice(0, 8).map((i) => { const s = sumOf(i); return { title: i.title, text: `${RESULTS[s.result]}, ${s.passed} von ${s.total}` }; })),
    `Inhalte im Portal: ${kinds.map(([name, n]) => `${name} ${n}`).join(', ') || 'keine'}`,
    `Freigaben: ${states.map(([name, n]) => `${name} ${n}`).join(', ') || 'keine'}, wartet auf Beurteilung: ${queue(lib).length}`,
  ].join('\n');
}

export const statusFile = async (ctx) => {
  ctx.lib = await ctx.library.read(ctx.settings.stamp ?? null);
  return plain(`${statusText(ctx)}\n`, 'text/plain; charset=utf-8');
};
