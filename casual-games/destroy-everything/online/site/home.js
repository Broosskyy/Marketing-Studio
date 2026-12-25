"use strict";
// The playable scene: five things to smash, the mech grows with each one, then the boss walks in.
const JUNK = [["tire", 27, .4, 1], ["hazard_barrel", 41, .5, 2], ["crate", 54, .62, 2], ["dumpster", 67, .78, 3], ["soda", 81, 1, 4]];
function setScene() {
  const scene = $("#scene"), mech = $("#mech"), note = $("#scene-note");
  scene.querySelectorAll("button, .blast").forEach((el) => el.remove());
  scene.classList.remove("done"); mech.style.setProperty("--grow", ".32"); mech.src = "/img/scene/player_mk1.webp";
  let eaten = 0;
  JUNK.forEach(([name, left], i) => {
    const thing = h("button", { type: "button", "aria-label": say("Zerstören", "Smash") + " " + (i + 1) }, h("img", { src: `/img/scene/${name}.webp`, alt: "", width: 170, height: 170 }));
    thing.style.left = left + "%";
    thing.addEventListener("click", () => {
      const [, , grow, stage] = JUNK[eaten++];
      const blast = h("img", { class: "blast", src: "/img/scene/blast.webp", alt: "" });
      blast.style.left = left + 4 + "%"; scene.append(blast); setTimeout(() => blast.remove(), 550);
      thing.disabled = true; scene.classList.remove("shake"); void scene.offsetWidth; scene.classList.add("shake");
      mech.style.setProperty("--grow", grow); mech.src = `/img/scene/player_mk${stage}.webp`;
      if (eaten < JUNK.length) { note.textContent = say(`Noch ${JUNK.length - eaten}. Du wirst größer.`, `${JUNK.length - eaten} to go. You are growing.`); return; }
      setTimeout(() => { scene.classList.add("done"); note.replaceChildren(say("Jetzt bist du groß genug für den Boss. ", "Now you are big enough for the boss. "), h("a", { href: $("#play").href }, say("Im Spiel geht es weiter", "Continue in the game"))); }, 350);
    });
    scene.append(thing);
  });
}

const KINDS = [["mech", "Mechs", "Mechs"], ["blast", "Explosionen", "Explosions"], ["beam", "Laser", "Lasers"], ["aura", "Auren", "Auras"]];
let kind = "mech";
function showLooks(looks) {
  $("#look-tabs").replaceChildren(...KINDS.map(([id, de, en]) => h("button", { class: "tab", type: "button", role: "tab", "aria-selected": String(id === kind), onclick: () => { kind = id; showLooks(looks); } }, say(de, en))));
  $("#look-grid").replaceChildren(...Object.entries(looks).filter(([, x]) => x.kind === kind).map(([id, x]) => h("figure", {}, h("img", { src: `/img/looks/${id}.webp`, alt: "", width: 92, height: 92, loading: "lazy" }), x[lang])));
}
function link(id, url, ready, later) {
  const el = $(id);
  el.textContent = url ? ready : later;
  el.classList.toggle("go", !!url && id === "#get-web"); el.classList.toggle("sky", !!url && id !== "#get-web");
  if (url) { el.href = url; el.removeAttribute("aria-disabled"); el.rel = "noopener"; } else { el.removeAttribute("href"); el.setAttribute("aria-disabled", "true"); }
}
function showInfo(info) {
  const d = info.downloads || {};
  link("#get-web", d.web, say("Jetzt spielen", "Play now"), say("Kommt bald", "Coming soon"));
  link("#get-play", d.play, "Google Play", say("Google Play: kommt bald", "Google Play: coming soon"));
  link("#get-apk", d.apk, say("APK laden", "Download APK"), "APK"); $("#get-apk").hidden = !d.apk;
  link("#get-ios", d.ios || d.web, d.ios ? "App Store" : say("In Safari spielen", "Play in Safari"), say("Kommt bald", "Coming soon"));
  if (d.web) $("#play").href = d.web;
  $("#version").textContent = info.version ? say("Aktuelle Version: ", "Current version: ") + info.version : "";
  const live = [];
  const news = info.news && (info.news[lang] || info.news.de);
  if (news) live.push(h("p", { class: "notice" }, news));
  for (const e of info.events || []) live.push(h("p", { class: "notice" }, h("strong", {}, pick(e, "title")), " · ", e.running ? say("läuft bis ", "until ") + when(e.ends) : say("ab ", "from ") + when(e.starts), e.coin_bonus ? ` · +${e.coin_bonus} % ${say("Münzen", "coins")}` : "", pick(e, "text") ? h("br") : null, pick(e, "text")));
  $("#live").hidden = !live.length; $("#live").replaceChildren(...live); $("#live").style.paddingTop = live.length ? "24px" : "";
  for (const board of ["score_week", "endless_day"]) {
    const rows = (info.tops && info.tops[board]) || [];
    $("#top-" + board).replaceChildren(...(rows.length ? rows.map((r, i) => h("li", {}, h("b", {}, i + 1), h("span", {}, r.name), h("span", {}, number(r.value)))) : [h("li", { class: "soft" }, say("Noch keine Einträge. Der erste Platz ist frei.", "No entries yet. First place is open."))]));
  }
  if (info.looks) showLooks(info.looks);
  $("#looks").hidden = !info.looks;
  const offers = info.products || [];
  $("#offers").hidden = !offers.length;
  $("#offer-grid").replaceChildren(...offers.map((p) => h("div", { class: "panel offer" }, h("div", { class: "row" }, p.items.filter(hasPicture).map((id) => h("img", { src: `/img/looks/${id}.webp`, alt: info.looks[id][lang], width: 74, height: 74, loading: "lazy" }))),
    h("h3", {}, pick(p, "title")), pick(p, "text") ? h("p", { class: "soft" }, pick(p, "text")) : null, amounts(p) ? h("p", {}, amounts(p)) : null,
    p.ends ? h("p", { class: "soft" }, say("bis ", "until ") + when(p.ends)) : null,
    p.was ? h("s", { class: "soft" }, p.pay === "eur" ? money(p.was) : number(p.was)) : null, h("span", { class: "price" }, p.pay === "eur" ? money(p.price) : p.pay === "free" ? say("gratis", "free") : `${number(p.price)} ${p.pay === "coins" ? say("Münzen", "coins") : say("Kristalle", "crystals")}`))));
}
document.addEventListener("language", () => { setScene(); siteInfo.then(showInfo); });
