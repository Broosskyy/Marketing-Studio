import { h } from '../html.mjs';
import { compareVersions, count, date, number } from '../format.mjs';
import { chips, empty, heading, icon, plate, table } from '../layout.mjs';
import { lineChart, resultLabel, series, testBar } from '../charts.mjs';
import { RESULTS, SEVERITIES } from '../words.mjs';
import { row } from './sections.mjs';
import { view } from './shared.mjs';

const whole = (n) => (Number.isFinite(n) ? n : 0);

export function sumOf(item) {
  const rows = Array.isArray(item.data?.rows) ? item.data.rows : [];
  const sum = { passed: 0, failed: 0, errors: 0, untested: 0, prepared: 0 };
  for (const r of rows) {
    sum.passed += whole(r.passed);
    sum.failed += whole(r.failed);
    sum.errors += whole(r.errors);
    if (r.result === 'nicht_getestet') sum.untested += 1;
    if (r.result === 'vorbereitet') sum.prepared += 1;
  }
  sum.total = sum.passed + sum.failed + sum.errors;
  // One failed part makes the whole a failure, whatever the other parts say.
  sum.result = rows.some((r) => r.result === 'fehlgeschlagen') || sum.failed + sum.errors > 0 ? 'fehlgeschlagen'
    : rows.some((r) => r.result === 'bestanden') ? 'bestanden' : rows.some((r) => r.result === 'vorbereitet') ? 'vorbereitet' : 'nicht_getestet';
  return sum;
}

export const testTable = (item) => table(['Teil', 'Ergebnis', { text: 'Bestanden', num: true }, { text: 'Fehlgeschlagen', num: true }, { text: 'Fehler', num: true }],
  (item.data.rows ?? []).map((r) => [r.part ?? '', resultLabel(Object.hasOwn(RESULTS, r.result) ? r.result : 'nicht_getestet'), ...[r.passed, r.failed, r.errors].map((n) => (Number.isFinite(n) ? number(n) : ''))]),
  { caption: `${item.title}${item.data.build ? `, Build ${item.data.build}` : ''}` });

export function metricTable(item) {
  const list = item.data.metrics ?? [];
  if (!list.length) return null;
  return table(['Messung', { text: 'Wert', num: true }, 'Ziel', 'Quelle'], list.map((m) => {
    const held = Number.isFinite(m.limit) && Number.isFinite(m.value) && m.better ? (m.better === 'low' ? m.value <= m.limit : m.value >= m.limit) : null;
    return [m.name, `${number(m.value)}${m.unit ? ` ${m.unit}` : ''}`,
      Number.isFinite(m.limit) ? h`<span class="${held === null ? '' : held ? 'besser' : 'schlechter'}">${m.better === 'high' ? 'mindestens' : 'höchstens'} ${number(m.limit)}${held !== null && (held ? ', eingehalten' : ', verfehlt')}</span>` : 'keins festgelegt',
      h`<span class="quelle">${m.source ?? 'nicht genannt'}</span>`];
  }), { caption: item.title });
}

export const quality = view(async (ctx) => {
  const { lib, query } = ctx;
  const all = lib.items.filter((i) => ['pruefung', 'messung', 'problem'].includes(i.kind));
  const wanted = Object.hasOwn(RESULTS, query.get('ergebnis') ?? '') ? query.get('ergebnis') : null;
  const tests = lib.taken(all.filter((i) => i.kind === 'pruefung')).map((item) => ({ item, sum: sumOf(item) }));
  const shown = tests.filter((t) => !wanted || t.sum.result === wanted);
  const measured = all.filter((i) => i.kind === 'messung');
  const problems = all.filter((i) => i.kind === 'problem');
  const open = problems.filter((i) => i.data.state !== 'geloest');
  const board = (ctx.settings.board?.problems ?? []).filter((p) => !open.some((i) => i.id === p.item));
  const rows = await ctx.library.histories([...measured, ...tests.map((t) => t.item)].map((i) => i.id));
  const ids = new Set(measured.map((i) => i.id));
  const lines = series(rows.filter((r) => ids.has(r.item)));
  const long = lines.filter((l) => l.points.length > 1);
  const others = lib.section('qualitaet').filter((i) => !['pruefung', 'messung', 'problem'].includes(i.kind) && !i.parent);

  // Tests over versions: every revision of every test, summed up per version.
  const perVersion = new Map();
  for (const r of rows) {
    if (ids.has(r.item)) continue;
    const version = r.version ?? r.content?.version ?? 'ohne Version';
    if (!perVersion.has(version)) perVersion.set(version, new Map());
    perVersion.get(version).set(r.item, sumOf({ data: r.content?.data }));
  }
  const versions = [...perVersion].map(([version, list]) => {
    const sums = [...list.values()];
    const add = (name) => sums.reduce((n, s) => n + s[name], 0);
    return { version, tests: sums.length, passed: add('passed'), failed: add('failed'), errors: add('errors'), total: add('total') };
  }).sort((a, b) => compareVersions(b.version, a.version));

  return {
    title: 'Qualität', active: 'qualitaet', world: 'qualitaet',
    body: h`${plate('qualitaet')}
<p class="leise">Prüfungen sagen, ob die Technik hält. Ob dir etwas gefällt, entscheidest nur du: Eine bestandene Prüfung ist keine Freigabe.</p>
<section>${heading('Prüfungen')}
${tests.length ? h`${chips([{ href: '/qualitaet', text: 'Alle', on: !wanted, n: tests.length }, ...Object.entries(RESULTS).map(([r, text]) => ({ href: `/qualitaet?ergebnis=${r}`, text, on: wanted === r, n: tests.filter((t) => t.sum.result === r).length }))], 'Ergebnis')}
${shown.map(({ item, sum }, i) => h`<details class="falten pruefung"${i === 0 && h` open`}><summary><span><b>${item.title}</b><span class="pruefung-zeile">${resultLabel(sum.result)}<span>${sum.passed} von ${sum.total}${sum.untested > 0 && `, ${count(sum.untested, 'Teil', 'Teile')} nicht getestet`}, ${date(item.captured_at ?? item.revised_at)}</span></span></span>${icon('runter')}</summary>
${testTable(item)}<p class="knopf-reihe"><a class="knopf klein" href="/i/${item.id}">Ansehen und kommentieren</a></p></details>`)}
${!shown.length && h`<p class="leise">Keine Prüfung mit diesem Ergebnis.</p>`}` : empty('Noch keine Prüfergebnisse synchronisiert.')}
</section>
${versions.length > 0 && h`<section>${heading('Prüfungen je Version')}<div class="balken-liste">${versions.map((v) => h`<div><div class="balken-kopf"><b>Version ${v.version}</b><span>${number(v.passed)} von ${number(v.total)}</span></div>${testBar(v)}<p class="leise">${count(v.tests, 'Prüfung', 'Prüfungen')}, ${number(v.failed)} fehlgeschlagen, ${number(v.errors)} Fehler</p></div>`)}</div></section>`}
<section id="verlauf">${heading('Messwerte über die Versionen')}
${long.length ? h`<div class="kurven">${long.map((l) => lineChart(l))}</div>` : h`<p class="leise">Für einen Verlauf braucht es dieselbe Messung in mindestens zwei Versionen. Das gibt es noch nicht.</p>`}
</section>
<section>${heading('Letzte Messungen')}
${measured.length ? lib.taken(measured).map((item) => h`<div class="absatz"><h3><a href="/i/${item.id}">${item.title}</a></h3><p class="leise">${item.version ? `Version ${item.version}, ` : ''}${date(item.captured_at ?? item.revised_at)}</p>${metricTable(item) ?? h`<p class="leise">Ohne einzelne Werte.</p>`}</div>`) : h`<p class="leise">Noch keine Messungen synchronisiert.</p>`}
</section>
<section id="probleme">${heading('Offene Probleme')}
${open.length || board.length ? h`<ul class="arbeit">${[...board.map((p) => ({ ...p, id: p.item })), ...open.map((i) => ({ title: i.title, text: i.summary, severity: i.data.severity, id: i.id }))]
    .map((p) => h`<li>${icon('warnung')}<b>${p.id && lib.get(p.id) ? h`<a href="/i/${p.id}">${p.title}</a>` : p.title}</b>${p.severity && h` <span class="schild">${SEVERITIES[p.severity]}</span>`}${p.text && h`<p>${p.text}</p>`}</li>`)}</ul>` : h`<p class="leise">Keine offenen Probleme eingetragen.</p>`}
${problems.length > open.length && h`<details class="falten"><summary>Gelöst <span class="zahl-leise">${problems.length - open.length}</span>${icon('runter')}</summary><ul class="liste">${problems.filter((i) => i.data.state === 'geloest').map((i) => row(i))}</ul></details>`}
</section>
${others.length > 0 && h`<section>${heading('Weitere Unterlagen')}<ul class="liste">${others.map((i) => row(i))}</ul></section>`}`,
  };
});
