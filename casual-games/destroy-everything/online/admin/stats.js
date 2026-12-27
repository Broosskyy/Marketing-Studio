"use strict";
// Statistics, state of the server and the export for the books. Helpers come from app.js.
const change = (now, before) => (before ? `${now >= before ? "+" : "−"}${fmtNum(Math.abs(Math.round((100 * (now - before)) / before)))} % zum Zeitraum davor` : "davor: 0");
const share = (part, all) => (all ? Math.round((100 * part) / all) + " %" : "–");
const fmtAge = (s) => (s < 7200 ? Math.round(s / 60) + " Min." : s < 172800 ? Math.round(s / 3600) + " Std." : Math.round(s / 86400) + " Tage");
// Spreadsheets run cells that start like a formula: those get an apostrophe in front.
const csvCell = (v) => { const s = String(v ?? ""); return '"' + (/^[=+\-@\t\r]/.test(s) ? "'" + s : s).replace(/"/g, '""') + '"'; };

Object.assign(RENDER, {
  async stats() {
    const days = state.statDays || 30;
    const s = await api("stats?days=" + days);
    const pick = h("div", { class: "row", role: "group", "aria-label": "Zeitraum" }, [7, 30, 90].map((d) => h("button", { type: "button", class: d === days ? "primary" : "", "aria-pressed": d === days ? "true" : "false", onclick: () => { state.statDays = d; go("stats"); } }, d + " Tage")));
    return [
      h("h1", {}, "Auswertung"),
      h("p", { class: "muted" }, "Umsatz sind die Preise der von Google bestätigten Käufe, vor Googles Anteil und Steuern. Testkäufe zählen nicht mit. Tage in UTC."),
      pick,
      h("div", { class: "grid tiles mt" },
        tile("Neue Spieler", fmtNum(s.now.new), change(s.now.new, s.before.new)),
        tile("Aktive Spieler", fmtNum(s.now.active), change(s.now.active, s.before.active)),
        tile("Umsatz", fmtMoney(s.now.income_cents), change(s.now.income_cents, s.before.income_cents)),
        tile("Käufe", fmtNum(s.now.orders), `${fmtNum(s.now.refunded)} erstattet`),
        tile("Käufer", fmtNum(s.now.buyers), share(s.now.buyers, s.now.active) + " der aktiven Spieler"),
        tile("Umsatz je aktivem Spieler", s.now.active ? fmtMoney(s.now.income_cents / s.now.active) : "–")),
      h("div", { class: "grid two mt" },
        barChart("Neue Spieler pro Tag", s.series_new, "neue Spieler"),
        barChart("Aktive Spieler pro Tag", s.series_active, "aktive Spieler", { note: "ein Spieler zählt an jedem Tag einmal" }),
        barChart("Umsatz pro Tag", s.series_income.map((d) => ({ ...d, value: d.value / 100 })), "€", { note: "Summe: " + fmtMoney(s.now.income_cents) })),
      h("h2", {}, "Wer kommt wieder?"),
      h("p", { class: "muted" }, "Anteil der neuen Spieler, die genau an diesem Tag nach der Anmeldung wieder gespielt haben. Gezählt werden nur Spieler, bei denen der Tag schon vorbei ist."),
      table(["Nach", "#Neue Spieler", "#Wieder da", "#Anteil"], s.returning.map((r) => ({ cells: [r.day === 1 ? "1 Tag" : r.day + " Tagen", fmtNum(r.players), fmtNum(r.returned), share(r.returned, r.players)] }))),
      h("h2", {}, "Was wird gekauft?"),
      table(["Paket", "#Käufe", "#Käufer", "#Summe"], s.products.map((p) => ({ cells: [p.title, fmtNum(p.count), fmtNum(p.buyers), price({ currency: p.currency, price_cents: p.total })] }))),
    ];
  },

  async system() {
    const s = await api("system");
    const names = { players: "Spieler", saves: "Cloud-Spielstände", orders: "Käufe", activity: "Aktive Tage", matches: "Matches", tickets: "Support-Anfragen", audit: "Protokoll" };
    return [
      h("h1", {}, "Server"),
      h("div", { class: "grid tiles" },
        tile("Läuft seit", fmtAge(s.uptime), s.host + " · Python " + s.python),
        tile("Datenbank", fmtBytes(s.database_bytes), `${s.database} · antwortet in ${s.database_ms.toLocaleString("de-DE")} ms`),
        tile("Letzte Sicherung", s.backup_seconds !== null ? "vor " + fmtAge(s.backup_seconds) : s.host === "Render" ? "macht Render" : "keine gefunden", s.host === "Render" ? "siehe Datenbank auf render.com" : "Dateien im Sicherungsordner"),
        tile("Gesperrte Anmeldungen", fmtNum(s.locked), "nach zu vielen Fehlversuchen"),
        tile("Live-Arenen", s.live ? fmtNum(s.live.arenas) : "–", s.live ? `Auslastung ${Math.round((100 * s.live.step_ms) / s.live.full_ms)} %` : "auf diesem Server nicht möglich"),
        tile("Google-Erstattungen", s.refunds_checked ? "vor " + fmtAge(Date.now() / 1000 - s.refunds_checked) : "noch nie", "zuletzt bei Google abgefragt")),
      h("div", { class: "row mt" }, h("button", { type: "button", onclick: () => go("system") }, "Neu laden")),
      h("h2", {}, "Einträge in der Datenbank"),
      table(["Bereich", "#Einträge"], Object.entries(s.rows).map(([k, n]) => ({ cells: [names[k] || k, fmtNum(n)] }))),
    ];
  },
});

function booksExport() {
  const month = h("input", { type: "month", "aria-label": "Monat", value: new Date().toISOString().slice(0, 7), required: true });
  return h("div", { class: "row" }, h("label", {}, "Export für die Buchhaltung", month), h("button", { type: "button", onclick: async () => {
    const d = await act(api("orders/export", { month: month.value }));
    if (!d) return;
    if (!d.orders.length) return toast("In diesem Monat gab es keine echten Käufe.");
    const day = (ts) => (ts ? new Date(ts * 1000).toISOString().slice(0, 10) : "");
    const euro = (cents) => (cents / 100).toFixed(2).replace(".", ",");
    const within = (ts) => ts >= d.from && ts < d.to;
    const lines = [];
    for (const o of d.orders) {
      const line = (kind, ts, cents) => lines.push([day(ts), kind, o.id, o.provider_ref, o.product, "Spieler " + o.player, o.currency, euro(cents)]);
      if (within(o.completed)) line("Kauf", o.completed, o.price_cents);
      if (o.status === "refunded" && within(o.refunded)) line("Erstattung", o.refunded, -o.price_cents);
    }
    lines.sort((a, b) => a[0].localeCompare(b[0]));
    // Amounts are numbers made here, so a leading minus stays a minus.
    const text = [["Datum", "Art", "Bestellung", "Google-Nummer", "Paket", "Kunde", "Währung", "Betrag"].map(csvCell).join(";"), ...lines.map((l) => l.slice(0, 7).map(csvCell).join(";") + ";" + l[7])].join("\r\n");
    downloadText(`kaeufe-${d.month}.csv`, text);
  } }, "Als Tabelle laden"));
}
