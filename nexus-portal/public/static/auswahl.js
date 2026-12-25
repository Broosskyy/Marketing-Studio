// Choosing several items: a long press on a picture or the button in the head starts it. The choice survives going to another
// page, so a pack can be put together from several sections.
(() => {
  const { $, $$, el, icon, say, send, sheet, details, bestFile, shareFiles } = window.Nexus;
  const KEY = 'nexus-auswahl';
  const MOST = 100;
  let chosen;
  try { chosen = new Map(JSON.parse(sessionStorage.getItem(KEY) ?? '[]')); } catch { chosen = new Map(); }
  let bar = null;
  const cards = () => $$('main .karte[data-id]:not([data-fest])').filter((c) => !c.closest('form'));

  const save = () => sessionStorage.setItem(KEY, JSON.stringify([...chosen]));
  const nameOf = (card) => $('.karte-titel', card)?.textContent.trim() ?? card.dataset.id;

  function paint() {
    for (const card of cards()) {
      const on = chosen.has(card.dataset.id);
      card.classList.toggle('gewaehlt', on);
      const button = $('.haken', card);
      if (!button) continue;
      button.setAttribute('aria-pressed', String(on));
      button.replaceChildren(icon(on ? 'auswahl_an' : 'auswahl'));
    }
    if (bar) $('b', bar).textContent = chosen.size ? `${chosen.size} ausgewählt` : 'Tippe an, was dazugehört';
    for (const button of $$('.sammler-tat button', bar ?? document.createElement('i'))) button.disabled = !chosen.size;
  }

  function toggle(card) {
    const { id } = card.dataset;
    if (chosen.has(id)) chosen.delete(id);
    else if (chosen.size >= MOST) say(`Höchstens ${MOST} auf einmal.`);
    else chosen.set(id, nameOf(card));
    save();
    paint();
  }

  function start() {
    if (bar) return;
    document.body.classList.add('waehlt');
    for (const card of cards()) {
      if (!$('.haken', card)) card.append(el('button', { class: 'haken', type: 'button', 'aria-label': `${nameOf(card)} auswählen` }));
    }
    const act = (name, text, action) => el('button', { type: 'button', onclick: () => action().catch((error) => say(error.message)) }, icon(name), text);
    bar = el('div', { class: 'sammler', role: 'group', 'aria-label': 'Auswahl' },
      el('div', { class: 'sammler-kopf' }, el('b', { 'aria-live': 'polite' }), el('button', { type: 'button', 'aria-label': 'Auswahl beenden', onclick: stop }, icon('zu'))),
      el('div', { class: 'sammler-tat' },
        act('pakete', 'Paket', async () => { location.assign(`/pakete/neu?items=${[...chosen.keys()].join(',')}`); }),
        act('teilen', 'Teilen', share),
        act('bogen', 'Bogen', contactSheet),
        act('favorit', 'Merken', async () => {
          for (const id of chosen.keys()) await send('/aktion/merken', { item: id, kind: 'favorit', an: true });
          say(`${chosen.size} als Favorit gemerkt.`);
        })));
    document.body.append(bar);
    paint();
  }
  function stop() {
    chosen.clear();
    save();
    paint();
    bar?.remove();
    bar = null;
    document.body.classList.remove('waehlt');
  }

  async function share() {
    const items = await details([...chosen.keys()]);
    if (!items.length) throw new Error('In der Auswahl sind keine Bilder oder Videos.');
    if (items.length > 10) say('Es gehen höchstens 10 Dateien auf einmal, geteilt werden die ersten 10.');
    await shareFiles(items.slice(0, 10).map(bestFile), 'Nexus Ascension');
  }

  // All chosen pictures on one sheet with their names: one file instead of many, made on the device.
  async function contactSheet() {
    const items = (await details([...chosen.keys()])).filter((i) => i.view || i.poster || i.thumb);
    if (!items.length) throw new Error('In der Auswahl sind keine Bilder.');
    const state = el('p', { class: 'leise' }, 'Der Bogen wird gezeichnet …');
    const { box } = sheet('Bogen', state);
    const WIDTH = 2000;
    const GAP = 28;
    const CAPTION = 74;
    const TOP = 150;
    const loaded = [];
    for (const item of items) {
      const file = (items.length > 24 ? item.thumb : null) ?? item.view ?? item.poster ?? item.thumb;
      try {
        const response = await fetch(file.url);
        if (response.ok) loaded.push({ item, image: await createImageBitmap(await response.blob()) });
      } catch { /* one missing picture does not spoil the sheet */ }
      state.textContent = `${loaded.length} von ${items.length} Bildern geladen …`;
    }
    if (!loaded.length) { state.textContent = 'Die Bilder ließen sich nicht laden.'; return; }
    await Promise.all(['600 54px Jost', '500 28px Barlow', '600 30px Jost'].map((f) => document.fonts.load(f)));

    // Rows of equal height like in the gallery, nothing is cut off. The row height shrinks until the sheet fits on a phone.
    let rows;
    let total;
    for (let height = loaded.length < 3 ? 900 : loaded.length < 7 ? 640 : 460; height > 120; height *= 0.85) {
      rows = [];
      let row = [];
      let width = 0;
      for (const entry of loaded) {
        const w = (entry.image.width / entry.image.height) * height;
        if (row.length && width + w + GAP * (row.length + 2) > WIDTH * 1.12) { rows.push(row); row = []; width = 0; }
        row.push(entry);
        width += w;
      }
      if (row.length) rows.push(row);
      total = TOP + GAP;
      rows = rows.map((r) => {
        const ratio = r.reduce((n, e) => n + e.image.width / e.image.height, 0);
        const own = Math.min(height * 1.25, (WIDTH - GAP * (r.length + 1)) / ratio);
        total += own + CAPTION + GAP;
        return { list: r, height: own };
      });
      if (total <= 7000) break;
    }
    const canvas = el('canvas');
    canvas.width = Math.round(Math.min(WIDTH, Math.max(900, ...rows.map((r) => r.list.reduce((n, e) => n + (e.image.width / e.image.height) * r.height + GAP, GAP)))));
    canvas.height = Math.round(total);
    const c = canvas.getContext('2d');
    c.fillStyle = '#141d33';
    c.fillRect(0, 0, canvas.width, canvas.height);
    c.fillStyle = '#f5eddd';
    c.font = '600 54px Jost';
    c.fillText('Nexus Ascension', GAP, 78);
    c.font = '500 30px Barlow';
    c.fillStyle = '#c5cbdc';
    c.fillText(`${loaded.length} ${loaded.length === 1 ? 'Bild' : 'Bilder'}, ${new Date().toLocaleDateString('de-DE', { day: 'numeric', month: 'long', year: 'numeric' })}`, GAP, 122);
    let y = TOP;
    const cut = (text, most) => {
      let out = text;
      while (out.length > 3 && c.measureText(out).width > most) out = `${out.slice(0, -2).trimEnd()}…`;
      return out;
    };
    for (const row of rows) {
      let x = GAP;
      for (const { item, image } of row.list) {
        const w = (image.width / image.height) * row.height;
        c.drawImage(image, x, y, w, row.height);
        c.font = '600 28px Jost';
        c.fillStyle = '#f5eddd';
        c.fillText(cut(item.title, w), x, y + row.height + 34);
        c.font = '500 24px Barlow';
        c.fillStyle = '#c5cbdc';
        c.fillText(cut([item.origin, item.version && `Version ${item.version}`, `Fassung ${item.rev}`].filter(Boolean).join(', '), w), x, y + row.height + 64);
        x += w + GAP;
      }
      y += row.height + CAPTION + GAP;
    }
    const blob = await new Promise((done) => { canvas.toBlob(done, 'image/jpeg', 0.9); });
    const url = URL.createObjectURL(blob);
    const file = { url, name: `nexus-bogen-${new Date().toISOString().slice(0, 10)}.jpg`, type: 'image/jpeg', bytes: blob.size };
    box.addEventListener('close', () => setTimeout(() => URL.revokeObjectURL(url), 60_000));
    state.replaceWith(el('img', { src: url, alt: `Bogen mit ${loaded.length} Bildern`, width: canvas.width, height: canvas.height }),
      el('div', { class: 'knopf-reihe' },
        el('button', { class: 'knopf haupt', type: 'button', onclick: () => shareFiles([file], 'Nexus Ascension') }, icon('teilen'), 'Teilen'),
        el('a', { class: 'knopf', href: url, download: file.name }, icon('laden'), 'Speichern')));
  }

  if (cards().length) {
    $('.kopf-luft')?.after(el('button', { class: 'kopf-knopf wahl-an', type: 'button', 'aria-label': 'Mehrere auswählen', title: 'Mehrere auswählen', onclick: () => (bar ? stop() : start()) }, icon('bogen')));
  }
  // The pack is made: the choice has done its work.
  if (location.pathname.startsWith('/pakete/') && new URLSearchParams(location.search).has('neu')) { chosen.clear(); save(); }
  if (chosen.size && cards().length) start();

  // Long press. A finger that moves is scrolling, not choosing.
  let timer = 0;
  let from = null;
  let pressed = false;
  const card = (event) => { const c = event.target.closest?.('.karte[data-id]:not([data-fest])'); return c && !c.closest('form') ? c : null; };
  document.addEventListener('pointerdown', (event) => {
    pressed = false;
    clearTimeout(timer);
    if (bar || event.button > 0 || !card(event)) return;
    from = { x: event.clientX, y: event.clientY };
    timer = setTimeout(() => { pressed = true; navigator.vibrate?.(15); start(); toggle(card(event)); }, 480);
  });
  document.addEventListener('pointermove', (event) => { if (from && Math.hypot(event.clientX - from.x, event.clientY - from.y) > 10) clearTimeout(timer); });
  for (const name of ['pointerup', 'pointercancel', 'scroll']) document.addEventListener(name, () => clearTimeout(timer), true);
  document.addEventListener('contextmenu', (event) => { if (pressed || (event.pointerType === 'touch' && card(event))) event.preventDefault(); });
  document.addEventListener('click', (event) => {
    if (pressed) { pressed = false; event.preventDefault(); event.stopPropagation(); return; }
    const button = event.target.closest('.haken');
    if (button) { event.preventDefault(); toggle(button.closest('.karte')); }
  }, true);
})();
