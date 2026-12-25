// The calm frame around everything, and the small parts all pages share.
import { asset } from './assets.mjs';
import { h, jsonText, raw } from './html.mjs';
import { ago, seconds, time } from './format.mjs';
import { MATURITIES, ORIGINS, ORIGIN_TEXT, SECTIONS, STAGES } from './words.mjs';
import { STATUS, WAITING } from './status.mjs';

export const icon = (name) => h`<svg class="i" aria-hidden="true"><use href="${asset('symbole.svg')}#${name}"></use></svg>`;

const PLACES = [
  ['/', 'uebersicht', 'Übersicht'],
  ['/inhalte', 'inhalte', 'Inhalte'],
  ['/freigaben', 'freigaben', 'Freigaben'],
  ['/pakete', 'pakete', 'Pakete'],
  ['/suche', 'suche', 'Suche'],
];

function head(ctx, title, extra = null) {
  return h`<head>
<meta charset="utf-8">
<title>${title}</title>
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex, nofollow">
<meta name="color-scheme" content="dark">
<meta name="theme-color" content="#0f1629">
<meta name="format-detection" content="telephone=no">
<link rel="preload" href="/static/jost-500.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="${asset('portal.css')}">
<link rel="icon" href="${asset('zeichen.svg')}" type="image/svg+xml">
${extra}
</head>`;
}

const scripts = (ctx, names) => names.map((name) => h`<script src="${asset(name)}" nonce="${ctx.nonce}" defer></script>\n`);

export const brand = h`<svg class="zeichen" viewBox="0 0 32 32" aria-hidden="true"><path d="M4 28V12L12 4h4v24z"/><path d="M18 28V14h10v14z"/><circle cx="23" cy="8" r="4.500"/></svg>`;

// active: address of the place or the name of a section. bar: replaces the navigation at the bottom on phones.
export function page(ctx, { title, active = '', world = null, body, bar = null, back = null, js = [], main = '', wide = false }) {
  const waiting = ctx.waiting ?? 0;
  return h`<!doctype html>
<html lang="de"${world && h` data-welt="${world}"`}>
${head(ctx, `${title} | Nexus Ascension`, h`<link rel="manifest" href="${asset('portal.webmanifest')}" crossorigin="use-credentials">
<link rel="apple-touch-icon" href="${asset('zeichen-180.png')}">`)}
<body class="${bar ? 'mit-tafel' : ''}${wide ? ' weit' : ''}">
<a class="sprung" href="#inhalt">Zum Inhalt</a>
<header class="kopf">
  ${back ? h`<a class="kopf-zurueck" href="${back.href}">${icon('links')}<span>${back.text}</span></a>`
    : h`<a class="marke" href="/">${brand}<span>Nexus Ascension</span></a>`}
  <span class="kopf-luft"></span>
  <a class="kopf-knopf nur-gross" href="/suche" aria-label="Suche">${icon('suche')}</a>
  <a class="kopf-knopf" href="/einstellungen" aria-label="Einstellungen">${icon('einstellungen')}</a>
</header>
<nav class="leiste" aria-label="Hauptbereiche">
  <a class="marke" href="/">${brand}<span>Nexus Ascension</span></a>
  ${PLACES.map(([href, name, text]) => h`<a href="${href}"${active === href && h` aria-current="page"`}>${icon(name)}<span>${text}</span>${href === '/freigaben' && waiting > 0 && h`<b class="zahl" aria-label="${waiting} warten">${waiting > 99 ? '99+' : waiting}</b>`}</a>`)}
  <div class="leiste-bereiche">
    ${Object.entries(SECTIONS).map(([name, s]) => h`<a href="/${name}" data-welt="${name}"${active === name && h` aria-current="page"`}><i class="farbe"></i>${s.title}</a>`)}
  </div>
  <a class="leiste-unten" href="/einstellungen"${active === '/einstellungen' && h` aria-current="page"`}>${icon('einstellungen')}<span>Einstellungen</span></a>
</nav>
<main id="inhalt" class="${main}" tabindex="-1">
${body}
</main>
${bar}
${scripts(ctx, ['kern.js', 'schau.js', 'auswahl.js', ...js])}</body>
</html>`;
}

// Sign in, coupling, errors: night over the edges of many worlds.
export function doorPage(ctx, { title, body }) {
  return h`<!doctype html>
<html lang="de">
${head(ctx, `${title} | Nexus Ascension`)}
<body class="tuer">
<main class="tuer-karte">${brand}${body}</main>
<div class="schichten" aria-hidden="true">${['dokumente', 'welten', 'figuren', 'faehigkeiten', 'builds', 'piloten'].map((w) => h`<i data-welt="${w}"></i>`)}</div>
</body>
</html>`;
}

// Pages of a review pack: readable without a script, no way into the portal.
export function openPage(ctx, { title, extra, body, js = [], plain = false }) {
  if (plain) {
    return h`<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<title>${title}</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<link rel="stylesheet" href="${asset('einfach.css')}">
${extra}
</head>
<body>
${body}
</body>
</html>`;
  }
  return h`<!doctype html>
<html lang="de">
${head(ctx, title, extra)}
<body class="offen">
<header class="kopf"><span class="marke">${brand}<span>Nexus Ascension</span></span></header>
<main id="inhalt" tabindex="-1">
${body}
</main>
${scripts(ctx, ['kern.js', 'schau.js', ...js])}</body>
</html>`;
}

// The coloured plate that opens a section. Colour, pattern and edge belong to the section, the frame stays the same.
export function plate(world, { title = SECTIONS[world].title, text = SECTIONS[world].text, side = null } = {}) {
  return h`<header class="platte" data-welt="${world}"><div><h1>${title}</h1>${text && h`<p>${text}</p>`}</div>${side}</header>`;
}

export const heading = (title, { href = null, more = null, id = null } = {}) =>
  h`<div class="zwischen"><h2${id && h` id="${id}"`}>${title}</h2>${href && h`<a href="${href}">${more ?? 'Alle ansehen'}${icon('rechts')}</a>`}</div>`;

export const empty = (text, { more = null } = {}) => h`<div class="leer"><p>${text}</p>${more}</div>`;

// Labels: icon and word, never colour alone.
export const originLabel = (origin) => (ORIGINS[origin] ? h`<span class="schild h-${origin}" title="${ORIGIN_TEXT[origin]}">${icon(origin)}${ORIGINS[origin]}</span>` : null);
export const stageLabel = (stage) => (STAGES[stage] ? h`<span class="schild">${icon(stage)}${STAGES[stage]}</span>` : null);
export const maturityLabel = (maturity) => (MATURITIES[maturity] ? h`<span class="schild">${icon(maturity)}${MATURITIES[maturity]}</span>` : null);
export const statusLabel = (status, { short = false } = {}) =>
  h`<span class="stand s-${status}"${short && h` title="${STATUS[status]}"`}>${icon(status)}<span${short && h` class="vor"`}>${STATUS[status]}</span></span>`;

export function labels(item) {
  return h`<div class="schilder">${originLabel(item.origin)}${stageLabel(item.stage)}${maturityLabel(item.maturity)}${item.version && h`<span class="schild">Version ${item.version}</span>`}</div>`;
}

export const when = (t, now) => h`<time datetime="${t}" title="${time(t)}">${ago(t, now)}</time>`;

// Rows of pictures with equal height and nothing cut off: the class carries the ratio in steps of 0.05.
export function ratioClass(file) {
  const ratio = file?.w && file?.h ? file.w / file.h : 16 / 9;
  return `r${Math.round(Math.min(3, Math.max(0.4, ratio)) * 20) * 5}`;
}

export const pictureOf = (item, role = 'thumb') => item.files[role] ?? (role === 'thumb' ? item.files.poster ?? item.files.view : role === 'view' ? item.files.poster ?? item.files.thumb : null) ?? null;

// What a picture says to someone who cannot see it, and to a machine.
export function altText(item) {
  const origin = { spielbild: 'Spielbild', konzept: 'Konzeptbild, noch nicht im Spiel', rendering: 'Rendering, nicht aus dem laufenden Spiel', demonstrator: 'Technikprobe' }[item.origin];
  const first = (item.summary ?? '').split(/(?<=[.!?])\s/)[0].slice(0, 220);
  return [item.title, origin && `(${origin}${item.version ? `, Version ${item.version}` : ''})`, first && `: ${first}`].filter(Boolean).join(' ').replace(' :', ':');
}

export function image(item, urls, { role = 'thumb', eager = false, large = false } = {}) {
  const file = pictureOf(item, role);
  const src = file && urls[file.path];
  if (!src) return null;
  const view = large && pictureOf(item, 'view');
  const set = view && view !== file && urls[view.path] && file.w && view.w ? h` srcset="${src} ${file.w}w, ${urls[view.path]} ${view.w}w" sizes="(min-width: 1000px) 60vw, 100vw"` : null;
  return h`<img src="${src}"${set}${file.w && file.h && h` width="${file.w}" height="${file.h}"`} alt="${altText(item)}"${eager ? h` fetchpriority="high"` : h` loading="lazy" decoding="async"`}>`;
}

// One item in a list. "fit" keeps the ratio of the picture for the justified rows.
export function card(item, urls, { fit = false, eager = false, large = false, note = null } = {}) {
  const picture = image(item, urls, { eager, large });
  const file = pictureOf(item);
  const video = item.files.video;
  return h`<article class="karte${fit ? ` ${ratioClass(file)}` : file?.w / file?.h > 0.73 && file.w / file.h < 0.88 ? ' passt' : ''}" data-id="${item.id}" data-rev="${item.rev}" data-art="${item.kind}" data-welt="${item.section}"${WAITING.has(item.state.status) && h` data-wartet`}>
<a class="karte-bild${picture ? '' : ' ohne'}" href="/i/${item.id}"${picture && ['bild', 'video'].includes(item.kind) && h` data-schau`} aria-label="${item.title}">
${picture ?? h`<span class="karte-zeichen">${icon(SECTIONS[item.section] ? item.section : 'text')}</span>`}
${video && h`<span class="dauer">${icon('abspielen')}${seconds(video.seconds)}</span>`}
</a>
<div class="karte-fuss">
<a class="karte-titel" href="/i/${item.id}" tabindex="-1">${item.data.code && h`<span class="code">${item.data.code}</span> `}${item.title}</a>
<div class="karte-zeile">${originLabel(item.origin)}${note}${statusLabel(item.state.status, { short: true })}${item.favorit && h`<span class="stand" title="Favorit">${icon('favorit_an')}<span class="vor">Favorit</span></span>`}</div>
</div>
</article>`;
}

export const cards = (items, urls, options = {}) =>
  h`<div class="${options.fit ? 'reihen' : 'gitter'}${options.className ? ` ${options.className}` : ''}">${items.map((item, i) => card(item, urls, { ...options, note: typeof options.note === 'function' ? options.note(item) : options.note, eager: i < (options.first ?? 0) }))}</div>`;

export const pathsOf = (items, ...roles) => items.flatMap((item) => (roles.length ? roles : ['thumb']).map((role) => pictureOf(item, role)?.path)).filter(Boolean);

export function chips(list, label) {
  return h`<nav class="chips" aria-label="${label}">${list.filter(Boolean).map(({ href, text, on, n }) => h`<a href="${href}"${on && h` aria-current="true"`}>${text}${n !== undefined && h` <span class="zahl-leise">${n}</span>`}</a>`)}</nav>`;
}

export const table = (headers, rows, { caption = null, className = '' } = {}) => h`<div class="tabelle" tabindex="0" role="region" aria-label="${caption ?? 'Tabelle'}"><table class="${className}">${caption && h`<caption>${caption}</caption>`}
<thead><tr>${headers.map((c) => h`<th scope="col"${c.num && h` class="z"`}>${c.text ?? c}</th>`)}</tr></thead>
<tbody>${rows.map((row) => h`<tr>${row.map((cell, i) => (i === 0 ? h`<th scope="row">${cell}</th>` : h`<td${headers[i]?.num && h` class="z"`}>${cell}</td>`))}</tr>`)}</tbody></table></div>`;

export const dataBlock = (id, value) => h`<script type="application/json" id="${id}">${jsonText(value)}</script>`;
export { raw };
