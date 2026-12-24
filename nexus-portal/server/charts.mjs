// Small line charts, one measure each, drawn on the server. The table below every chart carries all values.
import { h, raw } from './html.mjs';
import { compareVersions, date, number } from './format.mjs';
import { RESULTS } from './words.mjs';
import { icon, table } from './layout.mjs';

const W = 320;
const H = 132;
const LEFT = 40;
const RIGHT = 14;
const TOP = 12;
const BOTTOM = 24;

function steps(low, high) {
  const span = high - low || Math.abs(high) || 1;
  const rough = span / 3;
  const power = 10 ** Math.floor(Math.log10(rough));
  const step = [1, 2, 2.5, 5, 10].map((n) => n * power).find((s) => s >= rough);
  const out = [];
  for (let v = Math.floor(low / step) * step; v < high + step * 0.999 && out.length < 8; v += step) out.push(Number(v.toPrecision(12)));
  return out;
}

export function better(metric, from, to) {
  if (from === to || !metric.better) return null;
  return (to < from) === (metric.better === 'low');
}

// points: [{version, value, at, source}] in the order of time
export function lineChart({ name, unit, limit, better: direction, points }) {
  const values = points.map((p) => p.value);
  const all = Number.isFinite(limit) ? [...values, limit] : values;
  // Counts and shares start at zero unless the values lie far away from it; then the axis says where it starts.
  const low = Math.min(...all);
  const high = Math.max(...all);
  const ticks = steps(low >= 0 && low < high * 0.6 ? 0 : low, high);
  const [bottom, top] = [ticks[0], ticks.at(-1)];
  const x = (i) => (points.length === 1 ? (LEFT + W - RIGHT) / 2 : LEFT + (i / (points.length - 1)) * (W - LEFT - RIGHT));
  const y = (v) => TOP + (1 - (v - bottom) / (top - bottom || 1)) * (H - TOP - BOTTOM);
  const n = (v) => v.toFixed(1);
  const last = points.at(-1);
  const before = points.at(-2);
  const good = before ? better({ better: direction }, before.value, last.value) : null;
  const change = before && last.value !== before.value
    ? `${last.value > before.value ? '+' : '−'}${number(Math.abs(last.value - before.value))} seit ${before.version ?? date(before.at)}` : before ? 'unverändert' : 'erste Messung';
  return h`<figure class="kurve" data-punkte="${JSON.stringify(points.map((p, i) => [Number(n(x(i))), Number(n(y(p.value))), `${number(p.value)}${unit ? ` ${unit}` : ''}`, `Version ${p.version ?? '?'}, ${date(p.at)}`]))}">
<figcaption><b>${name}<br><small${good !== null && h` class="${good ? 'besser' : 'schlechter'}"`}>${change}${good !== null && (good ? ', besser' : ', schlechter')}</small></b><span>${number(last.value)}${unit && h` <small>${unit}</small>`}</span></figcaption>
<div class="kurve-bild"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${name}: ${points.map((p) => `${p.version ?? ''} ${number(p.value)}`).join(', ')} ${unit ?? ''}" tabindex="0">
${ticks.map((t) => h`<path class="netz" d="M${LEFT} ${n(y(t))}H${W - RIGHT}"/><text x="${LEFT - 7}" y="${n(y(t) + 4)}" text-anchor="end">${number(t)}</text>`)}
${Number.isFinite(limit) && h`<path class="grenze" d="M${LEFT} ${n(y(limit))}H${W - RIGHT}"/><text x="${W - RIGHT}" y="${n(y(limit) + (y(limit) < TOP + 14 ? 13 : -5))}" text-anchor="end">Grenze ${number(limit)}</text>`}
${points.length > 1 && h`<path class="linie" d="${raw(points.map((p, i) => `${i ? 'L' : 'M'}${n(x(i))} ${n(y(p.value))}`).join(''))}"/>`}
${points.length < 9 && points.slice(0, -1).map((p, i) => h`<circle class="punkt" cx="${n(x(i))}" cy="${n(y(p.value))}" r="4"/>`)}
<circle class="punkt" cx="${n(x(points.length - 1))}" cy="${n(y(last.value))}" r="5"/>
<text x="${points.length > 1 ? LEFT : (LEFT + W - RIGHT) / 2}" y="${H - 6}"${points.length === 1 && h` text-anchor="middle"`}>${points[0].version ?? date(points[0].at)}</text>
${points.length > 1 && h`<text x="${W - RIGHT}" y="${H - 6}" text-anchor="end">${last.version ?? date(last.at)}</text>`}
</svg></div>
<details><summary>Werte als Tabelle</summary>${table(['Version', { text: unit || 'Wert', num: true }, 'Gemessen', 'Quelle'],
    points.toReversed().map((p) => [p.version ?? '', number(p.value), date(p.at), p.source ?? 'nicht genannt']), { caption: name })}</details>
</figure>`;
}

// Same names over versions and revisions become one line. rows: np_revs of kind "messung", oldest first.
export function series(rows) {
  const out = new Map();
  for (const row of rows) {
    for (const m of row.content?.data?.metrics ?? []) {
      const value = Number.isFinite(m.value) ? m.value : m.after;
      if (typeof m.name !== 'string' || !Number.isFinite(value)) continue;
      const key = `${m.name}|${m.unit ?? ''}`;
      const version = row.version ?? row.content.version ?? null;
      const at = row.content.captured_at ?? row.created_at;
      const line = out.get(key) ?? { name: m.name, unit: m.unit ?? '', points: [] };
      Object.assign(line, { limit: Number.isFinite(m.limit) ? m.limit : null, better: m.better, item: row.item });
      // A repeated measurement of the same version replaces the older one.
      line.points = line.points.filter((p) => version === null || p.version !== version);
      line.points.push({ version, value, at, source: m.source });
      out.set(key, line);
    }
  }
  for (const line of out.values()) line.points.sort((a, b) => compareVersions(a.version, b.version) || Date.parse(a.at) - Date.parse(b.at));
  return [...out.values()];
}

export const resultIcon = { bestanden: 'bestanden', fehlgeschlagen: 'fehlgeschlagen', nicht_getestet: 'nicht_getestet', vorbereitet: 'vorbereitet_test' };
export const resultLabel = (result) => (RESULTS[result] ? h`<span class="ergebnis e-${result}">${icon(resultIcon[result])}${RESULTS[result]}</span>` : null);

// Passed of all, failed ones in their own colour, the numbers stand beside it.
export function testBar({ passed, failed, errors }) {
  const total = passed + failed + errors;
  if (!total) return null;
  const good = (passed / total) * 100;
  return h`<svg class="balken" viewBox="0 0 100 10" preserveAspectRatio="none" aria-hidden="true"><path class="spur" d="M0 0h100v10H0z"/><path class="gut" d="M0 0h${good.toFixed(2)}v10H0z"/>${total > passed && h`<path class="schlecht" d="M${Math.min(99, good + 0.6).toFixed(2)} 0H100v10H${Math.min(99, good + 0.6).toFixed(2)}z"/>`}</svg>`;
}
