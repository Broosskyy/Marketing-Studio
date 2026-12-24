// Larger pieces used by the private pages and by the public review packs.
import { h } from '../html.mjs';
import { bytes, number, seconds } from '../format.mjs';
import { altText, icon, image, pictureOf, table } from '../layout.mjs';

const ENDING = { 'image/webp': 'webp', 'image/jpeg': 'jpg', 'image/png': 'png', 'video/mp4': 'mp4', 'text/csv': 'csv', 'application/json': 'json' };
export const fileName = (item, file) => `${item.id}_fassung-${item.rev}.${ENDING[file.type] ?? file.path.split('.').pop()}`;
export const downloadUrl = (url, name) => `${url}${url.includes('?') ? '&' : '?'}download=${encodeURIComponent(name)}`;

export function videoTag(item, urls, { controls = true, muted = false, preload = 'metadata' } = {}) {
  const file = item.files.video;
  if (!file || !urls[file.path]) return null;
  const poster = pictureOf(item, 'poster') ?? pictureOf(item, 'view');
  return h`<video src="${urls[file.path]}"${poster && urls[poster.path] && h` poster="${urls[poster.path]}"`}${file.w && file.h && h` width="${file.w}" height="${file.h}"`} preload="${preload}" playsinline${controls && h` controls`}${muted && h` muted`}${file.fps && h` data-fps="${file.fps}"`}${typeof file.audio === 'boolean' && h` data-ton="${file.audio ? 'ja' : 'nein'}"`} aria-label="${altText(item)}"></video>`;
}

export function film(item, urls) {
  const video = videoTag(item, urls);
  if (!video) return h`<p class="leer">Das Video ist noch nicht verfügbar.</p>`;
  const { audio, fps } = item.files.video;
  return h`<div class="film" data-film>${video}
<div class="film-tafel"><span class="film-zeit" data-zeit>${seconds(item.files.video.seconds)} lang${fps && `, ${number(fps)} Bilder je Sekunde`}${audio === false ? ', ohne Ton' : audio && ', mit Ton'}</span></div></div>`;
}

const side = (item, urls, text) => (item ? h`<figure><figcaption>${text}</figcaption>${item.files.video ? videoTag(item, urls, { muted: true }) : image(item, urls, { role: 'view', eager: true }) ?? h`<p class="leer">Kein Bild</p>`}</figure>` : h`<figure><figcaption>${text}</figcaption><p class="leer">Nicht mehr im Portal</p></figure>`);

export function pair({ before, after, label, beforeText = 'Vorher', afterText = 'Nachher' }, urls) {
  const videos = before?.files.video && after?.files.video;
  return h`<section class="paar" data-paar="${videos ? 'video' : 'bild'}">
${label && h`<h3 class="paar-titel">${label}</h3>`}
<div class="paar-feld neben">${side(before, urls, beforeText)}${side(after, urls, afterText)}</div>
</section>`;
}

export function comparedValues(metrics) {
  if (!metrics?.length) return null;
  return h`${table(['Messwert', { text: 'Vorher', num: true }, { text: 'Nachher', num: true }, 'Änderung', 'Quelle'], metrics.map((m) => {
    const change = m.after - m.before;
    const known = Number.isFinite(change);
    const good = known && change !== 0 && m.better ? (change < 0) === (m.better === 'low') : null;
    const share = known && m.before ? ` (${change > 0 ? '+' : '−'}${number(Math.abs(Math.round((change / Math.abs(m.before)) * 1000) / 10))} %)` : '';
    const unit = m.unit ? ` ${m.unit}` : '';
    return [m.name, `${number(m.before)}${unit}`, `${number(m.after)}${unit}`,
      known ? h`<span class="${good === null ? '' : good ? 'besser' : 'schlechter'}">${change === 0 ? 'gleich' : `${change > 0 ? '+' : '−'}${number(Math.abs(change))}${unit}${share}`}${good !== null && (good ? ', besser' : ', schlechter')}</span>` : 'nicht berechenbar',
      h`<span class="quelle">${m.source ?? 'nicht genannt'}</span>`];
  }), { caption: 'Gemessene Werte' })}`;
}

export function facts(list) {
  const rows = (list ?? []).filter((f) => f && typeof f.name === 'string' && f.value !== undefined && f.value !== null);
  return rows.length ? h`<dl class="fakten">${rows.map((f) => h`<dt>${f.name}</dt><dd>${typeof f.value === 'number' ? number(f.value) : f.value}</dd>`)}</dl>` : null;
}

export function buildFacts(item) {
  const d = item.data;
  return h`${facts([
    { name: 'Version', value: d.version ?? item.version },
    { name: 'Gerät', value: d.platform },
    { name: 'Gebaut', value: d.built_at ? new Intl.DateTimeFormat('de-DE', { dateStyle: 'long', timeStyle: 'short', timeZone: 'Europe/Berlin' }).format(new Date(d.built_at)) : null },
    { name: 'Größe', value: d.bytes ? bytes(d.bytes) : null },
    { name: 'Prüfsumme', value: d.sha256 ? h`<code class="summe">${d.sha256}</code>` : null },
  ])}
${typeof d.download === 'string' && /^https:\/\//.test(d.download) ? h`<p class="knopf-reihe"><a class="knopf haupt" href="${d.download}" rel="noopener noreferrer">${icon('laden')}Herunterladen</a></p>`
    : h`<p class="leise absatz">Diesen Build gibt es nur am PC. Er ist zu groß für den Speicher des Portals.</p>`}
${d.changes?.length > 0 && h`<h3 class="absatz">Änderungen</h3><ul>${d.changes.map((c) => h`<li>${c}</li>`)}</ul>`}
${d.problems?.length > 0 && h`<h3 class="absatz">Bekannte Probleme</h3><ul>${d.problems.map((c) => h`<li>${c}</li>`)}</ul>`}`;
}
