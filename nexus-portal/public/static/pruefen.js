// Judging: the bar at the bottom, sheets for wishes and comments, marks in the picture, and the queue for one thumb.
(() => {
  const { $, el, icon, say, send, sheet, copy } = window.Nexus;
  const item = () => JSON.parse($('#stueck')?.textContent ?? 'null');
  const queue = () => $('.einzeln-karte[data-weiter]');

  // Queue: the next card is asked for as soon as one is on the screen.
  const ahead = new Map();
  function fetchCard(url) {
    if (!ahead.has(url)) {
      ahead.set(url, fetch(`${url}${url.includes('?') ? '&' : '?'}teil=1`).then((r) => { if (!r.ok) throw new Error('Die nächste Karte ließ sich nicht laden.'); return r.text(); }).then((text) => {
        const page = new DOMParser().parseFromString(text, 'text/html');
        const picture = $('.einzeln-bild img', page);
        if (picture) new Image().src = picture.src;
        return page;
      }));
      ahead.get(url).catch(() => ahead.delete(url));
    }
    return ahead.get(url);
  }
  const lookAhead = () => { const card = queue(); if (card) fetchCard(card.dataset.weiter).catch(() => {}); };

  async function go(url) {
    try {
      const page = await fetchCard(url);
      ahead.delete(url);
      $('.einzeln-karte').replaceWith(document.adoptNode($('.einzeln-karte', page)));
      const bar = $('.tafel', page);
      if (bar) { if ($('.tafel')) $('.tafel').replaceWith(document.adoptNode(bar)); else document.body.append(document.adoptNode(bar)); } else $('.tafel')?.remove();
      history.replaceState(null, '', url);
      lookAhead();
      document.dispatchEvent(new CustomEvent('nexus:neu'));
    } catch {
      location.assign(url);
    }
  }

  // After a judgement the page takes over its new state without jumping to the top.
  async function refresh() {
    const page = new DOMParser().parseFromString(await (await fetch(location.href)).text(), 'text/html');
    for (const selector of ['.stueck-kopf', '#verlauf', '.stellen', '#stueck']) {
      const [now, next] = [$(selector), $(selector, page)];
      if (now && next) now.replaceWith(document.adoptNode(next));
      else if (next && selector === '.stellen') $('.buehne-bild')?.append(document.adoptNode(next));
    }
  }

  let spot = null;
  let busy = false;
  async function judge(status, text = '') {
    if (busy) return false;
    busy = true;
    const now = item();
    try {
      const answer = await send('/aktion/beurteilen', { item: now.id, rev: now.rev, status: status || null, text, ...(spot ?? {}) });
      spot = null;
      const card = queue();
      const undo = ['freigegeben', 'abgelehnt'].includes(status) ? {
        label: 'Zurücknehmen',
        action: () => send('/aktion/beurteilen', { item: now.id, rev: now.rev, status: 'offen' })
          .then(() => { say('Zurückgenommen, der Inhalt ist wieder offen.'); return card ? go(`/freigaben/einzeln?i=${encodeURIComponent(now.id)}`) : refresh(); }).catch((error) => say(error.message)),
      } : {};
      say(card && status ? `${now.title}: ${answer.statusText}.` : answer.message, undo);
      if (card && status) await go(card.dataset.weiter);
      else if (!card) await refresh();
      return true;
    } catch (error) {
      say(error.message);
      return false;
    } finally {
      busy = false;
    }
  }

  async function mark(kind, on) {
    try {
      await send('/aktion/merken', { item: item().id, kind, an: on });
      say({ favorit: on ? 'Als Favorit gemerkt.' : 'Kein Favorit mehr.', spaeter: on ? 'Für später gemerkt.' : 'Nicht mehr für später gemerkt.' }[kind]);
      const card = queue();
      if (card && kind === 'spaeter' && on) await go(card.dataset.weiter);
      else if (!card) await refresh();
    } catch (error) { say(error.message); }
  }

  const TITLES = { ueberarbeitung: 'Was soll sich ändern?', abgelehnt: 'Ablehnen', '': 'Kommentar' };
  function write(status, draft = '') {
    const area = el('textarea', { 'aria-label': TITLES[status], maxlength: 8000, placeholder: status === 'abgelehnt' ? 'Grund, freiwillig' : 'Zum Beispiel: Der Helm ist zu groß.' });
    area.value = draft;
    const picture = $('.buehne-bild img, .einzeln-bild a img');
    const form = el('form', { class: 'blatt-liste' }, area,
      picture && el('button', { class: 'knopf', type: 'button', onclick: () => { close(); point(status, area.value); } }, icon('marke'), spot ? 'Andere Stelle zeigen' : 'Stelle im Bild zeigen'),
      el('button', { class: 'knopf haupt', type: 'submit' }, icon(status || 'kommentar'), { ueberarbeitung: 'Änderung wünschen', abgelehnt: 'Ablehnen', '': 'Kommentar speichern' }[status]));
    form.addEventListener('submit', async (event) => {
      event.preventDefault();
      if (!area.value.trim() && status !== 'abgelehnt') { area.focus(); say(status ? 'Schreibe kurz dazu, was sich ändern soll.' : 'Schreibe zuerst etwas.'); return; }
      if (await judge(status, area.value)) close();
    });
    const { box, close: end } = sheet(TITLES[status], form);
    const close = () => { box.dataset.fertig = '1'; end(); };
    box.addEventListener('close', () => { if (!box.dataset.fertig) spot = null; });
    area.focus();
  }

  // Shows a place in the picture: the next touch counts, as a share of the width and height of the picture itself.
  function point(status, draft = '') {
    const picture = $('.buehne-bild img, .einzeln-bild a img');
    picture.scrollIntoView({ block: 'center' });
    say('Tippe auf die Stelle im Bild.', { seconds: 6 });
    const pick = (event) => {
      event.preventDefault();
      event.stopPropagation();
      const box = picture.getBoundingClientRect();
      const ratio = picture.naturalWidth / picture.naturalHeight || box.width / box.height;
      const [w, h] = box.width / box.height > ratio ? [box.height * ratio, box.height] : [box.width, box.width / ratio];
      const x = (event.clientX - box.left - (box.width - w) / 2) / w;
      const y = (event.clientY - box.top - (box.height - h) / 2) / h;
      if (x < 0 || x > 1 || y < 0 || y > 1) return;
      removeEventListener('click', pick, true);
      spot = { x, y };
      write(status, draft);
    };
    addEventListener('click', pick, true);
  }

  function more() {
    const now = item();
    const row = (name, text, action) => el('button', { class: 'knopf', type: 'button', onclick: () => { close(); action(); } }, icon(name), text);
    const { close } = sheet(now.title, el('div', { class: 'blatt-liste' },
      row('kommentar', 'Kommentar schreiben', () => write('')),
      row('marke', 'Stelle im Bild zeigen', () => point('')),
      row(now.favorit ? 'favorit_an' : 'favorit', now.favorit ? 'Kein Favorit mehr' : 'Als Favorit merken', () => mark('favorit', !now.favorit)),
      row(now.spaeter ? 'spaeter_an' : 'spaeter', now.spaeter ? 'Nicht mehr für später' : 'Später prüfen', () => mark('spaeter', !now.spaeter)),
      row('in_pruefung', 'Auf „In Prüfung“ setzen', () => judge('in_pruefung')),
      now.status === 'freigegeben' && row('offen', 'Freigabe zurücknehmen', () => judge('offen')),
      row('link', 'Link zu dieser Seite', () => copy(`${location.origin}/i/${now.id}`)),
      el('a', { class: 'knopf', href: `/pakete/neu?items=${now.id}` }, icon('pakete'), 'In ein Paket')));
    if (!$('.buehne-bild img, .einzeln-bild a img')) $('dialog.blatt .knopf:nth-child(2)')?.remove();
  }

  document.addEventListener('submit', (event) => {
    if (!event.target.matches('[data-urteil]')) return;
    event.preventDefault();
    const status = event.submitter?.value ?? '';
    const area = $('textarea', event.target);
    const text = area.value;
    const fromBar = Boolean(event.submitter?.closest('.tafel'));
    if (status === 'freigegeben' || status === 'in_pruefung' || (text.trim() && !fromBar)) judge(status, fromBar ? '' : text).then((ok) => { if (ok && !fromBar) area.value = ''; });
    else write(status);
  });
  document.addEventListener('click', (event) => {
    if (event.target.closest('[data-mehr]')) { event.preventDefault(); more(); }
    if (event.target.closest('[data-stelle]')) point('');
    const skip = event.target.closest('[data-weiter-knopf]');
    if (skip) { event.preventDefault(); go(queue().dataset.weiter); }
  });

  // Swiping in the queue: right approves (with a way back), left goes on without judging.
  let drag = null;
  document.addEventListener('pointerdown', (event) => {
    const area = event.target.closest?.('.einzeln-bild');
    if (!area || !queue() || event.button > 0 || event.target.closest('video, .leer')) return;
    drag = { x: event.clientX, y: event.clientY, id: event.pointerId, card: area, on: false };
  });
  document.addEventListener('pointermove', (event) => {
    if (!drag || event.pointerId !== drag.id) return;
    const [dx, dy] = [event.clientX - drag.x, event.clientY - drag.y];
    if (!drag.on && (Math.abs(dx) < 14 || Math.abs(dx) < Math.abs(dy) * 1.3)) return;
    drag.on = true;
    drag.dx = dx;
    const picture = $('a, video', drag.card);
    picture.style.transform = `translateX(${dx}px)`;
    const share = Math.min(1, Math.abs(dx) / (innerWidth * 0.36));
    $('.wisch.gut', drag.card).style.opacity = dx > 0 ? share : 0;
    $('.wisch.spaeter', drag.card).style.opacity = dx < 0 ? share : 0;
  });
  const drop = (event) => {
    if (!drag || event.pointerId !== drag.id) return;
    const { on, dx, card } = drag;
    drag = null;
    if (!on) return;
    // The click that follows the swipe must not open the picture.
    const swallow = (e) => { e.preventDefault(); e.stopPropagation(); };
    addEventListener('click', swallow, { capture: true, once: true });
    setTimeout(() => removeEventListener('click', swallow, true), 60);
    const back = () => { $('a, video', card)?.style.removeProperty('transform'); for (const w of card.querySelectorAll('.wisch')) w.style.opacity = 0; };
    if (event.type === 'pointercancel' || Math.abs(dx) < innerWidth * 0.36) back();
    else if (dx > 0) judge('freigegeben').then((ok) => { if (!ok) back(); });
    else go(queue().dataset.weiter);
  };
  document.addEventListener('pointerup', drop);
  document.addEventListener('pointercancel', drop);
  document.addEventListener('dragstart', (event) => { if (event.target.closest?.('.einzeln-bild')) event.preventDefault(); });

  document.addEventListener('keydown', (event) => {
    if (!queue() || event.target.closest('textarea, input, dialog, video') || event.ctrlKey || event.metaKey || event.altKey) return;
    if (event.key === 'ArrowRight') go(queue().dataset.weiter);
    else if (event.key === 'f') judge('freigegeben');
    else if (event.key === 'a') write('ueberarbeitung');
  });
  lookAhead();
})();
