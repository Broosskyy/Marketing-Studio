"use strict";
// Destroy Everything admin dashboard. All text from the server is inserted with textContent.
const state = { token: sessionStorage.getItem("de_admin_token") || "", admin: null, view: "overview", players: { q: "", status: "all", sort: "seen", page: 0 }, auditPage: 0 };
const $ = (id) => document.getElementById(id);
const RANK = { support: 0, admin: 1, owner: 2 };
const can = (role) => state.admin && RANK[state.admin.role] >= RANK[role];

function h(tag, attrs, ...children) {
  const el = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs || {})) {
    if (value === false || value === null || value === undefined) continue;
    if (key.startsWith("on")) el.addEventListener(key.slice(2), value);
    else if (key === "class") el.className = value;
    else el.setAttribute(key, value === true ? "" : value);
  }
  for (const child of children.flat()) {
    if (child === null || child === undefined || child === false) continue;
    el.append(child instanceof Node ? child : document.createTextNode(String(child)));
  }
  return el;
}
const fmtTime = (ts) => (ts ? new Date(ts * 1000).toLocaleString("de-DE", { dateStyle: "short", timeStyle: "short" }) : "–");
const fmtNum = (n) => (n === null || n === undefined ? "–" : Number(n).toLocaleString("de-DE"));
const fmtMoney = (cents, currency = "EUR") => (cents / 100).toLocaleString("de-DE", { style: "currency", currency });
const fmtBytes = (b) => (b > 1e6 ? (b / 1e6).toFixed(1) + " MB" : b > 1e3 ? (b / 1e3).toFixed(1) + " KB" : b + " B");
const PROVIDER = { test: "Test", google: "Google", google_test: "Google-Test", game: "Spielwährung" };
const price = (o) => (o.currency === "EUR" ? fmtMoney(o.price_cents) : o.currency === "FREE" ? "gratis" : fmtNum(o.price_cents) + (o.currency === "COINS" ? " Münzen" : " Kristalle"));
const STATUS = { paid: "bezahlt", pending: "offen", refunded: "erstattet" };
const badge = (text, kind) => h("span", { class: "badge " + (kind || "") }, text);
const ago = (ts) => {
  if (!ts) return "nie";
  const s = Date.now() / 1000 - ts;
  if (s < 120) return "gerade eben";
  if (s < 7200) return Math.round(s / 60) + " Min.";
  if (s < 172800) return Math.round(s / 3600) + " Std.";
  return Math.round(s / 86400) + " Tage";
};

function toast(text) {
  const el = $("toast");
  el.textContent = text;
  el.hidden = false;
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => (el.hidden = true), 4000);
}

const ERRORS = {
  "Invalid credentials": "Name oder Passwort falsch.",
  "Admin sign-in required": "Bitte erneut anmelden.",
  "Name unavailable": "Name ist vergeben.",
  "Type the player name to confirm": "Zur Bestätigung den Spielernamen genau eintippen.",
  "Another offer already uses this Google Play product ID": "Diese Produkt-ID der Play Console gehört schon zu einem anderen Paket.",
  "Only paid orders can be refunded": "Nur bezahlte Käufe können erstattet werden.",
  "You cannot disable yourself": "Du kannst dich nicht selbst deaktivieren.",
  "Wrong code": "Code falsch oder abgelaufen.",
  "Code required": "Bitte den 6-stelligen Code aus der Authenticator-App eingeben.",
  "Two-factor sign-in required": "Bitte zuerst die Zwei-Faktor-Anmeldung unter „Mein Konto“ einrichten.",
  "Two-factor sign-in is required on this server": "Auf diesem Server ist die Zwei-Faktor-Anmeldung Pflicht.",
};
const translate = (msg) => ERRORS[msg] || (msg.startsWith("Role ") ? "Dafür fehlt dir die Berechtigung (" + msg.slice(5, -9) + ")." : msg.startsWith("Too many attempts") ? "Zu viele Fehlversuche. Bitte " + msg.replace(/\D+/g, "") + " s warten." : msg);

async function api(path, body) {
  const options = { method: body === undefined ? "GET" : "POST", headers: { Authorization: "Bearer " + state.token } };
  if (body !== undefined) { options.headers["Content-Type"] = "application/json"; options.body = JSON.stringify(body); }
  const res = await fetch("/admin/api/" + path, options);
  let data = {};
  try { data = await res.json(); } catch (e) { data = { error: "HTTP " + res.status }; }
  if (res.status === 401 && path !== "login") { signOut(true); throw new Error(translate(data.error || "Admin sign-in required")); }
  if (!res.ok) { const err = new Error(translate(data.error || "HTTP " + res.status)); err.data = data; throw err; }
  return data;
}

// ---------- dialog ----------
function ask(title, fields, okText = "OK", danger = false) {
  return new Promise((resolve) => {
    const dialog = $("dialog");
    $("dialog-title").textContent = title;
    const body = $("dialog-body");
    body.replaceChildren(...fields.map((f) => f.node || h("label", {}, f.label, f.type === "textarea" ? h("textarea", { name: f.name, required: f.required, maxlength: f.max || 500 }, f.value || "") : f.type === "select" ? h("select", { name: f.name }, f.options.map((o) => (Array.isArray(o) ? o : [o, o])).map(([v, t]) => h("option", { value: v, selected: v === f.value }, t))) : h("input", { name: f.name, type: f.type || "text", value: f.value || "", required: f.required, minlength: f.min, maxlength: f.max, autocomplete: f.type === "password" ? "new-password" : "off" }))));
    $("dialog-error").textContent = "";
    const ok = $("dialog-ok");
    ok.textContent = okText;
    ok.className = danger ? "danger" : "primary";
    dialog.onclose = () => {
      if (dialog.returnValue !== "ok") return resolve(null);
      const values = {};
      for (const el of body.querySelectorAll("[name]")) values[el.name] = el.value;
      resolve(values);
    };
    dialog.returnValue = "";
    dialog.showModal();
  });
}
function showSecret(title, text, secret) {
  return ask(title, [{ node: h("p", {}, text) }, { node: h("p", { class: "secret" }, secret) }], "Notiert");
}
async function act(promise, done) {
  try { const r = await promise; if (done) toast(done); return r; } catch (e) { toast("Fehler: " + e.message); return null; }
}

// ---------- chart ----------
function barChart(title, series, unit, options = {}) {
  const W = 560, H = 190, padL = 34, padB = 24, padT = 10;
  const max = Math.max(1, ...series.map((d) => d.value));
  const nice = max <= 5 ? 5 : Math.ceil(max / 5) * 5;
  const plotW = W - padL - 4, plotH = H - padB - padT;
  const slot = plotW / series.length, barW = Math.max(4, slot - 2);
  const ns = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(ns, "svg");
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svg.setAttribute("role", "img");
  svg.setAttribute("aria-label", `${title}: ${series.map((d) => d.date + " " + d.value).join(", ")}`);
  const mk = (tag, attrs, text) => { const el = document.createElementNS(ns, tag); for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, v); if (text !== undefined) el.textContent = text; svg.append(el); return el; };
  for (const frac of [0, 0.5, 1]) {
    const y = padT + plotH * (1 - frac);
    mk("line", { x1: padL, x2: W - 4, y1: y, y2: y, class: "grid-line" });
    mk("text", { x: padL - 6, y: y + 4, "text-anchor": "end", class: "axis-text" }, fmtNum(Math.round(nice * frac)));
  }
  const tip = $("tooltip");
  series.forEach((d, i) => {
    const x = padL + i * slot + 1;
    const hgt = d.value > 0 ? Math.max(2, (d.value / nice) * plotH) : 0;
    const y = padT + plotH - hgt, r = Math.min(4, hgt, barW / 2);
    const hit = mk("rect", { x: padL + i * slot, y: padT, width: slot, height: plotH, class: "hit" });
    const bar = hgt > 0 ? mk("path", { class: "bar", d: `M${x},${padT + plotH} V${y + r} Q${x},${y} ${x + r},${y} H${x + barW - r} Q${x + barW},${y} ${x + barW},${y + r} V${padT + plotH} Z` }) : null;
    hit.addEventListener("mousemove", (ev) => { tip.textContent = `${d.date}: ${fmtNum(d.value)} ${unit}`; tip.hidden = false; tip.style.left = ev.clientX + 12 + "px"; tip.style.top = ev.clientY - 30 + "px"; if (bar) bar.classList.add("hover"); });
    hit.addEventListener("mouseleave", () => { tip.hidden = true; if (bar) bar.classList.remove("hover"); });
    const every = Math.max(1, Math.ceil(series.length / 6));
    if ((series.length - 1 - i) % every === 0) mk("text", i === series.length - 1 ? { x: W - 4, y: H - 6, "text-anchor": "end", class: "axis-text" } : { x: x + barW / 2, y: H - 6, "text-anchor": "middle", class: "axis-text" }, d.date);
  });
  const total = series.reduce((a, d) => a + d.value, 0);
  const table = h("table", { hidden: true }, h("thead", {}, h("tr", {}, h("th", {}, "Tag"), h("th", { class: "num" }, unit))), h("tbody", {}, series.map((d) => h("tr", {}, h("td", {}, d.date), h("td", { class: "num" }, fmtNum(d.value))))));
  const toggle = h("button", { class: "ghost", type: "button", onclick: () => { table.hidden = !table.hidden; svg.style.display = table.hidden ? "" : "none"; toggle.textContent = table.hidden ? "Tabelle" : "Diagramm"; } }, "Tabelle");
  return h("div", { class: "card chart" }, h("div", { class: "chart-head" }, h("div", {}, h("h2", {}, title), h("span", { class: "total" }, options.note || `Summe ${series.length} Tage: ${fmtNum(total)}`)), toggle), svg, table);
}

function tile(label, value, note) {
  const isText = typeof value === "string" && !/^[\d.,\s%€:+-]+$/.test(value);
  return h("div", { class: "card tile" }, h("div", { class: isText ? "value text" : "value" }, value), h("div", { class: "label" }, label), note ? h("div", { class: "note" }, note) : null);
}
function table(headers, rows, onRow) {
  return h("div", { class: "table-wrap" }, h("table", {},
    h("thead", {}, h("tr", {}, headers.map((x) => h("th", { class: x.startsWith("#") ? "num" : "" }, x.replace(/^#/, ""))))),
    h("tbody", {}, rows.length ? rows.map((r) => h("tr", onRow ? { class: "click", tabindex: 0, onclick: () => onRow(r.item), onkeydown: (e) => e.key === "Enter" && onRow(r.item) } : {}, r.cells.map((c, i) => h("td", { class: headers[i] && headers[i].startsWith("#") ? "num" : "" }, c))))
      : [h("tr", {}, h("td", { colspan: headers.length, class: "muted" }, "Keine Einträge"))])));
}

// ---------- views ----------
// Shop, vouchers, gifts, support, reports, events and score boards are in business.js.
const VIEWS = {
  overview: ["Übersicht", "support"], stats: ["Auswertung", "admin"],
  players: ["Spieler", "support", "Spieler & Hilfe"], support: ["Support", "support"], reports: ["Meldungen", "support"],
  community: ["Gilden & Ranglisten", "support"], scores: ["Bestenlisten", "support"],
  products: ["Shop-Pakete", "support", "Shop & Aktionen"], vouchers: ["Gutscheine", "support"], gifts: ["Geschenke & Post", "support"],
  events: ["Live-Events", "support"], orders: ["Käufe", "support"], ads: ["Werbung", "support"],
  settings: ["Einstellungen", "support", "Betrieb"], admins: ["Admins", "owner"], audit: ["Protokoll", "support"], system: ["Server", "admin"], account: ["Mein Konto", "support"],
};
const SUBVIEW = { player: "players", product: "products", ticket: "support" };
function renderNav() {
  const current = SUBVIEW[state.view] || state.view;
  $("nav").replaceChildren(...Object.entries(VIEWS).filter(([, [, role]]) => can(role)).flatMap(([id, [label, , group]]) => [
    group ? h("div", { class: "nav-group" }, group) : null,
    h("button", { type: "button", "data-view": id, "aria-current": current === id ? "page" : false, onclick: () => go(id) }, label,
      state.counts && state.counts[id] ? h("span", { class: "count" }, state.counts[id]) : null)]).filter(Boolean));
}
async function go(view, arg) {
  state.view = view;
  renderNav();
  const target = $("view");
  target.replaceChildren(h("p", { class: "muted" }, "Lade…"));
  try { target.replaceChildren(...[].concat(await RENDER[view](arg)).filter((x) => x !== null && x !== undefined && x !== false)); }
  catch (e) { target.replaceChildren(h("p", { class: "error" }, "Fehler: " + e.message)); }
  refreshFlags();
}
async function refreshFlags() {
  try {
    const { config, test_payments } = await api("config");
    $("flags").replaceChildren(...[
      config.maintenance ? badge("Wartung AN", "critical") : badge("Online", "good"),
      badge("Shop " + (config.shop_enabled ? "an" : "aus"), config.shop_enabled ? "warning" : ""),
      badge("Werbung " + (config.ads_enabled ? "an" : "aus"), config.ads_enabled ? "warning" : ""),
      test_payments ? badge("Testzahlungen", "serious") : null].filter(Boolean));
  } catch (e) { /* shown elsewhere */ }
}

const RENDER = {
  async overview() {
    const o = await api("overview");
    state.counts = { support: o.tickets_open, reports: o.reports_open };
    renderNav();
    return [
      h("h1", {}, "Übersicht"),
      h("p", { class: "muted" }, "Alle Zahlen kommen direkt aus der Datenbank dieses Servers. Tage in UTC."),
      h("div", { class: "grid tiles" },
        tile("Spieler", fmtNum(o.players), `${fmtNum(o.banned)} gesperrt · ${fmtNum(o.deleted)} gelöscht`),
        tile("Neu heute", fmtNum(o.new_today), `${fmtNum(o.new_7d)} in 7 Tagen`),
        tile("Aktiv heute", fmtNum(o.dau), "angemeldete Spieler"),
        tile("Aktiv 7 Tage", fmtNum(o.wau)), tile("Aktiv 30 Tage", fmtNum(o.mau)),
        tile("Angemeldet", fmtNum(o.sessions), "gültige Sitzungen"),
        tile("Cloud-Spielstände", fmtNum(o.cloud_saves), fmtBytes(o.cloud_bytes)),
        tile("Echter Umsatz", fmtMoney(o.revenue_real_cents), "von Google Play bestätigt"),
        tile("Support offen", fmtNum(o.tickets_open), `${fmtNum(o.reports_open)} Meldungen offen`), tile("Codes eingelöst", fmtNum(o.vouchers_used)),
        tile("Testkäufe", fmtMoney(o.revenue_test_cents), `${fmtNum(o.orders_paid)} bezahlt · ${fmtNum(o.orders_refunded)} erstattet`),
        tile("Werbebelohnungen", fmtNum(o.ads_today), `${fmtNum(o.ads_7d)} in 7 Tagen`),
        tile("Gilden", fmtNum(o.guilds)), tile("PvP-Matches", fmtNum(o.matches), `${fmtNum(o.matches_active)} laufen`),
        tile("Live-Arenen", o.live ? fmtNum(o.live.arenas) : "–", o.live ? `${fmtNum(o.live.players)} spielen · ${fmtNum(o.live.searching)} suchen · Auslastung ${Math.round(100 * o.live.step_ms / o.live.full_ms)} %` : "nur auf einem dauerhaft laufenden Server"),
        tile("Weltboss", o.world_boss_percent + " %", "diese Woche")),
      renderChecklist(o.checklist),
      h("div", { class: "grid two mt" },
        barChart("Neue Spieler pro Tag", o.series_new, "neue Spieler"),
        barChart("Aktive Spieler pro Tag", o.series_active, "aktive Spieler"),
        barChart("Werbebelohnungen pro Tag", o.series_ads, "Belohnungen")),
    ];
  },

  async players() {
    const p = state.players;
    const params = new URLSearchParams({ q: p.q, status: p.status, sort: p.sort, page: p.page });
    const data = await api("players?" + params);
    const search = h("input", { type: "search", placeholder: "Name oder ID", value: p.q, "aria-label": "Suche" });
    const status = h("select", { "aria-label": "Status" }, [["all", "Alle"], ["active", "Aktiv"], ["banned", "Gesperrt"], ["deleted", "Gelöscht"]].map(([v, t]) => h("option", { value: v, selected: v === p.status }, t)));
    const sort = h("select", { "aria-label": "Sortierung" }, [["seen", "Zuletzt gesehen"], ["new", "Neueste"], ["wins", "Meiste Siege"], ["name", "Name"]].map(([v, t]) => h("option", { value: v, selected: v === p.sort }, t)));
    const apply = () => { Object.assign(p, { q: search.value.trim(), status: status.value, sort: sort.value, page: 0 }); go("players"); };
    search.addEventListener("keydown", (e) => e.key === "Enter" && apply());
    status.addEventListener("change", apply); sort.addEventListener("change", apply);
    const pages = Math.max(1, Math.ceil(data.total / 50));
    return [
      h("h1", {}, "Spieler"),
      h("div", { class: "row" }, search, status, sort, h("button", { class: "primary", type: "button", onclick: apply }, "Suchen")),
      h("p", { class: "muted" }, `${fmtNum(data.total)} Treffer`),
      table(["#ID", "Name", "Status", "Gilde", "#Siege", "Zuletzt", "Registriert", "#Cloud-Rev.", "#Items"], data.players.map((x) => ({
        item: x.id,
        cells: [x.id, x.name, x.deleted ? badge("gelöscht") : x.banned ? badge("gesperrt", "critical") : badge("aktiv", "good"), x.guild || "–", fmtNum(x.wins), ago(x.last_seen), fmtTime(x.created), x.save_rev || "–", x.items],
      })), (id) => go("player", id)),
      h("div", { class: "row pager" },
        h("button", { type: "button", disabled: p.page <= 0, onclick: () => { p.page--; go("players"); } }, "« Zurück"),
        h("span", { class: "muted" }, `Seite ${p.page + 1} / ${pages}`),
        h("button", { type: "button", disabled: p.page + 1 >= pages, onclick: () => { p.page++; go("players"); } }, "Weiter »")),
    ];
  },

  async player(id) {
    const d = await api("player?id=" + id);
    const pl = d.player;
    const post = async (action, body, done) => { if (await act(api("player/" + action, Object.assign({ id: pl.id }, body)), done)) go("player", pl.id); };
    const actions = h("div", { class: "row" },
      pl.deleted ? null : pl.banned
        ? h("button", { type: "button", onclick: () => post("unban", {}, "Sperre aufgehoben") }, "Entsperren")
        : h("button", { class: "danger", type: "button", onclick: async () => { const v = await ask("Spieler sperren", [{ label: "Grund (für das Protokoll)", name: "reason", type: "textarea", required: true, max: 200 }], "Sperren", true); if (v) post("ban", { reason: v.reason }, "Gesperrt und abgemeldet"); } }, "Sperren"),
      pl.deleted ? null : h("button", { type: "button", onclick: () => post("logout", {}, "Alle Sitzungen beendet") }, `Abmelden (${d.sessions})`),
      pl.deleted ? null : h("button", { type: "button", onclick: async () => { const v = await ask("Umbenennen", [{ label: "Neuer Name (3–20, Buchstaben/Zahlen/_)", name: "name", value: pl.name, required: true, max: 20 }], "Umbenennen"); if (v) post("rename", { name: v.name }, "Umbenannt"); } }, "Umbenennen"),
      can("admin") && !pl.deleted ? h("button", { type: "button", onclick: async () => { const v = await ask("Passwort zurücksetzen", [{ node: h("p", {}, "Der Spieler wird abgemeldet und bekommt ein Einmal-Passwort, das du ihm sicher mitteilst.") }], "Zurücksetzen", true); if (v) { const r = await act(api("player/reset_password", { id: pl.id })); if (r) { await showSecret("Neues Passwort", "Nur jetzt sichtbar:", r.temporary_password); go("player", pl.id); } } } }, "Passwort zurücksetzen") : null,
      can("admin") && !pl.deleted ? h("button", { type: "button", onclick: async () => { const v = await ask("Weltboss-Treffer dieser Woche löschen?", [{ node: h("p", {}, `${fmtNum(d.world_boss_damage)} Schaden werden entfernt (z. B. bei Betrug).`) }], "Löschen", true); if (v) post("clear_world_boss", {}, "Treffer entfernt"); } }, "Weltboss-Treffer löschen") : null,
      h("button", { type: "button", onclick: async () => { const r = await act(api("player/export?id=" + pl.id)); if (r) download(`spieler-${pl.id}.json`, r); } }, "Daten exportieren"),
      can("admin") && !pl.deleted ? h("button", { class: "danger", type: "button", onclick: async () => { const v = await ask("Konto löschen", [{ node: h("p", {}, "Name, Passwort, Cloud-Spielstände, Items, Freunde und Gilde werden entfernt. Matches bleiben anonym. Das lässt sich nicht rückgängig machen.") }, { label: `Zur Bestätigung „${pl.name}“ eintippen`, name: "confirm", required: true }], "Endgültig löschen", true); if (v) post("delete", { confirm: v.confirm }, "Konto gelöscht"); } }, "Konto löschen") : null);

    const itemSelect = h("select", { "aria-label": "Item" }, d.items.map((i) => h("option", { value: i }, i)));
    const present = can("admin") && !pl.deleted ? h("button", { class: "primary", type: "button", onclick: () => go("gifts", { id: pl.id, name: pl.name }) }, "Geschenk oder Nachricht senden") : null;
    const owned = d.entitlements.filter((e) => !e.revoked);
    return [
      h("div", { class: "row" }, h("button", { class: "ghost", type: "button", onclick: () => go("players") }, "« Spielerliste")),
      h("h1", {}, `${pl.name} `, pl.deleted ? badge("gelöscht") : pl.banned ? badge("gesperrt", "critical") : badge("aktiv", "good")),
      pl.banned ? h("p", { class: "error" }, "Sperrgrund: " + pl.ban_reason) : null,
      h("div", { class: "grid tiles" },
        tile("Spieler-ID", pl.id), tile("Registriert", fmtTime(pl.created)), tile("Zuletzt gesehen", ago(pl.last_seen), fmtTime(pl.last_seen)),
        tile("Aktive Tage", fmtNum(d.active_days_30), "letzte 30 Tage"), tile("PvP", `${pl.wins} : ${pl.losses}`, `Saison ${d.rank.rating} Elo`),
        tile("Gilde", d.guild ? d.guild.name : "–", d.guild ? d.guild.role : ""), tile("Anmeldung", d.google ? "Google" : "Passwort"), tile("Weltboss", fmtNum(d.world_boss_damage), "Schaden diese Woche")),
      h("h3", {}, "Aktionen"), actions, present ? h("div", { class: "row mt" }, present) : null,
      d.reports.length ? h("h3", {}, "Meldungen über diesen Spieler") : null,
      d.reports.length ? table(["Zeit", "Grund", "Text", "Stand"], d.reports.map((r) => ({ cells: [fmtTime(r.created), REASON[r.reason] || r.reason, r.text || "–", r.status === "open" ? badge("offen", "warning") : badge("erledigt")] }))) : null,
      d.tickets.length ? h("h3", {}, "Support-Anfragen") : null,
      d.tickets.length ? table(["Betreff", "Stand", "Zuletzt"], d.tickets.map((t) => ({ item: t.id, cells: [t.subject, TICKET_STATE[t.status], fmtTime(t.updated)] })), (id) => go("ticket", id)) : null,
      h("h3", {}, "Cloud-Spielstand"),
      d.save_summary ? h("p", {}, `Rev. ${d.save_summary.rev}: ${fmtNum(d.save_summary.coins)} Münzen · World-Eater-Rekord ${fmtNum(d.save_summary.eater_best)} · ${fmtNum(d.save_summary.eater_wins)} Siege · Sprache ${d.save_summary.language || "–"}`) : h("p", { class: "muted" }, "Kein Cloud-Spielstand."),
      table(["#Rev.", "Gespeichert", "Gerät", "#Größe", ""], d.saves.map((s) => ({ cells: [s.rev, fmtTime(s.created), s.device || "–", fmtBytes(s.size), h("div", { class: "row" },
        h("button", { type: "button", onclick: async () => { const r = await act(api(`player/save?id=${pl.id}&rev=${s.rev}`)); if (r) ask(`Spielstand Rev. ${s.rev}`, [{ node: h("pre", { class: "json" }, JSON.stringify(r.data, null, 2)) }], "Schließen"); } }, "Ansehen"),
        can("admin") && !pl.deleted && s.rev !== d.saves[0].rev ? h("button", { type: "button", onclick: async () => { const v = await ask(`Rev. ${s.rev} wiederherstellen?`, [{ node: h("p", {}, "Wird als neue Revision gespeichert, nichts wird überschrieben. Der Spieler lädt sie im Spiel über „Aus Cloud laden“.") }], "Wiederherstellen"); if (v) post("restore_save", { rev: s.rev }, "Wiederhergestellt"); } }, "Wiederherstellen") : null)] }))),
      h("h3", {}, "Items (Kosmetik)"),
      h("p", {}, owned.length ? owned.map((e) => e.item).join(", ") : h("span", { class: "muted" }, "keine")),
      can("admin") && !pl.deleted ? h("div", { class: "row" }, itemSelect,
        h("button", { type: "button", onclick: () => post("grant", { item: itemSelect.value }, "Item vergeben") }, "Vergeben"),
        h("button", { type: "button", onclick: () => post("revoke", { item: itemSelect.value }, "Item entzogen") }, "Entziehen")) : null,
      h("h3", {}, "Käufe"),
      table(["Bestellung", "Produkt", "#Preis", "Anbieter", "Status", "Zeit"], d.orders.map((o) => ({ cells: [o.id, o.title || o.product, price(o), PROVIDER[o.provider] || o.provider, STATUS[o.status] || o.status, fmtTime(o.created)] }))),
      h("h3", {}, "Werbebelohnungen (letzte 30)"),
      table(["Platzierung", "Zeit"], d.ads.map((a) => ({ cells: [a.placement, fmtTime(a.created)] }))),
      h("h3", {}, "Protokoll zu diesem Spieler"),
      table(["Zeit", "Admin", "Aktion", "Details"], d.audit.map((a) => ({ cells: [fmtTime(a.at), a.admin_name, a.action, a.detail] }))),
    ];
  },

  async orders() {
    const status = state.orderStatus || "all";
    const data = await api("orders?status=" + status);
    const filter = h("select", { "aria-label": "Status", onchange: (e) => { state.orderStatus = e.target.value; go("orders"); } }, [["all", "Alle"], ["pending", "Offen"], ["paid", "Bezahlt"], ["refunded", "Erstattet"]].map(([v, t]) => h("option", { value: v, selected: v === status }, t)));
    return [
      h("h1", {}, "Käufe"),
      h("p", { class: "muted" }, "„Test“-Käufe entstehen nur, wenn der Server mit --test-payments läuft, und kosten kein Geld. „Spielwährung“ wurde mit Münzen oder Kristallen bezahlt. Eine Erstattung hier entzieht nur die Items: Das Geld eines Google-Kaufs erstattest du in der Play Console."),
      h("div", { class: "row" }, filter), can("admin") ? booksExport() : null,
      table(["Bestellung", "Spieler", "Produkt", "#Preis", "Anbieter", "Status", "Zeit", ""], data.orders.map((o) => ({ cells: [o.id, h("a", { href: "#", onclick: (e) => { e.preventDefault(); go("player", o.player); } }, o.name), o.title || o.product, price(o), PROVIDER[o.provider] || o.provider, o.status === "paid" ? badge("bezahlt", "good") : o.status === "refunded" ? badge("erstattet", "serious") : badge("offen"), fmtTime(o.created),
        o.status === "paid" && o.currency === "EUR" && can("admin") ? h("button", { type: "button", onclick: async () => { const v = await ask("Kauf erstatten?", [{ node: h("p", {}, "Die freigeschalteten Items werden entzogen, falls kein anderer Kauf sie abdeckt.") }], "Erstatten", true); if (v && await act(api("order/refund", { id: o.id }), "Erstattet")) go("orders"); } }, "Erstatten") : ""] }))),
    ];
  },

  async ads() {
    const data = await api("ads");
    const cfg = (await api("config")).config;
    return [
      h("h1", {}, "Werbung"),
      h("p", { class: "muted" }, `Belohnungsvideos sind ${cfg.ads_enabled ? "eingeschaltet" : "ausgeschaltet"}. Tageslimit: Wiederbeleben ${cfg.ad_cap_revive}, ×2 Münzen ${cfg.ad_cap_double_coins}. Ein Werbeanbieter ist noch nicht angebunden.`),
      h("div", { class: "grid tiles" }, tile("Wiederbeleben", fmtNum(data.by_placement_7d.revive || 0), "7 Tage"), tile("×2 Münzen", fmtNum(data.by_placement_7d.double_coins || 0), "7 Tage")),
      h("div", { class: "grid two mt" }, barChart("Belohnungen pro Tag", data.series, "Belohnungen")),
      h("h3", {}, "Meiste Belohnungen heute"),
      table(["Spieler", "#Anzahl"], data.top_today.map((x) => ({ item: x.id, cells: [x.name, x.n] })), (id) => go("player", id)),
    ];
  },

  async community() {
    const [g, r] = await Promise.all([api("guilds"), api("rankings")]);
    const guildRows = g.guilds.map((x) => ({ cells: [x.id, x.name, x.owner_name, x.members, can("admin") ? h("div", { class: "row" },
      h("button", { type: "button", onclick: async () => { const v = await ask("Gilde umbenennen", [{ label: "Neuer Name (3–24)", name: "name", value: x.name, required: true, max: 24 }], "Umbenennen"); if (v && await act(api("guild/rename", { id: x.id, name: v.name }), "Umbenannt")) go("community"); } }, "Umbenennen"),
      h("button", { class: "danger", type: "button", onclick: async () => { const v = await ask(`Gilde „${x.name}“ auflösen?`, [{ node: h("p", {}, "Alle Mitglieder verlieren die Gilde.") }], "Auflösen", true); if (v && await act(api("guild/disband", { id: x.id }), "Aufgelöst")) go("community"); } }, "Auflösen")) : ""] }));
    const flag = (x) => (x.banned ? badge("gesperrt", "critical") : "");
    return [
      h("h1", {}, "Gilden & Ranglisten"),
      h("p", { class: "muted" }, "Gesperrte Spieler erscheinen in den öffentlichen Ranglisten nicht; hier sind sie markiert."),
      h("h3", {}, "Gilden"), table(["#ID", "Name", "Anführer", "#Mitglieder", ""], guildRows),
      h("div", { class: "grid two" },
        h("div", {}, h("h3", {}, `Saison ${r.season} (Elo)`), table(["Spieler", "#Elo", "#S/N", ""], r.ranked.map((x) => ({ item: x.id, cells: [x.name, x.rating, `${x.wins}/${x.losses}`, flag(x)] })), (id) => go("player", id))),
        h("div", {}, h("h3", {}, "Weltboss diese Woche"), table(["Spieler", "#Schaden", "#Treffer", ""], r.world_boss.map((x) => ({ item: x.id, cells: [x.name, fmtNum(x.damage), x.hits, flag(x)] })), (id) => go("player", id)))),
    ];
  },

  async settings() {
    const { config, test_payments } = await api("config");
    const readOnly = !can("admin");
    const field = (key, label, type = "text") => type === "bool"
      ? h("label", { class: "check" }, h("input", { type: "checkbox", name: key, checked: config[key], disabled: readOnly }), label)
      : type === "textarea" ? h("label", {}, label, h("textarea", { name: key, maxlength: 500, disabled: readOnly }, config[key]))
      : type === "long" ? h("label", {}, label, h("textarea", { name: key, class: "long", maxlength: key === "legal_privacy" ? 30000 : 3000, disabled: readOnly }, config[key]))
      : h("label", {}, label, h("input", { name: key, type, value: config[key], disabled: readOnly, min: type === "number" ? 0 : null, maxlength: type === "number" ? null : 500 }));
    const form = h("form", { class: "grid two" },
      h("div", { class: "card" }, h("h2", {}, "Betrieb"),
        field("maintenance", "Wartungsmodus (Spieler können sich nicht anmelden)", "bool"),
        field("news_de", "Neuigkeit im Spiel (Deutsch)", "textarea"), field("news_en", "Neuigkeit im Spiel (Englisch)", "textarea")),
      h("div", { class: "card" }, h("h2", {}, "Einnahmen"),
        field("shop_enabled", "Shop geöffnet", "bool"), field("spotlight", "Hinweis auf Angebote im Hauptmenü (eine Zeile, kein Fenster)", "bool"), field("ads_enabled", "Belohnungsvideos erlaubt", "bool"),
        field("ad_cap_revive", "Tageslimit Wiederbeleben", "number"), field("ad_cap_double_coins", "Tageslimit ×2 Münzen", "number"),
        h("p", { class: "muted" }, test_payments ? "Testzahlungen sind an (Startoption --test-payments)." : "Testzahlungen sind aus.")),
      h("div", { class: "card" }, h("h2", {}, "Downloads (Webseite und Update-Hinweis)"),
        field("url_web", "Im Browser spielen (https://…)", "url"), field("url_play", "Google Play (https://…)", "url"),
        field("url_android", "APK-Datei (https://…)", "url"), field("url_ios", "App Store (https://…)", "url"),
        h("p", { class: "muted" }, "Leere Felder zeigt die Webseite als „kommt später“. Das Spiel öffnet auf Android zuerst Google Play, sonst die APK.")),
      h("div", { class: "card" }, h("h2", {}, "Updates (version.json)"),
        field("latest_code", "Neuester Versionscode", "number"), field("latest_version", "Neueste Version (Text, z. B. 1.1.0)"),
        field("min_code", "Älteste erlaubte Version für Online (Versionscode, 0 = alle)", "number"),
        h("p", { class: "muted" }, "Ältere Spiele zeigen im Menü „Neue Version“. Unter der ältesten erlaubten Version sind die Online-Seiten gesperrt, bis das Update installiert ist.")),
      h("div", { class: "card wide" }, h("h2", {}, "Rechtliches und Kontakt"),
        h("p", { class: "muted" }, "Diese Angaben stehen nur in dieser Datenbank, nie im Repository. Impressum und Datenschutz brauchst du vor dem öffentlichen Start."),
        field("support_email", "Support-E-Mail (öffentlich auf der Webseite)", "email"),
        field("legal_imprint", "Impressum", "long"), field("legal_privacy", "Datenschutzerklärung", "long")));
    const error = h("p", { class: "error", role: "alert" });
    const save = h("button", { class: "primary", type: "button", disabled: readOnly, onclick: async () => {
      const changes = {};
      for (const el of form.querySelectorAll("[name]")) {
        const v = el.type === "checkbox" ? el.checked : el.type === "number" ? Number(el.value) : el.value;
        if (v !== config[el.name]) changes[el.name] = v;
      }
      if (!Object.keys(changes).length) { toast("Keine Änderungen."); return; }
      try { await api("config", { changes }); toast("Gespeichert: " + Object.keys(changes).join(", ")); go("settings"); } catch (e) { error.textContent = e.message; }
    } }, "Speichern");
    return [h("h1", {}, "Einstellungen"), readOnly ? h("p", { class: "muted" }, "Nur lesen: Änderungen brauchen die Rolle „admin“.") : null, form, h("div", { class: "row end" }, save), error];
  },

  async admins() {
    const data = await api("admins");
    const create = h("button", { class: "primary", type: "button", onclick: async () => {
      const v = await ask("Admin anlegen", [{ label: "Name", name: "name", required: true, max: 32 }, { label: "Passwort (mind. 12 Zeichen)", name: "password", type: "password", required: true, min: 12, max: 128 }, { label: "Rolle", name: "role", type: "select", options: ["support", "admin", "owner"] }], "Anlegen");
      if (v && await act(api("admins/create", v), "Admin angelegt")) go("admins");
    } }, "Admin anlegen");
    return [
      h("h1", {}, "Admins"),
      h("p", { class: "muted" }, "support: lesen, Anfragen beantworten, Meldungen bearbeiten, sperren, abmelden, umbenennen · admin: zusätzlich Shop, Gutscheine, Geschenke, Events, Erstattungen, Einstellungen, Löschen · owner: zusätzlich Admins verwalten."),
      h("div", { class: "row" }, create),
      table(["#ID", "Name", "Rolle", "Angelegt", "Zwei-Faktor", "Status", ""], data.admins.map((a) => ({ cells: [a.id, a.name, a.role, fmtTime(a.created), a.totp ? badge("an", "good") : badge("aus"), a.disabled ? badge("deaktiviert") : badge("aktiv", "good"),
        a.id === state.admin.id ? h("span", { class: "muted" }, "du") : h("span", { class: "row" },
          h("button", { type: "button", onclick: async () => { if (await act(api(a.disabled ? "admins/enable" : "admins/disable", { id: a.id }), a.disabled ? "Aktiviert" : "Deaktiviert")) go("admins"); } }, a.disabled ? "Aktivieren" : "Deaktivieren"),
          a.totp ? h("button", { type: "button", onclick: async () => { const v = await ask("Zwei-Faktor zurücksetzen", [{ node: h("p", {}, `${a.name} muss die Authenticator-App danach neu einrichten. Nur nutzen, wenn das Handy verloren ist.`) }], "Zurücksetzen", true); if (v && await act(api("admins/reset_totp", { id: a.id }), "Zwei-Faktor zurückgesetzt")) go("admins"); } }, "2FA zurücksetzen") : null)] }))),
    ];
  },

  async audit() {
    const data = await api("audit?page=" + state.auditPage);
    return [
      h("h1", {}, "Protokoll"),
      h("p", { class: "muted" }, "Jede Admin-Aktion wird hier unveränderlich festgehalten."),
      table(["Zeit", "Admin", "Aktion", "Ziel", "Details"], data.entries.map((a) => ({ cells: [fmtTime(a.at), a.admin_name, a.action, a.target, a.detail] }))),
      h("div", { class: "row pager" },
        h("button", { type: "button", disabled: state.auditPage <= 0, onclick: () => { state.auditPage--; go("audit"); } }, "« Neuere"),
        h("button", { type: "button", disabled: data.entries.length < 100, onclick: () => { state.auditPage++; go("audit"); } }, "Ältere »")),
    ];
  },

  async account() {
    const change = h("button", { class: "primary", type: "button", onclick: async () => {
      const v = await ask("Passwort ändern", [{ label: "Aktuelles Passwort", name: "old", type: "password", required: true }, { label: "Neues Passwort (mind. 12 Zeichen)", name: "new", type: "password", required: true, min: 12, max: 128 }], "Ändern");
      if (v) await act(api("password", v), "Passwort geändert, andere Sitzungen beendet");
    } }, "Passwort ändern");
    const twoFactor = state.admin.totp
      ? h("button", { type: "button", onclick: async () => {
          const v = await ask("Zwei-Faktor ausschalten", [{ label: "Passwort zur Bestätigung", name: "password", type: "password", required: true }], "Ausschalten", true);
          if (v && await act(api("totp/disable", v), "Zwei-Faktor ausgeschaltet")) { state.admin.totp = false; go("account"); }
        } }, "Zwei-Faktor ausschalten")
      : h("button", { class: "primary", type: "button", onclick: async () => {
          const setup = await act(api("totp/setup", {}));
          if (!setup) return;
          const v = await ask("Zwei-Faktor einrichten", [
            { node: h("p", {}, "1. In einer Authenticator-App (z. B. Google Authenticator, Aegis, 1Password) „Schlüssel manuell eingeben“ wählen.") },
            { node: h("p", {}, "2. Diesen Schlüssel eintragen (Typ: zeitbasiert):") },
            { node: h("p", { class: "secret" }, setup.secret.match(/.{1,4}/g).join(" ")) },
            { label: "3. Den 6-stelligen Code aus der App eingeben", name: "code", required: true, min: 6, max: 6 },
          ], "Einschalten");
          if (v && await act(api("totp/enable", { code: v.code.trim() }), "Zwei-Faktor eingeschaltet")) { state.admin.totp = true; go("account"); }
        } }, "Zwei-Faktor einrichten");
    return [h("h1", {}, "Mein Konto"), h("p", {}, `${state.admin.name} · Rolle ${state.admin.role}`),
      state.totpRequired && !state.admin.totp ? h("p", { class: "error" }, "Auf diesem Server ist die Zwei-Faktor-Anmeldung Pflicht. Bitte jetzt einrichten.") : null,
      h("div", { class: "card mt" }, h("h2", {}, "Zwei-Faktor-Anmeldung"), h("p", { class: "muted" }, state.admin.totp ? "Eingeschaltet: Beim Anmelden wird zusätzlich ein Code aus der App abgefragt." : "Aus. Empfohlen, sobald das Dashboard im Internet erreichbar ist."), twoFactor),
      h("div", { class: "row mt" }, change)];
  },
};

function download(name, data) {
  const url = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2)], { type: "application/json" }));
  const a = h("a", { href: url, download: name });
  document.body.append(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

// ---------- session ----------
function signOut(expired) {
  if (!expired && state.token) api("logout", {}).catch(() => {});
  state.token = ""; state.admin = null;
  sessionStorage.removeItem("de_admin_token");
  $("app").hidden = true; $("login").hidden = false;
  if (expired) $("login-error").textContent = "Sitzung abgelaufen, bitte erneut anmelden.";
}
async function start() {
  let me;
  try { me = await api("me"); } catch (e) { return; }
  state.admin = me.admin; state.totpRequired = !!me.totp_required;
  $("login").hidden = true; $("app").hidden = false;
  $("who").textContent = `${state.admin.name} (${state.admin.role})`;
  go(state.totpRequired && !state.admin.totp ? "account" : "overview");
}
$("login-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  $("login-error").textContent = "";
  try {
    const body = { name: form.get("name"), password: form.get("password") };
    if (!$("code-row").hidden && form.get("code")) body.code = String(form.get("code")).trim();
    const r = await api("login", body);
    state.token = r.token; sessionStorage.setItem("de_admin_token", r.token);
    e.target.reset();
    $("code-row").hidden = true;
    start();
  } catch (err) {
    $("login-error").textContent = err.message;
    if (err.data && err.data.code_required) { $("code-row").hidden = false; $("code-row").querySelector("input").focus(); }
  }
});
$("logout").addEventListener("click", () => signOut(false));
if (state.token) start(); else $("login").hidden = false;
