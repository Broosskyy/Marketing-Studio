(function () {
  const KEY = 'nexus-auswahl-1', $ = s => Array.from(document.querySelectorAll(s)), boxes = $('.tick input'), notes = $('.note'), out = document.getElementById('out'), count = document.getElementById('count');
  let store = null; try { store = window.localStorage; store.getItem(KEY); } catch (e) { store = null; }
  $('.score tbody td:not(:first-child):not(:last-child)').forEach(td => td.classList.add('g' + td.textContent.trim()));
  function text() {
    const yes = boxes.filter(b => b.checked).map(b => '- ' + b.dataset.t), n = notes.filter(x => x.value.trim()).map(x => '- ' + x.dataset.n + ': ' + x.value.trim());
    if (!yes.length && !n.length) return 'Noch nichts angekreuzt.';
    return ['Meine Auswahl (Nexus Ascension, Welten und Einstiege)', ''].concat(yes.length ? ['Angekreuzt:'].concat(yes) : [], n.length ? ['', 'Anmerkungen:'].concat(n) : []).join('\n');
  }
  function update() {
    const k = boxes.filter(b => b.checked).length; out.value = text(); count.textContent = k ? k + (k === 1 ? ' Kreuz gesetzt' : ' Kreuze gesetzt') : 'Noch nichts angekreuzt';
    if (store) try { store.setItem(KEY, JSON.stringify({ b: boxes.filter(b => b.checked).map(b => b.id), n: Object.fromEntries(notes.map(x => [x.id, x.value])) })); } catch (e) { }
  }
  if (store) try { const d = JSON.parse(store.getItem(KEY) || '{}'); (d.b || []).forEach(i => { const b = document.getElementById(i); if (b) b.checked = true; }); Object.entries(d.n || {}).forEach(([i, v]) => { const x = document.getElementById(i); if (x) x.value = v; }); } catch (e) { }
  boxes.forEach(b => b.addEventListener('change', update)); notes.forEach(x => x.addEventListener('input', update));
  function done(b, ok) { const t = 'Auswahl kopieren'; b.textContent = ok ? 'Kopiert' : 'Text ist markiert'; setTimeout(() => { b.textContent = t; }, 2200); }
  function old(b) { document.getElementById('auswahl').scrollIntoView(); out.focus(); out.select(); out.setSelectionRange(0, out.value.length); let ok = false; try { ok = document.execCommand('copy'); } catch (e) { } done(b, ok); }
  ['copy', 'copy2'].forEach(i => { const b = document.getElementById(i); b.addEventListener('click', () => { if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(out.value).then(() => done(b, true), () => old(b)); else old(b); }); });
  document.getElementById('clear').addEventListener('click', () => { boxes.forEach(b => { b.checked = false; }); notes.forEach(x => { x.value = ''; }); update(); });
  update();
})();
