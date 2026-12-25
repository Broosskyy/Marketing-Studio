"use strict";
// Account area. The session token stays in this tab unless "stay signed in" was chosen.
const session = {
  get token() { try { return sessionStorage.getItem("de_token") || store.get("de_token") || ""; } catch (e) { return ""; } },
  set(token, keep) { try { sessionStorage.removeItem("de_token"); store.set("de_token", null); if (token) keep ? store.set("de_token", token) : sessionStorage.setItem("de_token", token); } catch (e) { /* private mode */ } },
};
const api = async (path, body) => {
  try { return await call(path, body, session.token); }
  catch (e) { if (e.status === 401 && path !== "/account/password" && path !== "/account/delete" && path !== "/account/recovery") { session.set(""); draw(); } throw e; }
};
const device = () => { let id = store.get("de_device"); if (!id) { id = "web-" + [...crypto.getRandomValues(new Uint8Array(12))].map((b) => b.toString(16).padStart(2, "0")).join(""); store.set("de_device", id); } return id; };
const view = () => $("#view");
const TOPICS = [["account", "Konto", "Account"], ["purchase", "Kauf", "Purchase"], ["bug", "Fehler im Spiel", "Bug in the game"], ["idea", "Idee", "Idea"], ["other", "Etwas anderes", "Something else"]];
const STATE = { open: ["wartet auf Antwort", "waiting for an answer"], answered: ["beantwortet", "answered"], closed: ["geschlossen", "closed"] };
let mode = location.hash === "#neu" ? "register" : "login";
let tab = location.hash === "#hilfe" ? "help" : "home";
let appCode = new URLSearchParams(location.search).get("code") || "";
let notice = "";

function input(label, name, attrs = {}) { return h("label", {}, label, h(attrs.rows ? "textarea" : "input", { name, ...attrs })); }
// A form with one button; shows errors in place and blocks double clicks.
function form(button, fields, submit, kind = "sky") {
  const msg = h("p", { class: "msg", role: "alert" }), send = h("button", { class: "btn " + kind, type: "submit" }, button);
  return h("form", { onsubmit: async (e) => {
    e.preventDefault();
    msg.textContent = ""; msg.className = "msg"; send.disabled = true;
    try { const text = await submit(Object.fromEntries(new FormData(e.target)), e.target); if (text) { msg.textContent = text; msg.classList.add("ok"); } }
    catch (error) { msg.textContent = error.message; }
    send.disabled = false;
  } }, fields, send, msg);
}
function showRecovery(code, next) {
  view().inert = false;
  view().replaceChildren(h("div", { class: "narrow panel" }, h("h1", {}, say("Wichtig: dein Wiederherstellungscode", "Important: your recovery code")),
    h("p", {}, say("Wir fragen dich nicht nach einer E-Mail-Adresse. Wenn du dein Passwort vergisst, kommst du nur mit diesem Code wieder in dein Konto. Schreib ihn auf oder mach einen Screenshot.", "We do not ask for an e-mail address. If you forget your password, this code is the only way back into your account. Write it down or take a screenshot.")),
    h("p", { class: "code" }, code), h("button", { class: "btn go", type: "button", onclick: next }, say("Ich habe ihn gesichert", "I have saved it"))));
}
function entered(result, keep) {
  session.set(result.token, keep);
  history.replaceState(null, "", "/konto" + (appCode ? "?code=" + encodeURIComponent(appCode) : ""));
  if (result.recovery_code) showRecovery(result.recovery_code, draw); else draw();
}

function signedOut(info) {
  const keep = h("label", { class: "check" }, h("input", { type: "checkbox", name: "keep" }), say("Angemeldet bleiben (nur auf deinem eigenen Gerät)", "Stay signed in (only on your own device)"));
  const name = () => input(say("Spielername", "Player name"), "name", { required: true, minlength: 3, maxlength: 20, pattern: "[A-Za-z0-9_]{3,20}", autocomplete: "username" });
  const forms = {
    login: () => [form(say("Anmelden", "Sign in"), [name(), input(say("Passwort", "Password"), "password", { type: "password", required: true, minlength: 10, maxlength: 128, autocomplete: "current-password" }), keep],
      async (v) => entered(await call("/login", { name: v.name, password: v.password, remember: !!v.keep }), !!v.keep)), h("p", {}, h("a", { href: "#", onclick: (e) => { e.preventDefault(); mode = "recover"; draw(); } }, say("Passwort vergessen?", "Forgot your password?")))],
    register: () => [form(say("Konto erstellen", "Create account"), [name(), h("p", { class: "soft" }, say("3–20 Buchstaben, Zahlen oder _. Andere Spieler sehen diesen Namen: Nimm nicht deinen echten.", "3–20 letters, numbers or _. Other players see this name: do not use your real one.")),
      input(say("Passwort (mindestens 10 Zeichen)", "Password (at least 10 characters)"), "password", { type: "password", required: true, minlength: 10, maxlength: 128, autocomplete: "new-password" }),
      h("label", { class: "check" }, h("input", { type: "checkbox", required: true }), h("span", {}, say("Ich bin mindestens 16 oder meine Eltern sind einverstanden, und ich halte mich an die ", "I am at least 16 or my parents agree, and I follow the "), h("a", { href: "/regeln", target: "_blank" }, say("Spielregeln für alle", "community rules")), ".")), keep],
      async (v) => entered(await call("/register", { name: v.name, password: v.password, remember: !!v.keep }), !!v.keep), "go"), h("p", { class: "soft" }, h("a", { href: "/datenschutz" }, say("Was wir speichern", "What we store")))],
    recover: () => [h("p", {}, say("Gib deinen Wiederherstellungscode ein. Hast du ihn nicht mehr, schreib dem Support.", "Enter your recovery code. If you no longer have it, contact support.")),
      form(say("Neues Passwort setzen", "Set new password"), [name(), input(say("Wiederherstellungscode", "Recovery code"), "code", { required: true, autocomplete: "off" }), input(say("Neues Passwort (mindestens 10 Zeichen)", "New password (at least 10 characters)"), "new", { type: "password", required: true, minlength: 10, maxlength: 128, autocomplete: "new-password" })],
        async (v) => entered(await call("/recover", { name: v.name, code: v.code, new: v.new }), false))],
  };
  const tabs = [["login", "Anmelden", "Sign in"], ["register", "Konto erstellen", "Create account"], ["recover", "Passwort vergessen", "Forgot password"]];
  return h("div", { class: "narrow" }, h("h1", {}, say("Dein Konto", "Your account")),
    appCode ? h("p", { class: "notice" }, say("Melde dich an, um dein Spiel zu verbinden.", "Sign in to connect your game.")) : null,
    info.offline ? h("p", { class: "notice" }, say("Konten gibt es mit der Online-Version, die kurz nach der Offline-Version kommt. Du kannst jetzt schon ohne Konto spielen.", "Accounts arrive with the online version, shortly after the offline version. You can already play without an account.")) : [
      h("div", { class: "tabs", role: "tablist" }, tabs.map(([id, de, en]) => h("button", { class: "tab", type: "button", role: "tab", "aria-selected": String(id === mode), onclick: () => { mode = id; draw(); } }, say(de, en)))),
      h("div", { class: "panel", id: "sign-in" }, forms[mode]()), info.google_client_id && mode !== "recover" ? googleBox(info.google_client_id) : null]);
}
// Google's script is loaded only after a click, so nothing is sent to Google before that.
function googleBox(clientId, link) {
  const box = h("div", { class: "panel" }), msg = h("p", { class: "msg", role: "alert" }), target = h("div", {});
  const done = async ({ credential }) => {
    msg.textContent = "";
    try {
      if (link) { await api("/account/google/link", { credential }); notice = say("Google-Konto verbunden.", "Google account linked."); return draw(); }
      entered(await call("/auth/google", { credential, remember: false }), false);
    } catch (e) {
      if (!(e.data && e.data.name_required)) { msg.textContent = e.message; return; }
      box.replaceChildren(h("h3", {}, say("Wähle deinen Spielernamen", "Choose your player name")), form(say("Konto erstellen", "Create account"), [input(say("Spielername", "Player name"), "name", { required: true, pattern: "[A-Za-z0-9_]{3,20}", maxlength: 20 }),
        h("label", { class: "check" }, h("input", { type: "checkbox", required: true }), h("span", {}, say("Ich bin mindestens 16 oder meine Eltern sind einverstanden, und ich halte mich an die ", "I am at least 16 or my parents agree, and I follow the "), h("a", { href: "/regeln", target: "_blank" }, say("Spielregeln für alle", "community rules")), "."))],
        async (v) => entered(await call("/auth/google", { credential, name: v.name }), false), "go"));
    }
  };
  const start = h("button", { class: "btn", type: "button", onclick: () => {
    start.disabled = true;
    document.head.append(h("script", { src: "https://accounts.google.com/gsi/client", onerror: () => { msg.textContent = say("Google ist nicht erreichbar.", "Google cannot be reached."); start.disabled = false; }, onload: () => {
      google.accounts.id.initialize({ client_id: clientId, callback: done }); google.accounts.id.renderButton(target, { theme: "filled_blue", size: "large", locale: lang }); start.remove();
    } }));
  } }, link ? say("Google-Konto verbinden", "Link Google account") : say("Mit Google anmelden", "Sign in with Google"));
  box.append(start, target, h("p", { class: "soft" }, say("Beim Klick wird eine Verbindung zu Google aufgebaut. Wir speichern nur eine Kontonummer von Google, weder Name noch E-Mail.", "Clicking connects to Google. We store only an account number from Google, neither name nor e-mail.")), msg);
  return box;
}

const pictures = (ids, looks) => h("div", { class: "thumbs" }, ids.filter(hasPicture).map((id) => h("img", { src: `/img/looks/${id}.webp`, alt: looks[id] ? looks[id][lang] : id, title: looks[id] ? looks[id][lang] : id, width: 54, height: 54 })));
const TABS = {
  async home(me, info) {
    const gifts = (await api("/inbox")).gifts;
    const looks = info.looks || {};
    const claim = async (g, button) => { button.disabled = true; try { await api("/inbox/claim", { id: g.id, device: device() }); notice = g.items.length ? say("Abgeholt. Der Look ist im Spiel bereit.", "Collected. The look is ready in the game.") : say("Gelesen.", "Read."); draw(); } catch (e) { notice = e.message; draw(); } };
    const inGame = (g) => g.coins || g.crystals || g.scrap;
    return [
      h("div", { class: "two" },
        h("div", { class: "panel" }, h("h3", {}, say("Spielstand", "Progress")), me.save ? h("p", {}, say("Gesichert am ", "Saved on ") + when(me.save.saved) + (me.save.device ? ` (${me.save.device})` : "")) : h("p", { class: "soft" }, say("Noch nichts gesichert. Im Spiel: ONLINE, Konto, „In Cloud speichern“.", "Nothing saved yet. In the game: ONLINE, account, “Save to cloud”."))),
        h("div", { class: "panel" }, h("h3", {}, say("Code einlösen", "Redeem a code")), form(say("Einlösen", "Redeem"), [input(say("Gutscheincode", "Voucher code"), "code", { required: true, maxlength: 40, autocomplete: "off" })],
          async (v, el) => { const r = await api("/voucher/redeem", { code: v.code }); el.reset(); notice = say(`„${r.title}“ liegt in deinem Postfach.`, `“${r.title}” is in your inbox.`); draw(); }, "go")),
        h("div", { class: "panel" }, h("h3", {}, say("Spiel verbinden", "Connect the game")), h("p", { class: "soft" }, say("Tippe im Spiel auf „Mit Webseite anmelden“ und gib den Code hier ein.", "In the game tap “Sign in with website” and enter the code here.")),
          form(say("Verbinden", "Connect"), [input(say("Code aus dem Spiel", "Code from the game"), "code", { required: true, maxlength: 12, value: appCode, autocomplete: "off" })],
            async (v) => { await api("/auth/device/approve", { code: v.code }); appCode = ""; history.replaceState(null, "", "/konto"); return say("Verbunden. Dein Spiel meldet sich gleich an.", "Connected. Your game will sign in shortly."); }))),
      h("h2", { id: "post" }, say("Postfach", "Inbox")),
      gifts.length ? h("ul", { class: "list" }, gifts.map((g) => h("li", {}, h("h3", {}, pick(g, "title")), pick(g, "text") ? h("p", {}, pick(g, "text")) : null, pictures(g.items, looks), amounts(g) ? h("p", {}, amounts(g)) : null,
        // Coins live in the game's save, so gifts with coins are collected there.
        inGame(g) ? h("p", { class: "soft" }, say("Hol dir das im Spiel unter ONLINE, Post ab.", "Collect this in the game under ONLINE, inbox.")) : h("button", { class: "btn sky", type: "button", onclick: (e) => claim(g, e.target) }, g.items.length ? say("Abholen", "Collect") : say("Gelesen", "Mark as read"))))) : h("p", { class: "soft" }, say("Hier landen Geschenke und Nachrichten. Gerade ist nichts da.", "Gifts and messages arrive here. Nothing right now.")),
    ];
  },
  async looks(me, info) {
    const looks = info.looks || {};
    return [h("h2", {}, say("Meine Looks", "My looks")), me.owned.length ? h("div", { class: "looks" }, me.owned.map((id) => h("figure", {}, hasPicture(id) ? h("img", { src: `/img/looks/${id}.webp`, alt: "", width: 92, height: 92 }) : null, looks[id] ? looks[id][lang] : id))) : h("p", { class: "soft" }, say("Hier stehen Looks aus Käufen, Codes und Geschenken. Erspielte Looks siehst du im Spiel.", "Looks from purchases, codes and gifts appear here. Looks you earned by playing are shown in the game.")),
      h("h2", {}, say("Käufe", "Purchases")), me.orders.length ? h("ul", { class: "list" }, me.orders.map((o) => h("li", {}, h("strong", {}, o.title || o.product), ` · ${o.currency === "EUR" ? money(o.price_cents) : o.currency === "FREE" ? say("gratis", "free") : number(o.price_cents) + " " + (o.currency === "COINS" ? say("Münzen", "coins") : say("Kristalle", "crystals"))} · ${when(o.created)}`, o.provider === "test" ? say(" · Testkauf ohne echtes Geld", " · test purchase, no real money") : "", o.status === "refunded" ? say(" · erstattet", " · refunded") : ""))) : h("p", { class: "soft" }, say("Noch keine Käufe.", "No purchases yet."))];
  },
  async help() {
    const { tickets } = await api("/support");
    for (const t of tickets.filter((x) => x.unread)) api("/support/seen", { id: t.id }).catch(() => {});
    return [
      h("div", { class: "panel" }, h("h2", {}, say("Schreib uns", "Write to us")), form(say("Absenden", "Send"), [h("label", {}, say("Worum geht es?", "What is it about?"), h("select", { name: "topic" }, TOPICS.map(([v, de, en]) => h("option", { value: v }, say(de, en))))),
        input(say("Betreff", "Subject"), "subject", { required: true, minlength: 3, maxlength: 80 }), input(say("Deine Nachricht", "Your message"), "text", { rows: 5, required: true, minlength: 5, maxlength: 2000 })],
        async (v) => { await api("/support/new", v); notice = say("Gesendet. Die Antwort erscheint hier.", "Sent. The answer will appear here."); draw(); })),
      h("h2", {}, say("Deine Anfragen", "Your requests")),
      tickets.length ? tickets.map((t) => h("details", { class: "panel", open: t.unread }, h("summary", {}, t.subject + " · " + say(...STATE[t.status]), t.unread ? h("span", { class: "count" }, say("neu", "new")) : null),
        t.messages.map((m) => h("div", { class: "bubble " + m.author }, h("small", {}, (m.author === "support" ? "Support" : say("Du", "You")) + " · " + when(m.at)), m.text)),
        form(say("Antworten", "Reply"), [input(say("Antwort", "Reply"), "text", { rows: 3, required: true, minlength: 2, maxlength: 2000 })], async (v) => { await api("/support/reply", { id: t.id, text: v.text }); draw(); }),
        t.status !== "closed" ? h("button", { class: "btn", type: "button", onclick: async () => { await api("/support/close", { id: t.id }); draw(); } }, say("Erledigt, schließen", "Solved, close")) : null)) : h("p", { class: "soft" }, say("Noch keine Anfragen.", "No requests yet.")),
    ];
  },
  async settings(me, info) {
    const proof = (label) => (me.has_password ? input(label, "password", { type: "password", required: true, autocomplete: "current-password" }) : input(say("Zur Bestätigung: dein Spielername", "To confirm: your player name"), "confirm", { required: true, autocomplete: "off" }));
    return [h("div", { class: "two" },
      h("div", { class: "panel" }, h("h3", {}, me.has_password ? say("Passwort ändern", "Change password") : say("Passwort festlegen", "Set a password")), form(say("Speichern", "Save"), [me.has_password ? input(say("Aktuelles Passwort", "Current password"), "old", { type: "password", required: true, autocomplete: "current-password" }) : input(say("Zur Bestätigung: dein Spielername", "To confirm: your player name"), "confirm", { required: true }), input(say("Neues Passwort (mindestens 10 Zeichen)", "New password (at least 10 characters)"), "new", { type: "password", required: true, minlength: 10, maxlength: 128, autocomplete: "new-password" })],
        async (v, el) => { await api("/account/password", v); el.reset(); return say("Gespeichert. Andere Geräte wurden abgemeldet.", "Saved. Other devices were signed out."); })),
      h("div", { class: "panel" }, h("h3", {}, say("Wiederherstellungscode", "Recovery code")), h("p", { class: "soft" }, me.has_recovery ? say("Du hast einen Code. Ein neuer macht den alten ungültig.", "You have a code. A new one replaces the old one.") : say("Du hast noch keinen Code.", "You do not have a code yet.")), form(say("Neuen Code anzeigen", "Show a new code"), [proof(say("Passwort", "Password"))], async (v) => showRecovery((await api("/account/recovery", v)).recovery_code, draw))),
      info.google_client_id ? h("div", { class: "panel" }, h("h3", {}, "Google"), me.google ? form(say("Verbindung trennen", "Unlink"), [h("p", {}, say("Dein Google-Konto ist verbunden.", "Your Google account is linked."))], async () => { await api("/account/google/unlink", {}); draw(); }) : googleBox(info.google_client_id, true)) : null,
      h("div", { class: "panel" }, h("h3", {}, say("Deine Daten", "Your data")), h("p", { class: "soft" }, say("Alles, was wir über dein Konto gespeichert haben, als Datei.", "Everything we store about your account, as a file.")), h("button", { class: "btn", type: "button", onclick: async () => {
        const url = URL.createObjectURL(new Blob([JSON.stringify(await api("/account/export"), null, 2)], { type: "application/json" })); h("a", { href: url, download: "destroy-everything-daten.json" }).click(); setTimeout(() => URL.revokeObjectURL(url), 1000);
      } }, say("Daten herunterladen", "Download data"))),
      h("div", { class: "panel" }, h("h3", {}, say("Konto löschen", "Delete account")), h("p", { class: "soft" }, say("Name, Passwort, Online-Spielstände, Käufe, Freunde und Nachrichten werden entfernt. Das lässt sich nicht rückgängig machen. Der Spielstand auf deinem Gerät bleibt.", "Name, password, online progress, purchases, friends and messages are removed. This cannot be undone. Progress on your device stays.")),
        form(say("Konto endgültig löschen", "Delete account for good"), [proof(say("Passwort", "Password")), h("label", { class: "check" }, h("input", { type: "checkbox", required: true }), say("Ja, alles löschen", "Yes, delete everything"))], async (v) => { await api("/account/delete", v); session.set(""); notice = say("Dein Konto wurde gelöscht.", "Your account has been deleted."); draw(); }, "warn")))];
  },
};
let drawing = 0;
async function draw() {
  const mine = ++drawing;
  // What is on the page now is about to be replaced: nobody should type into it any more.
  view().inert = true;
  const info = await siteInfo;
  // The newest drawing shows the page, and only that one uses up the notice.
  const show = (...parts) => {
    const note = notice ? h("p", { class: "notice", role: "status" }, notice) : null;
    notice = "";
    view().replaceChildren(...[note, ...parts].flat(Infinity).filter(Boolean));
    view().inert = false;
  };
  if (!session.token || info.offline) { if (mine === drawing) show(signedOut(info)); return; }
  try {
    const me = await api("/account");
    const body = await TABS[tab](me, info);
    if (mine !== drawing) return;
    const tabs = [["home", "Übersicht", "Overview", me.inbox], ["looks", "Looks und Käufe", "Looks and purchases"], ["help", "Hilfe", "Help", me.answers], ["settings", "Einstellungen", "Settings"]];
    show(h("div", { class: "row hello" }, h("h1", {}, say("Hallo, ", "Hello, ") + me.name), h("button", { class: "btn", type: "button", onclick: async () => { try { await api("/logout", {}); } catch (e) { /* signed out anyway */ } session.set(""); draw(); } }, say("Abmelden", "Sign out"))),
      h("div", { class: "tabs", role: "tablist" }, tabs.map(([id, de, en, count]) => h("button", { class: "tab", type: "button", role: "tab", "aria-selected": String(id === tab), onclick: () => { tab = id; draw(); } }, say(de, en), count ? h("span", { class: "count" }, count) : null))), body);
  } catch (e) {
    if (mine === drawing && session.token) show(h("p", { class: "msg" }, e.message));
  }
}
document.addEventListener("language", draw);
window.addEventListener("hashchange", () => { if (location.hash === "#neu") mode = "register"; if (location.hash === "#hilfe") tab = "help"; draw(); });
