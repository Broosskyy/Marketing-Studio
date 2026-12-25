// Full screen viewer: swipe, pinch, double tap, pan, keys. Without it a picture simply opens its page.
(() => {
  const { $, $$, el, icon, say, copy, shareFiles, details, bestFile } = window.Nexus;
  const MOST = 8;
  let open = null;

  function listAround(link) {
    const cards = new Map();
    for (const a of $$('[data-schau]')) {
      const card = a.closest('[data-id]');
      if (!card || card.hidden || card.closest('[hidden]') || cards.has(card.dataset.id)) continue;
      cards.set(card.dataset.id, a);
    }
    const own = link.closest('[data-id]').dataset.id;
    cards.set(own, link);
    return { items: [...cards].map(([id, a]) => ({ id, link: a, thumb: $('img', a)?.currentSrc || $('img', a)?.src || null, title: a.dataset.titel ?? a.getAttribute('aria-label') ?? $('img', a)?.alt ?? '' })), start: [...cards.keys()].indexOf(own) };
  }

  // On the pages of a review pack the addresses stand on the link itself, in the portal the server is asked.
  async function info(item) {
    if (item.info) return item.info;
    const { bild, voll } = item.link.dataset;
    if (bild) item.info = { id: item.id, rev: 1, title: item.title, view: { url: bild }, full: { url: voll, type: null } };
    else {
      const at = open.items.indexOf(item);
      const near = open.items.slice(Math.max(0, at - 3), at + 9);
      const found = await details(near.map((i) => i.id));
      for (const entry of found) { const to = open.items.find((i) => i.id === entry.id); if (to) to.info = entry; }
    }
    return item.info ?? null;
  }

  function build() {
    const tool = (name, text, action) => el('button', { type: 'button', onclick: action }, icon(name), text);
    const track = el('div', { class: 'schau-bahn' }, ...[0, 1, 2].map(() => el('div', { class: 'schau-platz' })));
    const area = el('div', { class: 'schau-flaeche' }, track);
    const title = el('div', { class: 'schau-titel' });
    const number = el('div', { class: 'schau-n' });
    const page = el('a', { class: 'tat', href: '#' }, icon('freigegeben'), 'Beurteilen');
    const box = el('dialog', { class: 'schau', 'aria-label': 'Vollbild' }, area,
      el('div', { class: 'schau-oben' }, title, number, el('button', { type: 'button', 'aria-label': 'Schließen', onclick: () => close() }, icon('zu'))),
      el('button', { type: 'button', class: 'schau-pfeil vorher', 'aria-label': 'Vorheriges', onclick: () => step(-1) }, icon('links')),
      el('button', { type: 'button', class: 'schau-pfeil naechstes', 'aria-label': 'Nächstes', onclick: () => step(1) }, icon('rechts')),
      el('div', { class: 'schau-unten' },
        tool('teilen', 'Teilen', async () => { const i = await info(current()); if (i) shareFiles([bestFile(i)], i.title); }),
        tool('laden', 'Original', async () => {
          const file = bestFile(await info(current()));
          const link = el('a', { href: `${file.url}${file.url.includes('?') ? '&' : '?'}download=${encodeURIComponent(file.name)}`, download: file.name });
          document.body.append(link); link.click(); link.remove();
        }),
        tool('link', 'Link', async () => { const i = await info(current()); copy(new URL(i.page ?? i.full.url, location.href).href); }),
        document.documentElement.requestFullscreen && tool('vollbild', 'Vollbild', () => (document.fullscreenElement ? document.exitFullscreen() : box.requestFullscreen().catch(() => {}))),
        page));
    return { box, area, track, title, number, page };
  }

  const current = () => open.items[open.at];

  function fill(place, item) {
    place.replaceChildren();
    place.dataset.id = item?.id ?? '';
    if (!item) return;
    const known = item.info;
    if (known?.video) {
      const video = el('video', { src: known.video.url, poster: known.poster?.url ?? known.view?.url, controls: true, playsinline: true, preload: 'metadata' });
      place.append(video);
      return;
    }
    const img = el('img', { alt: item.title, draggable: 'false', src: known?.view?.url ?? item.thumb });
    place.append(img);
    if (known?.view && item.thumb && known.view.url !== item.thumb) {
      // The small picture stands there until the large one has arrived.
      img.src = item.thumb;
      const large = new Image();
      large.onload = () => { if (img.isConnected && !img.dataset.voll) img.src = large.src; };
      large.src = known.view.url;
    }
  }

  function draw() {
    const { track, title, number, page, items, at } = open;
    [-1, 0, 1].forEach((d, i) => fill(track.children[i], items[at + d] ?? null));
    open.zoom = { s: 1, x: 0, y: 0 };
    slide(0, false);
    const item = current();
    title.textContent = item.info ? [item.info.title, item.info.origin, item.info.statusText].filter(Boolean).join(', ') : item.title;
    number.textContent = items.length > 1 ? `${at + 1} von ${items.length}` : '';
    page.hidden = Boolean(item.link.dataset.bild);
    if (!page.hidden) page.href = `/i/${item.id}`;
    $('.schau-pfeil.vorher', open.box).hidden = at === 0;
    $('.schau-pfeil.naechstes', open.box).hidden = at === items.length - 1;
  }

  async function show(at) {
    open.at = at;
    draw();
    const item = current();
    const neighbours = [item, open.items[at + 1], open.items[at - 1]].filter((i) => i && !i.info);
    if (!neighbours.length) return;
    try {
      for (const i of neighbours) await info(i);
    } catch (error) {
      say(error.message);
      return;
    }
    if (open && current() === item && open.zoom.s === 1 && !open.moving) draw();
  }

  function slide(px, smooth) {
    const { track, area } = open;
    track.style.transition = smooth && !matchMedia('(prefers-reduced-motion: reduce)').matches ? 'transform .22s ease-out' : 'none';
    track.style.transform = `translateX(${px - area.clientWidth}px)`;
  }

  function step(d) {
    const to = open.at + d;
    if (to < 0 || to >= open.items.length) { slide(0, true); return; }
    $('video', open.track.children[1])?.pause();
    slide(-d * open.area.clientWidth, true);
    open.moving = true;
    setTimeout(() => { if (!open) return; open.moving = false; show(to); }, matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : 230);
  }

  // Zoom: the picture fills its place, x and y move it, s enlarges it from the upper left corner.
  function apply(smooth) {
    const img = $('img', open.track.children[1]);
    if (!img) return;
    const [w, h] = [open.area.clientWidth, open.area.clientHeight];
    const ratio = (img.naturalWidth || w) / (img.naturalHeight || h);
    const [cw, ch] = w / h > ratio ? [h * ratio, h] : [w, w / ratio];
    const z = open.zoom;
    z.s = Math.min(MOST, Math.max(1, z.s));
    const hold = (value, size, content) => {
      const edge = ((size - content) / 2) * z.s;
      const space = size - content * z.s;
      return space > 0 ? space / 2 - edge : Math.min(-edge, Math.max(space - edge, value));
    };
    z.x = hold(z.x, w, cw);
    z.y = hold(z.y, h, ch);
    img.style.transition = smooth ? 'transform .18s ease-out' : 'none';
    img.style.transform = z.s === 1 ? '' : `translate(${z.x}px, ${z.y}px) scale(${z.s})`;
    const full = current().info?.full;
    if (z.s > 1.4 && full && !img.dataset.voll) {
      img.dataset.voll = '1';
      const large = new Image();
      large.onload = () => { if (img.isConnected) img.src = large.src; };
      large.src = full.url;
    }
  }
  function zoomAt(px, py, s, smooth) {
    const z = open.zoom;
    const next = Math.min(MOST, Math.max(1, s));
    z.x = px - ((px - z.x) / z.s) * next;
    z.y = py - ((py - z.y) / z.s) * next;
    z.s = next;
    apply(smooth);
  }

  function gestures(area) {
    const fingers = new Map();
    let start = null;
    let lastTap = 0;
    let tapTimer = 0;
    const middle = () => { const p = [...fingers.values()]; return { x: (p[0].x + p[1].x) / 2, y: (p[0].y + p[1].y) / 2, d: Math.hypot(p[0].x - p[1].x, p[0].y - p[1].y) }; };
    area.addEventListener('pointerdown', (event) => {
      if (event.target.closest('video') || open.moving || event.button > 0) return;
      area.setPointerCapture(event.pointerId);
      fingers.set(event.pointerId, { x: event.clientX, y: event.clientY });
      if (fingers.size === 1) start = { x: event.clientX, y: event.clientY, t: event.timeStamp, zx: open.zoom.x, zy: open.zoom.y, way: null, moved: false };
      else if (fingers.size === 2) start = { ...start, pinch: middle(), s: open.zoom.s, zx: open.zoom.x, zy: open.zoom.y, moved: true };
    });
    area.addEventListener('pointermove', (event) => {
      if (!fingers.has(event.pointerId) || !start) return;
      fingers.set(event.pointerId, { x: event.clientX, y: event.clientY });
      if (fingers.size >= 2 && start.pinch) {
        const now = middle();
        const s = Math.min(MOST, Math.max(1, start.s * (now.d / start.pinch.d)));
        open.zoom = { s, x: now.x - ((start.pinch.x - start.zx) / start.s) * s, y: now.y - ((start.pinch.y - start.zy) / start.s) * s };
        apply(false);
        return;
      }
      const [dx, dy] = [event.clientX - start.x, event.clientY - start.y];
      if (!start.moved && Math.hypot(dx, dy) < 8) return;
      start.moved = true;
      if (start.pinch) return;
      if (open.zoom.s > 1) { open.zoom.x = start.zx + dx; open.zoom.y = start.zy + dy; apply(false); return; }
      start.way ??= Math.abs(dx) > Math.abs(dy) ? 'x' : 'y';
      if (start.way === 'x') {
        const end = (dx > 0 && open.at === 0) || (dx < 0 && open.at === open.items.length - 1);
        slide(end ? dx / 3 : dx, false);
      } else open.box.style.setProperty('opacity', String(Math.max(0.4, 1 - Math.max(0, dy) / 500)));
    });
    const up = (event) => {
      if (!fingers.delete(event.pointerId) || !start) return;
      if (fingers.size) {
        const [rest] = fingers.values();
        start = { ...start, x: rest.x, y: rest.y, zx: open.zoom.x, zy: open.zoom.y, pinch: null, moved: true, way: 'fertig' };
        return;
      }
      const [dx, dy] = [event.clientX - start.x, event.clientY - start.y];
      const was = start;
      start = null;
      open.box.style.removeProperty('opacity');
      if (event.type === 'pointercancel') { slide(0, true); return; }
      if (was.moved) {
        if (open.zoom.s > 1 || was.way === 'fertig') return;
        const speed = Math.abs(dx) / Math.max(1, event.timeStamp - was.t);
        if (was.way === 'x' && (Math.abs(dx) > open.area.clientWidth * 0.28 || (speed > 0.45 && Math.abs(dx) > 30))) step(dx < 0 ? 1 : -1);
        else if (was.way === 'y' && dy > 130) close();
        else slide(0, true);
        return;
      }
      clearTimeout(tapTimer);
      if (event.timeStamp - lastTap < 300) {
        lastTap = 0;
        if (open.zoom.s > 1) { open.zoom = { s: 1, x: 0, y: 0 }; apply(true); } else zoomAt(event.clientX, event.clientY, 2.6, true);
      } else {
        lastTap = event.timeStamp;
        tapTimer = setTimeout(() => open?.box.classList.toggle('ruhig'), 300);
      }
    };
    area.addEventListener('pointerup', up);
    area.addEventListener('pointercancel', up);
    area.addEventListener('wheel', (event) => {
      if (event.target.closest('video')) return;
      event.preventDefault();
      zoomAt(event.clientX, event.clientY, open.zoom.s * Math.exp(-event.deltaY / 400), false);
    }, { passive: false });
  }

  function keys(event) {
    const [w, h] = [open.area.clientWidth / 2, open.area.clientHeight / 2];
    const act = {
      ArrowLeft: () => step(-1), ArrowRight: () => step(1), Home: () => show(0), End: () => show(open.items.length - 1),
      '+': () => zoomAt(w, h, open.zoom.s * 1.5, true), '-': () => zoomAt(w, h, open.zoom.s / 1.5, true), 0: () => zoomAt(w, h, 1, true),
      f: () => (document.fullscreenElement ? document.exitFullscreen() : open.box.requestFullscreen?.()),
    }[event.key];
    if (act && !event.ctrlKey && !event.metaKey && !event.altKey && !event.target.closest('video')) { event.preventDefault(); act(); }
  }

  // Closing goes through the history, so that the back gesture of the phone closes the picture and not the page.
  function close() {
    if (history.state?.schau) history.back();
    else end();
  }
  function end() {
    if (!open) return;
    if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
    const { box, items, at } = open;
    open = null;
    box.close();
    box.remove();
    removeEventListener('resize', fit);
    items[at].link.scrollIntoView({ block: 'nearest' });
    items[at].link.focus({ preventScroll: true });
  }
  const fit = () => { if (open) { slide(0, false); apply(false); } };
  addEventListener('popstate', end);

  function start(link) {
    const { items, start: at } = listAround(link);
    open = { ...build(), items, at, zoom: { s: 1, x: 0, y: 0 }, moving: false };
    document.body.append(open.box);
    open.box.addEventListener('cancel', (event) => { event.preventDefault(); close(); });
    open.box.addEventListener('keydown', keys);
    gestures(open.area);
    open.box.showModal();
    addEventListener('resize', fit);
    history.pushState({ ...history.state, schau: true }, '');
    show(at);
  }

  document.addEventListener('click', (event) => {
    const link = event.target.closest('[data-schau]');
    if (!link || event.defaultPrevented || event.ctrlKey || event.metaKey || event.shiftKey || event.button) return;
    if (event.target.closest('.stellen a')) return;
    event.preventDefault();
    start(link);
  });
  // Coming back with "forward" must not leave a dead entry behind.
  if (history.state?.schau) history.replaceState({ ...history.state, schau: false }, '');
})();
