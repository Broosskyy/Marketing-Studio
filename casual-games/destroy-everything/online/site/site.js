"use strict";
// Shared by all pages: language, small DOM helper, server calls. No tracking, no cookies: only the
// language choice and (after signing in) the session are kept in this browser.
const $ = (sel) => document.querySelector(sel);
function h(tag, attrs, ...children) {
  const el = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs || {})) {
    if (value === false || value === null || value === undefined) continue;
    if (key.startsWith("on")) el.addEventListener(key.slice(2), value);
    else if (key === "class") el.className = value;
    else el.setAttribute(key, value === true ? "" : value);
  }
  for (const child of children.flat(Infinity)) if (child !== null && child !== undefined && child !== false) el.append(child instanceof Node ? child : document.createTextNode(String(child)));
  return el;
}
const store = { get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }, set(k, v) { try { v === null ? localStorage.removeItem(k) : localStorage.setItem(k, v); } catch (e) { /* private mode */ } } };
let lang = store.get("de_lang") || ((navigator.language || "de").toLowerCase().startsWith("de") ? "de" : "en");
const say = (de, en) => (lang === "de" ? de : en);
const pick = (o, name) => (o ? o[name + "_" + lang] || o[name + "_de"] || "" : "");
// The pages are written in German; English texts sit next to them in data-en.
function applyLanguage() {
  document.documentElement.lang = lang;
  for (const el of document.querySelectorAll("[data-en]")) {
    if (el.dataset.de === undefined) el.dataset.de = el.textContent;
    el.textContent = lang === "de" ? el.dataset.de : el.dataset.en;
  }
  for (const el of document.querySelectorAll("[data-img]")) el.src = `/img/shots/${lang}_${el.dataset.img}.webp`;
  $("#lang").textContent = lang === "de" ? "English" : "Deutsch";
  document.dispatchEvent(new Event("language"));
}
async function call(path, body, token) {
  const options = { method: body === undefined ? "GET" : "POST", headers: {} };
  if (token) options.headers.Authorization = "Bearer " + token;
  if (body !== undefined) { options.headers["Content-Type"] = "application/json"; options.body = JSON.stringify(body); }
  let res;
  try { res = await fetch(path, options); } catch (e) { throw Object.assign(new Error(say("Keine Verbindung zum Server.", "No connection to the server.")), { status: 0 }); }
  const data = await res.json().catch(() => null);
  if (!data) throw Object.assign(new Error("HTTP " + res.status), { status: res.status });
  if (!res.ok) throw Object.assign(new Error(errorText(data.error || "HTTP " + res.status)), { status: res.status, data });
  return data;
}
const ERRORS_DE = {
  "Invalid credentials": "Name oder Passwort stimmt nicht.", "Name unavailable": "Diesen Namen gibt es schon.", "Sign in required": "Bitte melde dich an.",
  "Name: 3-20 letters/numbers/underscore; password: 10-128 characters": "Name: 3–20 Buchstaben, Zahlen oder _. Passwort: mindestens 10 Zeichen.", "Password: 10-128 characters": "Das Passwort braucht mindestens 10 Zeichen.",
  "Account suspended": "Dieses Konto ist gesperrt.", "Name or recovery code is wrong": "Name oder Wiederherstellungscode stimmt nicht.", "Code not found": "Diesen Code gibt es nicht.", "Invalid code": "Das ist kein gültiger Code.",
  "This code has expired": "Dieser Code ist abgelaufen.", "You already used this code": "Diesen Code hast du schon benutzt.", "This code has been used up": "Dieser Code wurde schon zu oft benutzt.",
  "Code not found or expired": "Code nicht gefunden oder abgelaufen. Lass dir im Spiel einen neuen anzeigen.", "Too many messages, please wait an hour": "Zu viele Nachrichten. Bitte warte eine Stunde.", "Too many open requests": "Du hast schon 5 offene Anfragen.",
  "Type your player name to confirm": "Bitte tippe zur Bestätigung deinen Spielernamen ein.", "This Google account is already linked": "Dieses Google-Konto ist schon verbunden.", "Set a password first": "Lege zuerst ein Passwort fest.",
  "Already collected on another device": "Schon auf einem anderen Gerät abgeholt.", "Maintenance, please try again later": "Wartung: Bitte versuche es später noch einmal.", "Google sign-in could not be verified": "Die Google-Anmeldung hat nicht geklappt.",
};
function errorText(message) {
  const wait = /^Too many attempts, try again in (\d+)/.exec(message);
  if (wait) return say(`Zu viele Versuche. Bitte warte ${Math.ceil(wait[1] / 60)} Minuten.`, `Too many attempts. Please wait ${Math.ceil(wait[1] / 60)} minutes.`);
  return lang === "de" ? ERRORS_DE[message] || message : message;
}
const number = (n) => Number(n).toLocaleString(lang === "de" ? "de-DE" : "en-GB");
const money = (cents) => (cents / 100).toLocaleString(lang === "de" ? "de-DE" : "en-GB", { style: "currency", currency: "EUR" });
const when = (ts) => new Date(ts * 1000).toLocaleString(lang === "de" ? "de-DE" : "en-GB", { dateStyle: "medium", timeStyle: "short" });
const amounts = (x) => [[x.coins, say("Münzen", "coins")], [x.crystals, say("Kristalle", "crystals")], [x.scrap, say("Schrott", "scrap")]].filter(([n]) => n).map(([n, t]) => `${number(n)} ${t}`).join(" · ");
const hasPicture = (id) => /^(mech|blast|beam|aura)_/.test(id);
const siteInfo = call("/site").catch((e) => ({ offline: true, reason: e.message }));

document.addEventListener("DOMContentLoaded", () => {
  $("#lang").addEventListener("click", () => { lang = lang === "de" ? "en" : "de"; store.set("de_lang", lang); applyLanguage(); });
  applyLanguage();
  siteInfo.then((info) => {
    for (const el of document.querySelectorAll("[data-mail]")) { el.hidden = !info.support_email; if (info.support_email) { el.href = "mailto:" + info.support_email; el.textContent = info.support_email; } }
  });
});
