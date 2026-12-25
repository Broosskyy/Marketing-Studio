// Helpers for all pages: messages, sheets, copying, sharing, filtering, charts. Everything also works without them, only slower.
(() => {
  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];
  const sprite = $('.i use')?.getAttribute('href').split('#')[0] ?? '/static/symbole.svg';

  // el('button', {class: 'knopf', onclick: f}, 'Text', child): text always goes in as text, never as HTML.
  function el(name, attributes = {}, ...children) {
    const node = document.createElement(name);
    for (const [key, value] of Object.entries(attributes)) {
      if (key.startsWith('on')) node.addEventListener(key.slice(2), value);
      else if (value === true) node.setAttribute(key, '');
      else if (value !== false && value !== null && value !== undefined) node.setAttribute(key, value);
    }
    node.append(...children.filter((c) => c !== null && c !== undefined && c !== false));
    return node;
  }
  function icon(name) {
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.setAttribute('class', 'i');
    svg.setAttribute('aria-hidden', 'true');
    const use = document.createElementNS('http://www.w3.org/2000/svg', 'use');
    use.setAttribute('href', `${sprite}#${name}`);
    svg.append(use);
    return svg;
  }

  let note = null;
  function say(text, { label, action, seconds = action ? 7 : 3.5 } = {}) {
    note?.remove();
    const box = el('div', { class: 'hinweis', role: 'status', popover: 'manual' }, el('span', {}, text));
    note = box;
    const close = () => { clearTimeout(timer); box.remove(); if (note === box) note = null; };
    if (action) box.append(el('button', { type: 'button', onclick: () => { close(); action(); } }, label));
    const timer = setTimeout(close, seconds * 1000);
    document.body.append(box);
    // As a popover the note also lies above open sheets.
    box.showPopover?.();
  }

  async function send(url, body) {
    let response;
    try {
      response = await fetch(url, { method: 'POST', headers: { 'content-type': 'application/json', accept: 'application/json' }, body: JSON.stringify(body) });
    } catch {
      throw new Error('Keine Verbindung. Es wurde nichts gespeichert.');
    }
    const answer = await response.json().catch(() => ({}));
    if (response.status === 401) location.assign(`/anmelden?weiter=${encodeURIComponent(location.pathname + location.search)}`);
    if (!response.ok) throw new Error(answer.message ?? 'Das hat nicht geklappt.');
    return answer;
  }

  function sheet(title, ...content) {
    const box = el('dialog', { class: 'blatt', 'aria-label': title });
    const close = () => box.close();
    box.append(el('div', { class: 'blatt-kopf' }, el('h2', {}, title), el('button', { class: 'blatt-zu', type: 'button', 'aria-label': 'Schließen', onclick: close }, icon('zu'))), ...content);
    box.addEventListener('click', (event) => { if (event.target === box) close(); });
    box.addEventListener('close', () => box.remove());
    document.body.append(box);
    box.showModal();
    return { box, close };
  }

  function ask(question, yes) {
    return new Promise((done) => {
      const { box, close } = sheet(question, el('div', { class: 'knopf-reihe' },
        el('button', { class: 'knopf haupt', type: 'button', onclick: () => { done(true); close(); } }, yes),
        el('button', { class: 'knopf', type: 'button', onclick: () => close() }, 'Abbrechen')));
      box.addEventListener('close', () => done(false));
    });
  }

  async function copy(text) {
    try {
      await navigator.clipboard.writeText(text);
      say('Kopiert.');
    } catch {
      const area = el('textarea', { readonly: true, rows: 6 });
      area.value = text;
      sheet('Zum Kopieren', area);
      area.select();
      // Without https there is no clipboard for pages, but the old way still works.
      if (document.execCommand('copy')) say('Kopiert.');
    }
  }

  const bytes = (n) => (n < 1e6 ? `${Math.round(n / 1e3)} KB` : `${(n / 1e6).toLocaleString('de-DE', { maximumFractionDigits: 1 })} MB`);

  async function shareLink({ url, title, text }) {
    if (!navigator.share) return copy(url ?? text);
    try {
      await navigator.share({ title, text, url });
    } catch (error) {
      if (error.name !== 'AbortError') copy(url ?? text);
    }
  }

  // Shares the files themselves. That is how pictures reach the app of ChatGPT: a link alone it may not be able to open.
  // list: [{url, name, type, bytes}]
  async function shareFiles(list, title) {
    const all = list.reduce((n, f) => n + (f.bytes ?? 0), 0);
    if (!navigator.canShare) return offerDownloads(list, 'Dieser Browser kann keine Dateien teilen. Du kannst sie speichern.');
    const state = el('p', { class: 'leise' }, `Lade ${list.length === 1 ? 'die Datei' : `${list.length} Dateien`}, ${bytes(all)} …`);
    const row = el('div', { class: 'knopf-reihe' });
    const { box, close } = sheet('Teilen', state, row);
    const stop = new AbortController();
    box.addEventListener('close', () => stop.abort());
    let files;
    try {
      let done = 0;
      files = await Promise.all(list.map(async (f) => {
        const response = await fetch(f.url, { signal: stop.signal });
        if (!response.ok) throw new Error('not there');
        const blob = await response.blob();
        done += 1;
        state.textContent = `${done} von ${list.length} geladen …`;
        return new File([blob], f.name, { type: f.type ?? blob.type });
      }));
    } catch {
      if (!stop.signal.aborted) { close(); say('Die Dateien ließen sich nicht laden.'); }
      return;
    }
    if (!navigator.canShare({ files })) { close(); offerDownloads(list, 'Diese Dateien nimmt das Teilen-Menü nicht an. Du kannst sie speichern.'); return; }
    const go = async () => {
      try {
        await navigator.share({ files, title });
        close();
      } catch (error) {
        // The browser only opens its menu shortly after a touch. If loading took too long, one more touch is needed.
        if (error.name === 'NotAllowedError') {
          state.textContent = `${files.length === 1 ? 'Die Datei ist' : 'Alle Dateien sind'} bereit.`;
          row.replaceChildren(el('button', { class: 'knopf haupt', type: 'button', onclick: go }, icon('teilen'), 'Jetzt teilen'));
        } else if (error.name === 'AbortError') close();
        else { close(); offerDownloads(list, 'Das Teilen hat nicht geklappt. Du kannst die Dateien speichern.'); }
      }
    };
    await go();
  }

  const withDownload = (f) => `${f.url}${f.url.includes('?') ? '&' : '?'}download=${encodeURIComponent(f.name)}`;
  function offerDownloads(list, text) {
    sheet('Speichern', el('p', { class: 'leise' }, text), el('div', { class: 'blatt-liste absatz' }, ...list.map((f) => el('a', { class: 'knopf', href: f.url.startsWith('blob:') ? f.url : withDownload(f), download: f.name }, icon('laden'), f.name))));
  }

  // Loads what the viewer and sharing need to know about some items.
  const known = new Map();
  async function details(ids) {
    const missing = [...new Set(ids)].filter((id) => !known.has(id));
    for (let i = 0; i < missing.length; i += 24) {
      const response = await fetch(`/daten/schau?ids=${missing.slice(i, i + 24).join(',')}`, { headers: { accept: 'application/json' } });
      if (!response.ok) throw new Error('Die Inhalte ließen sich nicht laden.');
      for (const item of await response.json()) known.set(item.id, item);
    }
    return ids.map((id) => known.get(id)).filter(Boolean);
  }
  const ENDING = { 'image/webp': 'webp', 'image/jpeg': 'jpg', 'image/png': 'png', 'video/mp4': 'mp4' };
  const bestFile = (item) => {
    const file = item.video ?? item.full ?? item.view;
    return file && { ...file, name: `${item.id}_fassung-${item.rev}.${ENDING[file.type] ?? 'bin'}` };
  };

  window.Nexus = { $, $$, el, icon, say, send, sheet, ask, copy, shareLink, shareFiles, offerDownloads, details, bestFile, bytes };

  // Parts that only make sense with a script.
  for (const node of $$('[data-nur-skript]')) node.hidden = false;
  for (const node of $$('[data-nur-ohne-skript]')) node.hidden = true;

  document.addEventListener('click', (event) => {
    const from = event.target.closest('[data-kopieren], [data-link-teilen], [data-text-teilen], [data-teilen]');
    if (!from) return;
    const { kopieren, linkTeilen, textTeilen, teilen, titel } = from.dataset;
    if (kopieren) copy(kopieren);
    else if (linkTeilen) shareLink({ url: linkTeilen, title: titel });
    else if (textTeilen) shareLink({ text: textTeilen, title: 'Nexus Ascension' });
    else if (teilen) details([teilen]).then(([item]) => shareFiles([bestFile(item)], item.title)).catch((error) => say(error.message));
  });
  document.addEventListener('focusin', (event) => { if (event.target.matches?.('[data-alles-markieren]')) event.target.select(); });
  document.addEventListener('change', (event) => { if (event.target.matches('[data-sofort]')) event.target.form.requestSubmit(); });

  document.addEventListener('submit', async (event) => {
    const { frage, ja } = event.target.dataset;
    if (!frage || event.target.dataset.sicher) return;
    event.preventDefault();
    if (await ask(frage, ja || 'Ja')) { event.target.dataset.sicher = '1'; event.target.requestSubmit(); }
  });

  // The date only matters together with its choice.
  const day = $('input[name="tag"]');
  if (day) {
    const field = day.closest('label');
    const show = () => { field.hidden = $('input[name="ablauf"]:checked')?.value !== 'tag'; day.required = !field.hidden; };
    document.addEventListener('change', show);
    show();
  }

  // Filters what is on the page while typing.
  for (const input of $$('[data-filtern]')) {
    const targets = $$('main .karte:not([data-fest]), main [data-filterbar]').map((node) => ({ node, text: `${node.textContent} ${node.dataset.id ?? ''}`.toLowerCase() }));
    input.addEventListener('input', () => {
      const words = input.value.toLowerCase().split(/\s+/).filter(Boolean);
      for (const { node, text } of targets) node.hidden = !words.every((w) => text.includes(w));
      for (const group of $$('[data-gruppe]')) group.hidden = !$('.karte:not([hidden]), [data-filterbar]:not([hidden])', group);
    });
  }

  if (matchMedia('(min-width: 1000px)').matches) for (const list of $$('[data-inhaltsliste]')) list.open = true;

  // Charts: the nearest point tells its value, by pointer and by arrow keys.
  for (const chart of $$('.kurve[data-punkte]')) {
    const points = JSON.parse(chart.dataset.punkte);
    const box = $('.kurve-bild', chart);
    const svg = $('svg', box);
    let tip = null;
    let pointer = null;
    let at = points.length - 1;
    const hide = () => { tip?.remove(); pointer?.remove(); tip = pointer = null; };
    const show = (i) => {
      at = i;
      const [x, y, value, label] = points[i];
      if (!tip) {
        tip = el('div', { class: 'zettel' });
        box.append(tip);
        pointer = document.createElementNS('http://www.w3.org/2000/svg', 'path');
        pointer.setAttribute('class', 'zeiger');
        svg.insertBefore(pointer, svg.firstChild);
      }
      tip.replaceChildren(el('b', {}, value), label);
      pointer.setAttribute('d', `M${x} 12V108`);
      const scale = svg.clientWidth / 320;
      const half = tip.offsetWidth / 2;
      tip.style.left = `${Math.min(box.clientWidth - half, Math.max(half, x * scale))}px`;
      tip.style.top = `${y * scale}px`;
    };
    const near = (event) => {
      const x = ((event.clientX - svg.getBoundingClientRect().left) / svg.clientWidth) * 320;
      show(points.reduce((best, p, i) => (Math.abs(p[0] - x) < Math.abs(points[best][0] - x) ? i : best), 0));
    };
    svg.addEventListener('pointermove', near);
    svg.addEventListener('pointerdown', near);
    svg.addEventListener('pointerleave', hide);
    svg.addEventListener('focus', () => { if (svg.matches(':focus-visible')) show(at); });
    svg.addEventListener('blur', hide);
    svg.addEventListener('keydown', (event) => {
      const step = { ArrowLeft: -1, ArrowRight: 1 }[event.key];
      if (step) { event.preventDefault(); show(Math.min(points.length - 1, Math.max(0, at + step))); }
    });
  }
})();
