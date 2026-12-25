"use strict";
// Dashboard pages for shop packages, vouchers, gifts, support, reports, live events and score boards.
const KIND = { mech: "Mechs", blast: "Explosionen", beam: "Laser", aura: "Auren", badge: "Abzeichen", pass: "Pass" };
const HOW = { coins: "Münzen", crystals: "Kristalle", goal: "Ziel", pass: "Gratis-Pass", store: "Kauf", premium: "Premium-Pass" };
const PAY = { eur: "Echtes Geld", coins: "Münzen", crystals: "Kristalle", free: "Gratis" };
const BADGE = { "": "keine", new: "Neu", popular: "Beliebt", limited: "Begrenzt" };
const THEME = { "": "keins", winter: "Winter", blossom: "Frühling (Kirschblüte)", summer: "Sommer", halloween: "Halloween" };
// Ready-made events: month and day of start and end. Nothing starts by itself, the dialog is only filled in.
const EVENT_PLAN = {
  winter: { from: [12, 18], to: [1, 6], title_de: "Winter-Event", title_en: "Winter event", text_de: "Winter-Laser gratis und das Winter-Set im Shop.", text_en: "Free winter laser and the winter set in the shop." },
  blossom: { from: [4, 1], to: [4, 14], title_de: "Frühlings-Event", title_en: "Spring event", text_de: "Blüten-Laser gratis und das Kirschblüten-Set im Shop.", text_en: "Free blossom laser and the cherry blossom set in the shop." },
  summer: { from: [7, 15], to: [7, 31], title_de: "Sommer-Event", title_en: "Summer event", text_de: "Sommer-Laser gratis und das Sommer-Set im Shop.", text_en: "Free summer laser and the summer set in the shop." },
  halloween: { from: [10, 24], to: [11, 2], title_de: "Halloween-Event", title_en: "Halloween event", text_de: "Halloween-Laser gratis und das Halloween-Set im Shop.", text_en: "Free Halloween laser and the Halloween set in the shop." },
};
function plannedEvent(theme, now) {
  const p = EVENT_PLAN[theme], at = (year, [month, day], hour) => Math.floor(new Date(year, month - 1, day, hour).getTime() / 1000);
  const wraps = p.to[0] < p.from[0];
  let year = new Date(now * 1000).getFullYear() - (wraps ? 1 : 0);
  while (at(year + (wraps ? 1 : 0), p.to, 23) < now + 86400) year += 1;
  return { ...p, theme, starts: Math.max(at(year, p.from, 10), now), ends: at(year + (wraps ? 1 : 0), p.to, 23), coin_bonus: 25 };
}
const TOPIC = { account: "Konto", purchase: "Kauf", bug: "Fehler", idea: "Idee", other: "Sonstiges" };
const REASON = { name: "Name", insult: "Beleidigung", cheating: "Betrug", spam: "Spam", other: "Sonstiges" };
const TICKET_STATE = { open: "offen", answered: "beantwortet", closed: "geschlossen" };
const BOARD = { score_week: "World Eater: beste Punktzahl (Woche)", endless_day: "Tages-Endlos: Sektor (Tag)", boss_rush_week: "Boss-Rush: Punkte (Woche)" };
const STEP = {
  imprint: "Impressum eingetragen", privacy: "Datenschutzerklärung eingetragen", support_email: "Support-E-Mail eingetragen",
  web: "Link zur Web-Version", android: "Link zu Google Play oder APK", ios: "Link zum App Store (iPhone)", totp: "Zwei-Faktor bei allen Admins",
  second_admin: "Zweites Admin-Konto (Ersatz)", no_test_payments: "Testzahlungen ausgeschaltet", database: "Postgres-Datenbank (für den Betrieb im Internet)", backup: "Sicherung der Datenbank jünger als 36 Stunden", live: "Live-Arenen möglich (dauerhaft laufender Server)",
  visitors: "Besucher werden einzeln erkannt (sonst gelten die Grenzen für alle gemeinsam)",
  google_sign_in: "Google-Anmeldung eingerichtet", play_key: "Google Play beantwortet unsere Fragen (Schlüssel und Rechte stimmen, erste Prüfung nach einer Minute)", play_billing: "Google-Play-Kaufprüfung eingerichtet (oder Shop zu)", version: "Aktuelle Version eingetragen",
};
Object.assign(ERRORS, {
  "Product ID already exists": "Diese Paket-ID gibt es schon.", "Products for real money may contain looks only": "Pakete für echtes Geld dürfen nur Looks enthalten: keine Münzen, Kristalle oder Schrott (kein Pay-to-win).",
  "The promotion price must be lower than the normal price": "Der Aktionspreis muss niedriger sein als der normale Preis (mindestens 0,49 €).", "A promotion lasts between one hour and 31 days": "Eine Aktion dauert zwischen einer Stunde und 31 Tagen.",
  "The package is empty": "Das Paket ist leer.", "The voucher is empty": "Der Gutschein ist leer.", "Code already exists": "Diesen Code gibt es schon.",
  "Already ordered: switch it off instead of deleting it": "Wurde schon gekauft: bitte ausschalten statt löschen.", "Product ID: 3-40 small letters, numbers and _": "Paket-ID: 3–40 Zeichen, kleine Buchstaben, Zahlen und _.",
  "The end must be after the start": "Das Ende muss nach dem Start liegen.", "The expiry date is in the past": "Das Ablaufdatum liegt in der Vergangenheit.",
  "An event lasts between one hour and 31 days": "Ein Event dauert zwischen einer Stunde und 31 Tagen.", "price: whole number from 49 to 9999": "Preis: zwischen 0,49 € und 99,99 €.",
  "Choose a player or everyone": "Bitte einen Spieler oder alle auswählen.", "Player not found": "Spieler nicht gefunden.",
});

function renderChecklist(steps) {
  const missing = steps.filter((s) => s.must && !s.ok).length;
  return h("div", { class: "card mt" }, h("h2", {}, "Bereit für den öffentlichen Start?"),
    h("p", { class: "muted" }, missing ? `${missing} Pflichtpunkte fehlen noch. Der Server prüft das selbst.` : "Alle Pflichtpunkte sind erfüllt."),
    h("ul", { class: "steps" }, steps.map((s) => h("li", {}, h("span", { class: "state" }, s.ok ? badge("fertig", "good") : s.must ? badge("fehlt", "critical") : badge("optional")), STEP[s.key] || s.key))));
}

const toLocal = (ts) => { if (!ts) return ""; const d = new Date(ts * 1000); return new Date(d - d.getTimezoneOffset() * 60000).toISOString().slice(0, 16); };
const fromLocal = (text) => (text ? Math.floor(new Date(text).getTime() / 1000) : 0);
const lookImage = (id, items) => (items[id] && ["mech", "blast", "beam", "aura"].includes(items[id].kind) ? h("img", { class: "thumb", src: `/img/looks/${id}.webp`, alt: items[id].de, title: items[id].de }) : h("span", { class: "badge" }, items[id] ? items[id].de : id));
const thumbs = (ids, items) => h("div", { class: "thumbs" }, ids.length ? ids.map((id) => lookImage(id, items)) : h("span", { class: "muted" }, "–"));
const AMOUNT = { coins: "Münzen", crystals: "Kristalle", scrap: "Schrott" };
const amounts = (x) => Object.entries(AMOUNT).filter(([k]) => x[k]).map(([k, t]) => `${fmtNum(x[k])} ${t}`).join(" · ");
const contentCell = (x, items) => h("div", {}, x.items.length ? thumbs(x.items, items) : null, amounts(x) ? h("div", {}, amounts(x)) : null, !x.items.length && !amounts(x) ? h("span", { class: "muted" }, "nur Text") : null);

function lookPicker(items, chosen, onChange) {
  const box = h("div", { class: "looks" });
  let kind = "";
  for (const [id, item] of Object.entries(items).sort((a, b) => Object.keys(KIND).indexOf(a[1].kind) - Object.keys(KIND).indexOf(b[1].kind))) {
    if (item.kind !== kind) { kind = item.kind; box.append(h("div", { class: "look-kind" }, KIND[kind])); }
    box.append(h("label", { class: "look" }, h("input", { type: "checkbox", value: id, checked: chosen.includes(id), onchange: onChange }), ["badge", "pass"].includes(item.kind) ? null : lookImage(id, items), h("span", {}, item.de), h("small", {}, HOW[item.how])));
  }
  return { node: box, value: () => [...box.querySelectorAll("input:checked")].map((x) => x.value) };
}
function amountFields(limits, values = {}, onChange) {
  const inputs = Object.fromEntries(Object.entries(AMOUNT).map(([k]) => [k, h("input", { type: "number", min: 0, max: limits[k], value: values[k] || 0, oninput: onChange })]));
  return { node: h("div", { class: "amounts" }, Object.entries(AMOUNT).map(([k, t]) => h("label", {}, `${t} (max. ${fmtNum(limits[k])})`, inputs[k]))), value: () => Object.fromEntries(Object.entries(inputs).map(([k, el]) => [k, Math.max(0, Math.round(Number(el.value) || 0))])) };
}
const field = (label, node, hint) => h("label", {}, label, node, hint ? h("small", { class: "muted" }, hint) : null);
const readOnlyNote = () => (can("admin") ? null : h("p", { class: "muted" }, "Nur lesen: Änderungen brauchen die Rolle „admin“."));

Object.assign(RENDER, {
  async products() {
    const d = await api("products");
    const now = Date.now() / 1000;
    const status = (p) => (!p.active ? badge("aus") : p.on_sale ? badge(d.shop_enabled ? "im Shop" : "bereit", "good") : p.starts > now ? badge("geplant", "warning") : p.ends && p.ends <= now ? badge("abgelaufen", "serious") : p.theme ? badge(p.theme_planned ? "Event geplant" : "wartet auf Event", "warning") : badge("aus"));
    const money = (p, cents) => (p.pay === "eur" ? fmtMoney(cents) : `${fmtNum(cents)} ${PAY[p.pay]}`);
    const promote = async (p) => {
      const running = p.promo_price && p.promo_ends > now;
      const suggestion = p.pay === "eur" ? Math.max(49, Math.floor((p.price * 0.7) / 100) * 100 + 99 < p.price ? Math.floor((p.price * 0.7) / 100) * 100 + 99 : Math.round(p.price * 0.7)) : Math.max(1, Math.round(p.price * 0.7));
      const shown = (value) => (p.pay === "eur" ? (value / 100).toFixed(2).replace(".", ",") : String(value));
      const v = await ask(`Aktion für „${p.title_de}“`, [
        { node: h("p", {}, `Normaler Preis: ${money(p, p.price)}. Nach dem Ende gilt er von selbst wieder.`) },
        { label: p.pay === "eur" ? "Aktionspreis in Euro" : "Aktionspreis in " + PAY[p.pay], name: "price", value: shown(running ? p.promo_price : suggestion), required: true },
        { label: "Start", name: "starts", type: "datetime-local", value: toLocal(running ? p.promo_starts : now), required: true }, { label: "Ende (höchstens 31 Tage)", name: "ends", type: "datetime-local", value: toLocal(running ? p.promo_ends : now + 7 * 86400), required: true },
        p.pay === "eur" ? { node: h("p", { class: "muted" }, "Wichtig: Bei Google Play gilt der Preis aus der Play Console. Trag den Aktionspreis dort für denselben Zeitraum ein, sonst zahlt der Spieler weiter den normalen Preis.") } : { node: h("span") },
        { node: h("p", { class: "muted" }, "Der alte Preis steht nur dann durchgestrichen daneben, wenn er in den 30 Tagen vorher wirklich galt. Das prüft der Server.") }], "Aktion speichern");
      if (!v) return;
      const price = p.pay === "eur" ? Math.round(Number(v.price.replace(",", ".")) * 100) || 0 : Math.round(Number(v.price)) || 0;
      if (await act(api("product/save", { ...p, promo_price: price || 1, promo_starts: fromLocal(v.starts), promo_ends: fromLocal(v.ends) }), "Aktion gespeichert")) go("products");
    };
    const stopPromo = async (p) => { if (await act(api("product/save", { ...p, promo_price: 0, promo_starts: 0, promo_ends: 0 }), "Aktion beendet")) go("products"); };
    const priceCell = (p) => h("div", {}, p.pay === "free" ? "0" : p.pay === "eur" ? fmtMoney(p.price) : fmtNum(p.price), p.promo_price && p.promo_ends > now ? h("div", {}, badge(`${p.promo ? "Aktion" : "Aktion geplant"} ${p.pay === "eur" ? fmtMoney(p.promo_price) : fmtNum(p.promo_price)}`, p.promo ? "good" : "warning"), h("div", { class: "muted" }, "bis " + fmtTime(p.promo_ends))) : null);
    return [
      h("h1", {}, "Shop-Pakete"),
      h("p", { class: "muted" }, "Hier stellst du Pakete zusammen, änderst Preise und schaltest sie an oder aus. Echtes Geld kauft nur Looks, nie Stärke: Das prüft auch der Server."),
      h("p", { class: "muted" }, "„Aktion“ senkt den Preis für eine Zeit. Pakete mit einem Event-Thema erscheinen von selbst, solange ein Live-Event mit diesem Thema läuft."),
      d.shop_enabled ? null : h("p", {}, badge("Shop ist zu", "warning"), " Spieler sehen die Pakete erst, wenn du den Shop unter „Einstellungen“ öffnest."),
      !d.play_ready && !d.test_payments ? h("p", {}, badge("Echte Käufe aus", "warning"), " Die Google-Play-Prüfung ist noch nicht eingerichtet. Pakete für Münzen, Kristalle oder gratis funktionieren trotzdem.") : null,
      can("admin") ? h("div", { class: "row" }, h("button", { class: "primary", type: "button", onclick: () => go("product") }, "Neues Paket")) : readOnlyNote(),
      table(["Paket", "Inhalt", "Bezahlung", "#Preis", "Zeitraum", "Stand", "#Verkauft", "#Umsatz", ""], d.products.map((p) => ({ cells: [
        h("div", {}, h("strong", {}, p.title_de), h("div", { class: "muted" }, p.id)), contentCell(p, d.items), PAY[p.pay], priceCell(p),
        p.theme ? h("div", {}, "Event ", h("strong", {}, THEME[p.theme])) : p.starts || p.ends ? h("div", {}, p.starts ? "ab " + fmtTime(p.starts) : "", h("br"), p.ends ? "bis " + fmtTime(p.ends) : "") : "immer", status(p), p.sold, p.revenue_cents ? fmtMoney(p.revenue_cents) : "–",
        can("admin") ? h("div", { class: "row" },
          h("button", { type: "button", onclick: () => go("product", p) }, "Bearbeiten"),
          p.pay === "free" || p.theme ? null : p.promo_price && p.promo_ends > now ? [h("button", { type: "button", onclick: () => promote(p) }, "Aktion ändern"), h("button", { type: "button", onclick: () => stopPromo(p) }, "Aktion beenden")] : h("button", { type: "button", onclick: () => promote(p) }, "Aktion"),
          h("button", { type: "button", onclick: async () => { if (await act(api("product/save", { ...p, active: !p.active }), p.active ? "Ausgeschaltet" : "Eingeschaltet")) go("products"); } }, p.active ? "Ausschalten" : "Einschalten")) : ""] }))),
    ];
  },

  async product(existing) {
    const d = await api("products");
    const p = existing || { id: "", title_de: "", title_en: "", text_de: "", text_en: "", pay: "eur", price: 299, items: [], coins: 0, crystals: 0, scrap: 0, badge: "new", sort: 100, active: false, starts: 0, ends: 0, per_player: 1, play_id: "", theme: "" };
    const input = (name, attrs = {}) => h("input", { name, value: p[name], oninput: () => draw(), ...attrs });
    const f = {
      id: input("id", { disabled: !!existing, maxlength: 40, placeholder: "z. B. winter_paket" }), title_de: input("title_de", { maxlength: 40 }), title_en: input("title_en", { maxlength: 40 }),
      text_de: input("text_de", { maxlength: 200 }), text_en: input("text_en", { maxlength: 200 }),
      pay: h("select", { name: "pay", onchange: () => draw() }, Object.entries(PAY).map(([v, t]) => h("option", { value: v, selected: v === p.pay }, t))),
      price: h("input", { name: "price", inputmode: "decimal", value: p.pay === "eur" ? (p.price / 100).toFixed(2).replace(".", ",") : p.price, oninput: () => draw() }),
      badge: h("select", { name: "badge", onchange: () => draw() }, Object.entries(BADGE).map(([v, t]) => h("option", { value: v, selected: v === p.badge }, t))),
      per_player: h("input", { type: "number", name: "per_player", min: 1, max: 100, value: p.per_player }), sort: h("input", { type: "number", name: "sort", min: 0, max: 9999, value: p.sort }),
      starts: h("input", { type: "datetime-local", name: "starts", value: toLocal(p.starts) }), ends: h("input", { type: "datetime-local", name: "ends", value: toLocal(p.ends) }),
      theme: h("select", { name: "theme", onchange: () => draw() }, Object.entries(THEME).map(([v, t]) => h("option", { value: v, selected: v === p.theme }, t))),
      play_id: input("play_id", { maxlength: 80, placeholder: "wie die Paket-ID" }), active: h("input", { type: "checkbox", name: "active", checked: p.active }),
    };
    const picker = lookPicker(d.items, p.items, () => draw());
    const money = amountFields(d.limits, p, () => draw());
    const preview = h("div", { class: "offer", "aria-label": "Vorschau" });
    const error = h("p", { class: "error", role: "alert" });
    const priceValue = () => (f.pay.value === "eur" ? Math.round(Number(f.price.value.replace(",", ".")) * 100) : Math.round(Number(f.price.value.replace(/\D/g, "")))) || 0;
    const read = () => ({ promo_price: p.promo_price || 0, promo_starts: p.promo_starts || 0, promo_ends: p.promo_ends || 0, theme: f.theme.value, create: !existing, id: f.id.value.trim(), title_de: f.title_de.value, title_en: f.title_en.value, text_de: f.text_de.value, text_en: f.text_en.value, pay: f.pay.value, price: f.pay.value === "free" ? 0 : priceValue(),
      items: picker.value(), ...(f.pay.value === "eur" ? { coins: 0, crystals: 0, scrap: 0 } : money.value()), badge: f.badge.value, sort: Number(f.sort.value) || 0, per_player: Number(f.per_player.value) || 1, starts: fromLocal(f.starts.value), ends: fromLocal(f.ends.value), play_id: f.play_id.value.trim(), active: f.active.checked });
    const amountsCard = h("div", {}, h("h3", {}, "Münzen, Kristalle, Schrott"), money.node);
    const playRow = field("Produkt-ID in der Play Console", f.play_id, "Muss dort genauso angelegt sein.");
    const priceRow = field("Preis", f.price);
    const limitRow = field("Wie oft pro Spieler", f.per_player);
    const draw = () => {
      const v = read(), eur = v.pay === "eur";
      amountsCard.hidden = eur; playRow.hidden = !eur; limitRow.hidden = eur; priceRow.hidden = v.pay === "free";
      priceRow.firstChild.textContent = eur ? "Preis in Euro (inkl. MwSt.)" : "Preis in " + PAY[v.pay];
      preview.replaceChildren(...[v.badge ? h("span", { class: "ribbon" }, BADGE[v.badge]) : null, thumbs(v.items, d.items), h("h2", {}, v.title_de || "Name des Pakets"), v.text_de ? h("p", {}, v.text_de) : null, amounts(v) ? h("p", {}, amounts(v)) : null,
        h("div", { class: "buy" }, eur ? fmtMoney(v.price) : v.pay === "free" ? "GRATIS" : `${fmtNum(v.price)} ${PAY[v.pay]}`), h("p", { class: "muted" }, "Vorschau")].filter(Boolean));
    };
    draw();
    const save = h("button", { class: "primary", type: "button", onclick: async () => { error.textContent = ""; try { await api("product/save", read()); toast("Paket gespeichert"); go("products"); } catch (e) { error.textContent = e.message; } } }, "Speichern");
    return [
      h("div", { class: "row" }, h("button", { class: "ghost", type: "button", onclick: () => go("products") }, "« Alle Pakete")),
      h("h1", {}, existing ? `Paket „${p.title_de}“` : "Neues Paket"),
      h("div", { class: "editor" }, h("div", {},
        h("div", { class: "card" }, field("Paket-ID (danach nicht mehr änderbar)", f.id, "Kleine Buchstaben, Zahlen und _."), h("div", { class: "pair" }, field("Name (Deutsch)", f.title_de), field("Name (Englisch)", f.title_en), field("Beschreibung (Deutsch)", f.text_de), field("Beschreibung (Englisch)", f.text_en))),
        h("div", { class: "card mt" }, h("h2", {}, "Inhalt"), picker.node, amountsCard),
        h("div", { class: "card mt" }, h("h2", {}, "Preis und Zeitraum"), h("div", { class: "pair" }, field("Bezahlung", f.pay), priceRow, limitRow, playRow, field("Start (leer = sofort)", f.starts), field("Ende (leer = unbegrenzt)", f.ends), field("Event-Thema", f.theme, "Mit Thema: nur im Shop, solange so ein Live-Event läuft."), field("Hinweis-Schild", f.badge), field("Reihenfolge (klein = oben)", f.sort)),
          h("label", { class: "check" }, f.active, "Im Shop anzeigen")),
        error, h("div", { class: "row end" }, existing && !p.sold ? h("button", { class: "danger", type: "button", onclick: async () => { if (await ask(`Paket „${p.title_de}“ löschen?`, [{ node: h("p", {}, "Es wurde noch nie gekauft und kann entfernt werden.") }], "Löschen", true) && await act(api("product/delete", { id: p.id }), "Gelöscht")) go("products"); } }, "Löschen") : null, save)), preview),
    ];
  },

  async vouchers() {
    const d = await api("vouchers");
    const groups = [];
    for (const v of d.vouchers) { const g = groups.find((x) => x.batch === v.batch); if (g) g.codes.push(v); else groups.push({ batch: v.batch, codes: [v] }); }
    const form = () => {
      const code = h("input", { maxlength: 40, placeholder: "leer = zufälliger Code" }), title = h("input", { maxlength: 60, placeholder: "z. B. Danke fürs Testen" });
      const count = h("input", { type: "number", min: 1, max: 500, value: 1 }), uses = h("input", { type: "number", min: 0, value: 1 }), expires = h("input", { type: "datetime-local" });
      const picker = lookPicker(d.items, []), money = amountFields(d.limits), error = h("p", { class: "error", role: "alert" });
      const create = h("button", { class: "primary", type: "button", onclick: async () => {
        error.textContent = "";
        try {
          const r = await api("voucher/create", { code: code.value, title: title.value, count: Number(count.value) || 1, max_uses: Number(uses.value), expires: fromLocal(expires.value), items: picker.value(), ...money.value() });
          await ask(r.codes.length > 1 ? `${r.codes.length} Codes erstellt` : "Code erstellt", [{ node: h("textarea", { class: "codes", readonly: true }, r.codes.join("\n")) }, { node: h("button", { type: "button", onclick: () => downloadText("codes.csv", "Code;Titel\n" + r.codes.map((c) => `${c};${title.value.replace(/;/g, ",")}`).join("\n")) }, "Als Tabelle speichern (CSV)") }], "Fertig");
          go("vouchers");
        } catch (e) { error.textContent = e.message; }
      } }, "Erstellen");
      return h("details", { class: "card" }, h("summary", {}, "Neuer Gutschein"),
        h("div", { class: "pair mt" }, field("Name (sieht der Spieler)", title), field("Eigener Code (oder Anfang der Zufallscodes)", code), field("Anzahl Codes", count, "Mehr als 1: zufällige Codes, z. B. für ein Gewinnspiel."), field("Einlösungen pro Code (0 = unbegrenzt)", uses, "Jeder Spieler kann einen Code nur einmal nutzen."), field("Gültig bis (leer = unbegrenzt)", expires)),
        h("h3", {}, "Inhalt"), picker.node, h("div", { class: "mt" }, money.node), error, h("div", { class: "row end" }, create));
    };
    return [
      h("h1", {}, "Gutscheine"),
      h("p", { class: "muted" }, "Codes für Tester, Social Media oder als Entschädigung. Spieler lösen sie auf der Webseite oder im Spiel ein, der Inhalt landet in ihrem Postfach. Codes dürfen nicht verkauft werden (Regeln von Google Play)."),
      can("admin") ? form() : readOnlyNote(),
      h("h3", {}, "Vorhandene Codes"),
      table(["Code", "Name", "Inhalt", "#Eingelöst", "Gültig bis", "Stand", "Erstellt", ""], groups.map((g) => {
        const v = g.codes[0], many = g.codes.length > 1, used = g.codes.reduce((a, x) => a + x.uses, 0), on = g.codes.some((x) => x.active);
        return { cells: [many ? `${v.code} … (${g.codes.length} Codes)` : h("strong", {}, v.code), v.title, contentCell(v, d.items), many ? `${used} / ${v.max_uses ? g.codes.length * v.max_uses : "∞"}` : `${used} / ${v.max_uses || "∞"}`, v.expires ? fmtTime(v.expires) : "unbegrenzt",
          !on ? badge("aus") : v.expires && v.expires < Date.now() / 1000 ? badge("abgelaufen", "serious") : badge("aktiv", "good"), h("div", {}, fmtTime(v.created), h("div", { class: "muted" }, v.created_by)),
          h("div", { class: "row" }, many ? h("button", { type: "button", onclick: () => ask("Codes", [{ node: h("textarea", { class: "codes", readonly: true }, g.codes.map((x) => x.code + (x.uses ? "  (benutzt)" : "")).join("\n")) }], "Schließen") }, "Codes zeigen")
            : h("button", { type: "button", onclick: async () => { const r = await act(api("voucher/uses?code=" + encodeURIComponent(v.code))); if (r) ask("Eingelöst von", [{ node: table(["Spieler", "Zeit"], r.uses.map((u) => ({ cells: [u.name, fmtTime(u.at)] }))) }], "Schließen"); } }, "Wer?"),
          can("admin") ? h("button", { type: "button", onclick: async () => { if (await act(api("voucher/active", { batch: v.batch, active: !on }), on ? "Ausgeschaltet" : "Eingeschaltet")) go("vouchers"); } }, on ? "Ausschalten" : "Einschalten") : null)] };
      })),
    ];
  },

  async gifts(target) {
    const d = await api("gifts");
    const make = () => {
      const player = h("input", { type: "number", min: 1, placeholder: "leer = alle Spieler", value: target ? target.id : "" }), days = h("input", { type: "number", min: 1, max: 365, value: 30 });
      const t = Object.fromEntries(["title_de", "title_en"].map((k) => [k, h("input", { name: k, maxlength: 60 })])), x = Object.fromEntries(["text_de", "text_en"].map((k) => [k, h("textarea", { name: k, maxlength: 500 })]));
      const picker = lookPicker(d.items, []), money = amountFields(d.limits), error = h("p", { class: "error", role: "alert" });
      const send = h("button", { class: "primary", type: "button", onclick: async () => {
        error.textContent = "";
        const body = { player: Number(player.value) || null, everyone: !player.value, days: Number(days.value) || 30, items: picker.value(), ...money.value() };
        for (const [k, el] of Object.entries({ ...t, ...x })) body[k] = el.value;
        const who = player.value ? (target && String(target.id) === player.value ? target.name : "Spieler " + player.value) : "ALLE Spieler";
        if (!(await ask(`An ${who} senden?`, [{ node: h("p", {}, body.title_de || "(ohne Titel)") }, { node: h("p", {}, amounts(body) || (body.items.length ? "" : "Nur Text, kein Geschenk")) }, { node: thumbs(body.items, d.items) }], "Senden"))) return;
        try { await api("gift/send", body); toast("Gesendet"); go("gifts"); } catch (e) { error.textContent = e.message; }
      } }, "Senden");
      return h("div", { class: "card" }, h("h2", {}, target ? `Nachricht an ${target.name}` : "Neue Nachricht oder Geschenk"),
        h("div", { class: "pair" }, field("Spieler-ID", player), field("Abholbar für … Tage", days), field("Titel (Deutsch)", t.title_de), field("Titel (Englisch)", t.title_en), field("Text (Deutsch)", x.text_de), field("Text (Englisch)", x.text_en)),
        h("details", { open: false }, h("summary", {}, "Geschenk anhängen"), h("div", { class: "mt" }, money.node), picker.node), error, h("div", { class: "row end" }, send));
    };
    return [
      h("h1", {}, "Geschenke & Post"),
      h("p", { class: "muted" }, "Landet im Postfach im Spiel und auf der Webseite. Ohne Anhang ist es eine einfache Nachricht."),
      can("admin") ? make() : readOnlyNote(),
      h("h3", {}, "Gesendet"),
      table(["Zeit", "An", "Titel", "Inhalt", "#Abgeholt", "Bis", ""], d.gifts.map((g) => ({ cells: [fmtTime(g.created), g.player ? h("a", { href: "#", onclick: (e) => { e.preventDefault(); go("player", g.player); } }, g.name) : badge("alle", "warning"), g.title_de, contentCell(g, d.items), g.claims, fmtTime(g.expires),
        can("admin") && g.expires > Date.now() / 1000 ? h("button", { type: "button", onclick: async () => { if (await act(api("gift/stop", { id: g.id }), "Beendet")) go("gifts"); } }, "Beenden") : ""] }))),
    ];
  },

  async support() {
    const status = state.ticketStatus || "open";
    const d = await api("tickets?status=" + status);
    return [
      h("h1", {}, "Support"),
      h("div", { class: "row" }, ["open", "answered", "closed"].map((s) => h("button", { type: "button", class: s === status ? "primary" : "", onclick: () => { state.ticketStatus = s; go("support"); } }, `${TICKET_STATE[s]} (${d.counts[s] || 0})`))),
      table(["Zuletzt", "Spieler", "Thema", "Betreff"], d.tickets.map((t) => ({ item: t.id, cells: [ago(t.updated), t.name, TOPIC[t.topic], t.subject] })), (id) => go("ticket", id)),
    ];
  },

  async ticket(id) {
    const { ticket: t } = await api("ticket?id=" + id);
    const text = h("textarea", { "aria-label": "Antwort", maxlength: 2000, placeholder: "Antwort an den Spieler. Dein Name wird ihm nicht angezeigt." });
    const send = async () => { if (text.value.trim() && await act(api("ticket/reply", { id: t.id, text: text.value }), "Antwort gesendet")) go("ticket", t.id); };
    return [
      h("div", { class: "row" }, h("button", { class: "ghost", type: "button", onclick: () => go("support") }, "« Alle Anfragen")),
      h("h1", {}, t.subject + " ", badge(TICKET_STATE[t.status], t.status === "open" ? "warning" : "")),
      h("p", { class: "muted" }, `${TOPIC[t.topic]} · `, h("a", { href: "#", onclick: (e) => { e.preventDefault(); go("player", t.player); } }, `${t.name} (ID ${t.player})`), ` · ${fmtTime(t.created)}`),
      h("div", { class: "chat" }, t.messages.map((m) => h("div", { class: "bubble " + m.author }, h("small", {}, `${m.author === "support" ? "Support (" + m.admin_name + ")" : t.name} · ${fmtTime(m.at)}`), m.text)),
        text, h("div", { class: "row end" }, h("button", { type: "button", onclick: async () => { if (await act(api("ticket/status", { id: t.id, status: t.status === "closed" ? "open" : "closed" }), "Gespeichert")) go("support"); } }, t.status === "closed" ? "Wieder öffnen" : "Schließen"), h("button", { class: "primary", type: "button", onclick: send }, "Antworten"))),
    ];
  },

  async reports() {
    const status = state.reportStatus || "open";
    const d = await api("reports?status=" + status);
    const handle = async (r, action, done) => { if (await act(api("report/handle", { id: r.id, action }), done)) go("reports"); };
    return [
      h("h1", {}, "Meldungen"),
      h("p", { class: "muted" }, "Spieler melden Namen, Gilden oder Beiträge auf der Gilden-Pinnwand. Bitte zeitnah prüfen: Google Play verlangt das bei Inhalten von Nutzern."),
      h("div", { class: "row" }, [["open", "Offen"], ["done", "Erledigt"]].map(([s, l]) => h("button", { type: "button", class: s === status ? "primary" : "", onclick: () => { state.reportStatus = s; go("reports"); } }, l))),
      table(["Zeit", "Was", "Inhalt bei der Meldung", "Grund", "Gemeldet von", ""], d.reports.map((r) => ({ cells: [fmtTime(r.created), { player: "Spieler", guild: "Gilde", post: "Beitrag" }[r.kind],
        r.kind === "player" ? h("a", { href: "#", onclick: (e) => { e.preventDefault(); go("player", r.target); } }, r.copy) : r.copy, h("div", {}, REASON[r.reason], r.text ? h("div", { class: "muted" }, r.text) : null), r.reporter_name,
        r.status === "open" ? h("div", { class: "row" }, r.kind === "post" ? h("button", { class: "danger", type: "button", onclick: () => handle(r, "remove_post", "Beitrag entfernt") }, "Beitrag entfernen") : null,
          h("button", { type: "button", onclick: () => handle(r, "done", "Erledigt") }, "Erledigt"), h("button", { type: "button", onclick: () => handle(r, "rejected", "Abgelehnt") }, "Unbegründet")) : h("span", { class: "muted" }, `${r.status === "rejected" ? "unbegründet" : "erledigt"} · ${r.handled_by}`)] }))),
    ];
  },

  async events() {
    const d = await api("events");
    const edit = async (e = {}) => {
      const v = await ask(e.id ? "Event ändern" : "Neues Event", [
        { label: "Titel (Deutsch)", name: "title_de", value: e.title_de, required: true, max: 40 }, { label: "Titel (Englisch)", name: "title_en", value: e.title_en, required: true, max: 40 },
        { label: "Text (Deutsch)", name: "text_de", type: "textarea", value: e.text_de, max: 200 }, { label: "Text (Englisch)", name: "text_en", type: "textarea", value: e.text_en, max: 200 },
        { label: "Start", name: "starts", type: "datetime-local", value: toLocal(e.starts || d.now), required: true }, { label: "Ende", name: "ends", type: "datetime-local", value: toLocal(e.ends || d.now + 3 * 86400), required: true },
        { label: "Mehr Münzen in World Eater (0–100 %)", name: "coin_bonus", type: "number", value: String(e.coin_bonus || 0) },
        { label: "Thema (bringt die passenden Pakete und das Geschenk in den Shop)", name: "theme", type: "select", options: Object.entries(THEME), value: e.theme || "" }], "Speichern");
      if (v && await act(api("event/save", { ...v, id: e.id, starts: fromLocal(v.starts), ends: fromLocal(v.ends), coin_bonus: Number(v.coin_bonus) || 0, active: e.id ? !!e.active : true }), "Gespeichert")) go("events");
    };
    return [
      h("h1", {}, "Live-Events"),
      h("p", { class: "muted" }, "Laufende und geplante Events sehen Spieler im Spiel und auf der Webseite. Der Münz-Bonus gilt für angemeldete Spieler der Online-Version."),
      can("admin") ? h("div", { class: "row" }, h("button", { class: "primary", type: "button", onclick: () => edit() }, "Neues Event"), Object.keys(EVENT_PLAN).map((theme) => h("button", { type: "button", onclick: () => edit(plannedEvent(theme, d.now)) }, "Vorlage " + EVENT_PLAN[theme].title_de))) : readOnlyNote(),
      h("p", { class: "muted" }, "Die Vorlagen füllen Text, Zeitraum und Thema aus. Gespeichert wird erst, wenn du im Fenster auf „Speichern“ drückst."),
      table(["Titel", "Zeitraum", "#Bonus", "Stand", ""], d.events.map((e) => ({ cells: [h("div", {}, h("strong", {}, e.title_de), " ", e.theme ? badge(THEME[e.theme]) : null, h("div", { class: "muted" }, e.text_de)), `${fmtTime(e.starts)} – ${fmtTime(e.ends)}`, e.coin_bonus ? `+${e.coin_bonus} % Münzen` : "–",
        !e.active ? badge("aus") : e.ends < d.now ? badge("vorbei") : e.starts > d.now ? badge("geplant", "warning") : badge("läuft", "good"),
        can("admin") ? h("div", { class: "row" }, h("button", { type: "button", onclick: () => edit(e) }, "Ändern"), h("button", { type: "button", onclick: async () => { if (await act(api("event/save", { ...e, active: !e.active }), "Gespeichert")) go("events"); } }, e.active ? "Ausschalten" : "Einschalten"),
          h("button", { class: "danger", type: "button", onclick: async () => { if (await ask("Event löschen?", [{ node: h("p", {}, e.title_de) }], "Löschen", true) && await act(api("event/delete", { id: e.id }), "Gelöscht")) go("events"); } }, "Löschen")) : ""] }))),
    ];
  },

  async scores() {
    const board = state.board || "score_week";
    const d = await api("scores?board=" + board);
    return [
      h("h1", {}, "Bestenlisten"),
      h("p", { class: "muted" }, "Diese Werte meldet das Spiel selbst. Unglaubwürdige Einträge kannst du entfernen; Preise für Plätze gibt es deshalb bewusst nicht."),
      h("div", { class: "row" }, h("select", { "aria-label": "Liste", onchange: (e) => { state.board = e.target.value; go("scores"); } }, Object.entries(BOARD).map(([v, t]) => h("option", { value: v, selected: v === board }, t)))),
      table(["#Platz", "Spieler", "#Wert", ""], d.scores.map((s, i) => ({ cells: [i + 1, h("a", { href: "#", onclick: (e) => { e.preventDefault(); go("player", s.id); } }, s.name), fmtNum(s.value),
        can("admin") ? h("button", { type: "button", onclick: async () => { if (await ask("Eintrag entfernen?", [{ node: h("p", {}, `${s.name}: ${fmtNum(s.value)}`) }], "Entfernen", true) && await act(api("score/delete", { player: s.id, board }), "Entfernt")) go("scores"); } }, "Entfernen") : ""] }))),
    ];
  },
});

function downloadText(name, text) {
  const url = URL.createObjectURL(new Blob(["\ufeff" + text], { type: "text/csv" }));
  const a = h("a", { href: url, download: name });
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
