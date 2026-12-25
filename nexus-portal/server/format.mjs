// Numbers, sizes and times the German way.
const zone = 'Europe/Berlin';
const day = new Intl.DateTimeFormat('de-DE', { timeZone: zone, day: 'numeric', month: 'long', year: 'numeric' });
const shortDay = new Intl.DateTimeFormat('de-DE', { timeZone: zone, day: '2-digit', month: '2-digit', year: 'numeric' });
const clock = new Intl.DateTimeFormat('de-DE', { timeZone: zone, hour: '2-digit', minute: '2-digit' });
const full = new Intl.NumberFormat('de-DE', { maximumFractionDigits: 2 });
const one = new Intl.NumberFormat('de-DE', { maximumFractionDigits: 1 });

const valid = (t) => t && Number.isFinite(Date.parse(t));
export const date = (t) => (valid(t) ? day.format(new Date(t)) : 'ohne Datum');
export const dateShort = (t) => (valid(t) ? shortDay.format(new Date(t)) : 'ohne Datum');
export const time = (t) => (valid(t) ? `${day.format(new Date(t))}, ${clock.format(new Date(t))} Uhr` : 'ohne Zeit');

export function ago(t, now = Date.now()) {
  if (!valid(t)) return 'noch nie';
  const minutes = Math.round((now - Date.parse(t)) / 60_000);
  if (minutes < 2) return 'gerade eben';
  if (minutes < 60) return `vor ${minutes} Minuten`;
  const hours = Math.round(minutes / 60);
  if (hours < 24) return hours === 1 ? 'vor einer Stunde' : `vor ${hours} Stunden`;
  const days = Math.round(hours / 24);
  if (days < 14) return days === 1 ? 'gestern' : `vor ${days} Tagen`;
  return `am ${date(t)}`;
}

export const number = (n) => (Number.isFinite(n) ? full.format(n) : String(n ?? ''));

export function bytes(n) {
  if (!Number.isFinite(n)) return 'unbekannt';
  if (n < 1000) return `${n} Byte`;
  if (n < 1e6) return `${one.format(n / 1e3)} KB`;
  if (n < 1e9) return `${one.format(n / 1e6)} MB`;
  return `${full.format(n / 1e9)} GB`;
}

export function seconds(n) {
  if (!Number.isFinite(n)) return '';
  const s = Math.round(n);
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
}

export function meters(n) {
  if (!Number.isFinite(n)) return '';
  return n < 1 ? `${number(Math.round(n * 100))} cm` : `${number(n)} m`;
}

export const count = (n, one1, many) => `${number(n)} ${n === 1 ? one1 : many}`;

// 0.2.10 after 0.2.9; versions without numbers come first.
export function compareVersions(a, b) {
  return String(a ?? '').localeCompare(String(b ?? ''), 'de', { numeric: true });
}
