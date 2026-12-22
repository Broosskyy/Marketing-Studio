"use strict";
const RULES = {
  de: ["Spielregeln für alle", `Destroy Everything soll Spaß machen, für alle. Deshalb gilt online:

• Sei fair. Keine Beleidigungen, keine Drohungen, kein Mobbing, nichts Rassistisches, Sexuelles oder Gewaltverherrlichendes, weder in Namen noch auf der Gilden-Pinnwand.
• Gib nichts Privates preis: keine Adressen, Telefonnummern oder Passwörter, auch nicht deine eigenen.
• Keine Werbung, keine Links, kein Handel mit Konten oder Codes.
• Nicht schummeln. Wer Ergebnisse fälscht, fliegt aus den Bestenlisten.

Was du tun kannst: Du kannst Spieler, Gilden und Beiträge melden und Spieler blockieren. Blockierte Spieler können dir keine Anfragen schicken und werden nicht mit dir zusammengelost.

Was wir tun: Wir prüfen Meldungen, entfernen Beiträge, ändern Namen und sperren Konten bei schweren oder wiederholten Verstößen. Wenn du eine Sperre für falsch hältst, schreib uns.

Alter: Für ein Konto musst du mindestens 16 Jahre alt sein, oder deine Eltern sind einverstanden. Ohne Konto kannst du offline spielen.`],
  en: ["Community rules", `Destroy Everything should be fun for everyone. Online, these rules apply:

• Be fair. No insults, threats or bullying, nothing racist, sexual or glorifying violence, neither in names nor on the guild board.
• Keep private things private: no addresses, phone numbers or passwords, not even your own.
• No advertising, no links, no trading of accounts or codes.
• No cheating. Faked results are removed from the rankings.

What you can do: report players, guilds and posts, and block players. Blocked players cannot send you requests and are never matched with you.

What we do: we check reports, remove posts, change names and suspend accounts for serious or repeated violations. If you think a suspension is wrong, write to us.

Age: you must be at least 16 to have an account, or your parents agree. Without an account you can play offline.`],
};
async function showText() {
  const page = location.pathname;
  const info = await siteInfo;
  let title, text;
  if (page === "/regeln") [title, text] = RULES[lang];
  else {
    title = page === "/impressum" ? say("Impressum", "Legal notice") : say("Datenschutz", "Privacy");
    text = info.legal ? (page === "/impressum" ? info.legal.imprint : info.legal.privacy) : "";
    if (!text) text = say("Diese Seite ist noch nicht ausgefüllt. Das Spiel ist noch nicht öffentlich gestartet.", "This page has not been filled in yet. The game has not launched publicly.");
  }
  document.title = title + " – Destroy Everything";
  $("#title").textContent = title;
  $("#text").replaceChildren(h("p", { class: "legal" }, text));
}
document.addEventListener("language", showText);
