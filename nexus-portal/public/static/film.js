// Videos: speed, single frames, a repeated section, sound. Comparisons: side by side, slider, switching, two videos in step.
(() => {
  const { $, $$, el, icon, say } = window.Nexus;
  const SPEEDS = [0.1, 0.25, 0.5, 0.75, 1, 1.25, 1.5, 2];
  const speedText = (s) => `${s.toLocaleString('de-DE')}×`;
  const time = (s) => `${Math.floor(s / 60)}:${(s % 60).toLocaleString('de-DE', { minimumIntegerDigits: 2, minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
  const frame = (video) => 1 / (Number(video.dataset.fps) || 30);
  const button = (name, label, action, text) => el('button', { type: 'button', 'aria-label': label, title: label, onclick: action }, name && icon(name), text);

  function speedChoice(change) {
    const select = el('select', { 'aria-label': 'Geschwindigkeit' }, ...SPEEDS.map((s) => el('option', { value: s, selected: s === 1 }, speedText(s))));
    select.addEventListener('change', () => change(Number(select.value)));
    return select;
  }

  // Steps to the middle of a frame, because exactly on the border browsers show one or the other.
  function stepTo(video, d) {
    video.pause();
    const f = frame(video);
    const n = Math.round(video.currentTime / f - 0.5) + d;
    video.currentTime = Math.min(video.duration || 0, Math.max(0, (n + 0.5) * f));
  }

  // Runs while a video plays, once per drawn picture.
  function whilePlaying(video, action) {
    let id = 0;
    const run = () => { action(); id = video.paused ? 0 : requestAnimationFrame(run); };
    video.addEventListener('play', () => { if (!id) id = requestAnimationFrame(run); });
    for (const name of ['pause', 'seeked', 'timeupdate', 'loadedmetadata']) video.addEventListener(name, action);
  }

  function film(box) {
    if (box.dataset.fertig) return;
    box.dataset.fertig = '1';
    const video = $('video', box);
    const panel = $('.film-tafel', box);
    const shown = $('[data-zeit]', box);
    let from = null;
    let to = null;
    const clock = () => {
      shown.textContent = `${time(video.currentTime)} von ${time(video.duration || 0)}`;
      if (to !== null && (video.currentTime >= to || video.currentTime < from - 0.05)) video.currentTime = from;
    };
    const section = button('schleife', 'Abschnitt wiederholen', () => {
      if (from === null) { from = video.currentTime; say('Anfang gesetzt. Tippe am Ende des Abschnitts noch einmal.'); }
      else if (to === null) {
        const end = video.currentTime;
        if (Math.abs(end - from) < frame(video) * 2) { say('Der Abschnitt ist zu kurz. Spiele ein Stück weiter.'); return; }
        [from, to] = [Math.min(from, end), Math.max(from, end)];
        video.play().catch(() => {});
      } else { from = to = null; }
      paint();
    }, 'Abschnitt');
    const paint = () => {
      section.setAttribute('aria-pressed', String(from !== null));
      section.lastChild.textContent = from === null ? 'Abschnitt' : to === null ? `Ab ${time(from)}, Ende setzen` : `${time(from)} bis ${time(to)}`;
    };
    const has = video.dataset.ton;
    const sound = button(null, 'Ton an oder aus', () => { video.muted = !video.muted; }, '');
    const soundPaint = () => {
      if (has === 'nein') { sound.replaceChildren(icon('ton_aus'), 'Kein Ton'); sound.disabled = true; sound.setAttribute('aria-label', 'Dieses Video hat keinen Ton'); return; }
      sound.replaceChildren(icon(video.muted || !video.volume ? 'ton_aus' : 'ton'), video.muted || !video.volume ? 'Ton aus' : 'Ton an');
    };
    video.addEventListener('volumechange', soundPaint);
    soundPaint();
    paint();
    panel.replaceChildren(button('bild_zurueck', 'Ein Bild zurück', () => stepTo(video, -1)), button('bild_vor', 'Ein Bild vor', () => stepTo(video, 1)),
      speedChoice((s) => { video.playbackRate = s; }), section, sound, shown);
    video.preservesPitch = true;
    whilePlaying(video, clock);
    video.addEventListener('ended', () => { if (to !== null) { video.currentTime = from; video.play().catch(() => {}); } });
  }

  function pair(box) {
    if (box.dataset.fertig) return;
    box.dataset.fertig = '1';
    const field = $('.paar-feld', box);
    const parts = $$('figure', field);
    const films = $$('video', field);
    const both = parts.every((p) => $('img, video', p));
    if (!both) return;
    const slider = el('input', { class: 'paar-regler', type: 'range', min: 0, max: 100, step: 0.5, value: 50, 'aria-label': 'Trennlinie zwischen Vorher und Nachher', hidden: true });
    const handle = el('div', { class: 'griff', 'aria-hidden': 'true' });
    field.append(handle);
    const place = (x) => { const v = Math.min(100, Math.max(0, x)); field.style.setProperty('--x', `${v}%`); slider.value = v; };
    slider.addEventListener('input', () => place(Number(slider.value)));
    const swap = button('wechsel', 'Zwischen Vorher und Nachher wechseln', () => { field.classList.toggle('nachher'); names(); }, 'Wechseln');
    const names = () => { swap.lastChild.textContent = field.classList.contains('nachher') ? 'Nachher zu sehen' : 'Vorher zu sehen'; };
    const modes = {
      neben: button('neben', 'Beide nebeneinander', () => mode('neben'), 'Beide'),
      schieber: button('schieber', 'Schieber', () => mode('schieber'), 'Schieber'),
      wechsel: button('wechsel', 'Übereinander wechseln', () => mode('wechsel'), 'Wechseln'),
    };
    for (const b of Object.values(modes)) b.className = 'knopf klein';
    swap.className = 'knopf klein';
    function mode(name) {
      field.classList.remove('neben', 'schieber', 'wechsel', 'nachher');
      field.classList.add(name);
      for (const [key, b] of Object.entries(modes)) b.setAttribute('aria-pressed', String(key === name));
      slider.hidden = name !== 'schieber';
      swap.hidden = name !== 'wechsel';
      if (name === 'schieber') place(50);
      names();
    }
    const full = document.documentElement.requestFullscreen && button('vollbild', 'Vollbild', () => (document.fullscreenElement ? document.exitFullscreen() : box.requestFullscreen().catch(() => {})), 'Vollbild');
    if (full) full.className = 'knopf klein';
    field.before(el('div', { class: 'paar-wahl', role: 'group', 'aria-label': 'Darstellung' }, ...Object.values(modes), full));
    field.after(slider, swap);

    // The line follows the finger anywhere on the picture. Vertical movements stay scrolling (touch-action in the style sheet).
    let drag = null;
    let moved = false;
    const at = (event) => { const r = field.getBoundingClientRect(); place(((event.clientX - r.left) / r.width) * 100); };
    field.addEventListener('pointerdown', (event) => { moved = false; if (field.classList.contains('schieber') && event.button === 0) { drag = event.pointerId; field.setPointerCapture(drag); if (event.pointerType === 'mouse') at(event); } });
    field.addEventListener('pointermove', (event) => { if (drag === event.pointerId) { moved = true; at(event); } });
    for (const name of ['pointerup', 'pointercancel']) field.addEventListener(name, () => { drag = null; });
    field.addEventListener('click', (event) => {
      if (field.classList.contains('schieber')) { event.preventDefault(); event.stopPropagation(); if (!moved) at(event); }
      else if (field.classList.contains('wechsel')) { event.preventDefault(); event.stopPropagation(); swap.click(); }
    }, true);
    field.addEventListener('dragstart', (event) => event.preventDefault());
    mode(box.dataset.start ?? (innerWidth < 700 ? 'schieber' : 'neben'));

    // With two videos the line is moved on the picture, the bar below belongs to the time.
    if (films.length === 2) { slider.classList.add('vor'); inStep(field, slider, films); }
  }

  // Two videos as one: one set of controls, the second follows the first.
  function inStep(field, before, [one, two]) {
    const length = () => Math.max(one.duration || 0, two.duration || 0);
    const lead = () => ((one.duration || 0) >= (two.duration || 0) ? one : two);
    const other = () => (lead() === one ? two : one);
    const follow = (hard) => {
      const [a, b] = [lead(), other()];
      const goal = Math.min(a.currentTime, Math.max(0, (b.duration || 0) - 0.01));
      if (Math.abs(b.currentTime - goal) > (hard ? 0.001 : 0.06)) b.currentTime = goal;
    };
    const seek = (t) => { lead().currentTime = Math.min(length(), Math.max(0, t)); follow(true); };
    const start = async () => {
      if (lead().ended || lead().currentTime >= length() - 0.02) seek(0);
      follow(true);
      try { await Promise.all([one.play(), two.play()]); } catch { stop(); say('Die Videos ließen sich nicht abspielen.'); }
    };
    const stop = () => { one.pause(); two.pause(); follow(true); };
    const play = button('abspielen', 'Beide abspielen', () => (lead().paused ? start() : stop()));
    const line = el('input', { class: 'paar-regler', type: 'range', min: 0, max: 1000, step: 1, value: 0, 'aria-label': 'Stelle in beiden Videos' });
    const shown = el('span', { class: 'film-zeit' });
    let wasPlaying = false;
    line.addEventListener('pointerdown', () => { wasPlaying = !lead().paused; stop(); });
    line.addEventListener('input', () => seek((Number(line.value) / 1000) * length()));
    line.addEventListener('change', () => { if (wasPlaying) { wasPlaying = false; start(); } });
    const step = (d) => { stop(); stepTo(lead(), d); setTimeout(() => follow(true), 0); };
    const again = button('schleife', 'Von vorn wiederholen', () => { again.setAttribute('aria-pressed', String(again.getAttribute('aria-pressed') !== 'true')); }, 'Wiederholen');
    again.setAttribute('aria-pressed', 'false');
    const panel = el('div', { class: 'film-tafel' }, play, button('bild_zurueck', 'Ein Bild zurück', () => step(-1)), button('bild_vor', 'Ein Bild vor', () => step(1)),
      speedChoice((s) => { one.playbackRate = s; two.playbackRate = s; }), again, shown);
    for (const v of [one, two]) {
      v.removeAttribute('controls');
      v.muted = true;
      whilePlaying(v, () => {
        if (v !== lead()) return;
        if (!v.paused) follow(false);
        shown.textContent = `${time(v.currentTime)} von ${time(length())}`;
        if (document.activeElement !== line || !v.paused) line.value = length() ? (v.currentTime / length()) * 1000 : 0;
      });
      v.addEventListener('ended', () => { if (v === lead() && again.getAttribute('aria-pressed') === 'true') { seek(0); start(); } });
      for (const name of ['play', 'pause']) v.addEventListener(name, () => { play.replaceChildren(icon(lead().paused ? 'abspielen' : 'pause')); play.setAttribute('aria-label', lead().paused ? 'Beide abspielen' : 'Beide anhalten'); });
    }
    (before ?? field).after(line, panel);
  }

  const all = () => { $$('[data-film]').forEach(film); $$('[data-paar]').forEach(pair); };
  all();
  document.addEventListener('nexus:neu', all);
})();
