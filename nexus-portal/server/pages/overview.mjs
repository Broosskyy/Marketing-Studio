import { h } from '../html.mjs';
import { ago, bytes, count, date, time } from '../format.mjs';
import { card, cards, empty, heading, icon, when } from '../layout.mjs';
import { STATUS } from '../status.mjs';
import { SEVERITIES } from '../words.mjs';
import { lineChart, resultLabel, series, testBar } from '../charts.mjs';
import { coverOf, dressed, queue, urlsFor, view } from './shared.mjs';
import { sumOf } from './quality.mjs';

const workItem = (lib, entry, sign, extra = null) => h`<li>${icon(sign)}<b>${entry.item && lib.get(entry.item) ? h`<a href="/i/${entry.item}">${entry.title}</a>` : entry.title}</b>${extra}${entry.text && h`<p>${entry.text}</p>`}</li>`;

function work(lib, title, list, sign, open) {
  if (!list?.length) return h`<details class="falten"><summary>${title} <span class="zahl-leise">nichts eingetragen</span></summary></details>`;
  return h`<details class="falten"${open && h` open`}><summary>${title} <span class="zahl-leise">${list.length}</span>${icon('runter')}</summary>
<ul class="arbeit">${list.map((e) => workItem(lib, e, sign, e.at && h` <span class="leise">${date(e.at)}</span>`))}</ul></details>`;
}

export const overview = view(async (ctx) => {
  const { lib, settings, visit } = ctx;
  const board = settings.board ?? {};
  const phase = board.phase ?? {};
  const since = visit.before ? Date.parse(visit.before) : null;

  const media = lib.newest(lib.items.filter((i) => i.kind === 'bild' && i.files.thumb));
  const videos = lib.newest(lib.items.filter((i) => i.kind === 'video')).slice(0, 8);
  const news = since ? lib.newest(lib.items.filter((i) => Date.parse(i.revised_at) > since && !['problem'].includes(i.kind))) : [];
  const newRevs = news.filter((i) => i.rev > 1).length;
  const answers = since ? lib.items.flatMap((i) => i.reviews.filter((r) => r.by === 'claude' && Date.parse(r.created_at) > since).map((r) => ({ item: i, r }))) : [];
  const newPictures = news.filter((i) => coverOf(lib, i)).slice(0, 14);

  // The large picture at the top: the newest one that is not a very tall sheet.
  const fits = (i) => i.kind === 'bild' && i.files.view && !(i.files.view.w / i.files.view.h < 0.7);
  const lead = newPictures.find(fits) ?? media.find(fits) ?? media.find((i) => i.files.view) ?? null;
  const recent = media.filter((i) => i !== lead).slice(0, 12);
  const shown = newPictures.filter((i) => i !== lead).map((i) => dressed(lib, i));
  const wait = queue(lib);
  const builds = lib.items.filter((i) => i.kind === 'build').sort((a, b) => Date.parse(b.data.built_at ?? b.revised_at) - Date.parse(a.data.built_at ?? a.revised_at));
  const build = builds.find((b) => b.data.recommended) ?? builds[0];
  const tests = lib.taken(lib.items.filter((i) => i.kind === 'pruefung'));
  const problems = [...(board.problems ?? []).map((p) => ({ ...p, text: p.text ?? lib.get(p.item)?.summary })), ...lib.items.filter((i) => i.kind === 'problem' && i.data.state !== 'geloest' && !board.problems?.some((p) => p.item === i.id))
    .map((i) => ({ title: i.title, text: i.summary, item: i.id, severity: i.data.severity }))];

  const measured = lib.items.filter((i) => i.kind === 'messung').map((i) => i.id);
  const [urls, histories] = await Promise.all([
    urlsFor(ctx, [...recent, ...shown, ...videos, ...(lead ? [lead] : [])], 'thumb').then(async (thumbs) => ({ ...thumbs, ...(lead ? await urlsFor(ctx, [lead], 'view') : {}) })),
    ctx.library.histories(measured),
  ]);
  const lines = series(histories).filter((l) => l.points.length > 1).slice(0, 4);
  const stones = Number.isInteger(phase.total) && phase.total > 0 && phase.total <= 24;

  return {
    title: 'Übersicht', active: '/',
    body: h`
<h1 class="vor">Übersicht</h1>
${ctx.query.get('willkommen') && h`<p class="meldung gut" role="status">${icon('bestanden')}<span>Dieses Gerät ist verbunden. Lege in den <a href="/einstellungen">Einstellungen</a> ein Passwort fest, dann kommst du auch ohne Kopplungslink hinein.</span></p>`}
<section class="lage" aria-label="Aktueller Stand">
  <div class="lage-version" title="Aktuelle Version">${board.version ?? '?'}</div>
  <div>
    <p class="lage-phase">${phase.name ?? 'Noch keine Phase eingetragen'}</p>
    <p class="lage-sync">Synchronisiert ${settings.last_sync ? when(settings.last_sync, ctx.now) : 'noch nie'}</p>
  </div>
  ${stones && h`<div class="steine" role="img" aria-label="${phase.done ?? 0} von ${phase.total} Schritten fertig">${Array.from({ length: phase.total }, (_, i) => h`<i${i < (phase.done ?? 0) && h` class="voll"`}></i>`)}</div>
  <p class="lage-sync">${phase.done ?? 0} von ${phase.total} Schritten fertig</p>`}
  ${(board.summary || phase.text) && h`<p class="lage-text">${board.summary ?? phase.text}</p>`}
</section>
${wait.length > 0 ? h`<a class="wartet" href="/freigaben/einzeln">${icon('freigegeben')}<div><b>${count(wait.length, 'Entscheidung wartet', 'Entscheidungen warten')} auf dich</b><span>${[
    ['ueberarbeitet', 'überarbeitet'], ['offen', 'mit neuer Fassung'], ['neu', 'noch nicht beurteilt'],
  ].map(([s, text]) => [wait.filter((i) => i.state.status === s).length, text]).filter(([n]) => n).map(([n, text]) => `${n} ${text}`).join(', ')}</span></div>${icon('rechts')}</a>` : lib.items.length > 0 && h`<p class="meldung gut">${icon('freigegeben')}<span>Gerade wartet keine Entscheidung auf dich.</span></p>`}
${lib.section('vorschau').length > 0 && h`<a class="wartet" href="/vorschau">${icon('vorschau')}<div><b>0.4.0 – Entwicklungsvorschau</b><span>${count(lib.section('vorschau').filter((i) => i.kind === 'bild').length, 'Bild', 'Bilder')} und ${count(lib.section('vorschau').filter((i) => i.kind === 'video').length, 'Video', 'Videos')} aus dem laufenden Spiel</span></div>${icon('rechts')}</a>`}
${!lib.items.length && empty('Noch wurde nichts synchronisiert. Sobald das Werkzeug am PC einmal gelaufen ist, erscheinen hier Bilder, Videos und Berichte.')}

${lead && h`<section aria-label="Neuestes Bild"><div class="aufmacher">${card(lead, urls, { fit: true, eager: true, large: true, note: h`<span class="leise">${when(lead.revised_at, ctx.now)}</span>` })}</div></section>`}

${since && (news.length || answers.length) ? h`<section>
${heading('Seit deinem letzten Besuch', { href: '/medien?zeit=besuch', more: 'Aufnahmen' })}
<p class="leise">Zuletzt hier: ${time(visit.before)}. ${count(news.length - newRevs, 'neuer Inhalt', 'neue Inhalte')}, ${count(newRevs, 'neue Fassung', 'neue Fassungen')}${answers.length > 0 && `, ${count(answers.length, 'Antwort', 'Antworten')}`}.</p>
${answers.length > 0 && h`<ul class="arbeit">${answers.slice(0, 6).map(({ item, r }) => h`<li>${icon(r.status ?? 'kommentar')}<b><a href="/i/${item.id}#verlauf">${item.title}</a></b><p>${r.text ? r.text.slice(0, 240) : STATUS[r.status]}</p></li>`)}</ul>`}
${shown.length > 0 && h`<div class="absatz">${cards(shown, urls, { fit: true, className: 'streifen' })}</div>`}
</section>` : since && lib.items.length > 0 && h`<p class="leise absatz">Seit deinem letzten Besuch (${time(visit.before)}) ist nichts Neues dazugekommen.</p>`}

<section>${heading('Arbeit')}
${work(lib, 'Läuft gerade', board.running, 'uhr', true)}
${work(lib, 'Fertig geworden', board.done, 'bestanden', false)}
${work(lib, 'Noch offen', board.open, 'offen', false)}
</section>

<section>${heading('Probleme', { href: '/qualitaet#probleme', more: 'Alle' })}
${problems.length ? h`<ul class="arbeit">${problems.slice(0, 6).map((p) => workItem(lib, p, 'warnung', p.severity && h` <span class="schild">${SEVERITIES[p.severity]}</span>`))}</ul>` : h`<p class="leise">Keine offenen Probleme eingetragen.</p>`}
</section>

${recent.length > 0 && h`<section>${heading('Neueste Bilder', { href: '/medien?art=bild' })}${cards(recent, urls, { fit: true })}</section>`}
<section>${heading('Neueste Videos', { href: '/medien?art=video' })}
${videos.length ? cards(videos, urls, { fit: true, className: 'streifen' }) : h`<p class="leise">Es gibt noch keine Videos.</p>`}</section>

<div class="zwei">
<section>${heading('Prüfungen', { href: '/qualitaet' })}
${tests.length ? h`<div class="balken-liste">${tests.slice(0, 5).map((t) => {
    const sum = sumOf(t);
    return h`<div><div class="balken-kopf"><b><a href="/i/${t.id}">${t.title}</a></b><span>${sum.passed} von ${sum.total}</span></div>${testBar(sum)}<p class="leise">${resultLabel(sum.result)} ${t.data.build ? `Build ${t.data.build}, ` : ''}${date(t.captured_at ?? t.revised_at)}</p></div>`;
  })}</div><p class="leise absatz">Eine bestandene Prüfung ist keine Freigabe.</p>` : h`<p class="leise">Noch keine Prüfergebnisse.</p>`}
</section>
<section>${heading('Aktueller Build', { href: '/builds', more: 'Alle Builds' })}
${build ? h`<div class="eintrag-zeile"><div><b><a href="/i/${build.id}">${build.title}</a></b><small>${[build.data.platform, build.data.bytes && bytes(build.data.bytes), build.data.built_at && ago(build.data.built_at, ctx.now)].filter(Boolean).join(', ')}</small></div>${build.data.recommended && h`<span class="schild">${icon('bestanden')}Empfohlen</span>`}</div>` : h`<p class="leise">Noch kein Build eingetragen.</p>`}
</section>
</div>

<section>${heading('Leistung über die Versionen', { href: '/qualitaet#verlauf' })}
${lines.length ? h`<div class="kurven">${lines.map(lineChart)}</div>` : h`<p class="leise">Für einen Verlauf braucht es dieselbe Messung in mindestens zwei Versionen. Das gibt es noch nicht.</p>`}
</section>`,
  };
});
