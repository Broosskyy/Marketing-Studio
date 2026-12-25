// h`…` escapes everything that is put in. Only what h itself made, or what raw() marks on purpose, goes in as it is.

class Safe {
  constructor(text) { this.text = text; }
  toString() { return this.text; }
}

const MAP = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
export const escape = (value) => String(value).replace(/[&<>"']/g, (c) => MAP[c]);
export const raw = (text) => new Safe(String(text));
export const isSafe = (value) => value instanceof Safe;

function put(value) {
  if (value === null || value === undefined || value === false || value === true) return '';
  if (value instanceof Safe) return value.text;
  if (Array.isArray(value)) return value.map(put).join('');
  return escape(value);
}

export function h(strings, ...values) {
  let out = strings[0];
  for (let i = 0; i < values.length; i += 1) out += put(values[i]) + strings[i + 1];
  return new Safe(out);
}

// Data for scripts inside a page: no "<" survives, so nothing can close the element.
export const jsonText = (value) => raw(JSON.stringify(value).replace(/</g, '\\u003c').replace(/\u2028/g, '\\u2028').replace(/\u2029/g, '\\u2029'));
