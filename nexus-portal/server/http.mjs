// Answers, cookies, bodies and the headers every page carries.

export class HttpError extends Error {
  constructor(status, message, extra = {}) {
    super(message);
    this.status = status;
    this.extra = extra;
  }
}

export function readCookies(request) {
  const out = {};
  for (const part of (request.headers.get('cookie') ?? '').split(';')) {
    const at = part.indexOf('=');
    if (at > 0) out[part.slice(0, at).trim()] = part.slice(at + 1).trim();
  }
  return out;
}

export function securityHeaders({ nonce, mediaOrigin, referrer = 'same-origin' }) {
  const media = mediaOrigin ? ` ${mediaOrigin}` : '';
  return {
    'content-security-policy': [
      "default-src 'none'",
      `script-src 'nonce-${nonce}'`,
      "style-src 'self'",
      "font-src 'self'",
      `img-src 'self' data: blob:${media}`,
      `media-src 'self' blob:${media}`,
      `connect-src 'self'${media}`,
      "manifest-src 'self'",
      "form-action 'self'",
      "base-uri 'none'",
      "frame-ancestors 'none'",
    ].join('; '),
    // same-origin and not no-referrer: with no-referrer a browser sends "Origin: null" with forms, and the check of the
    // origin would refuse our own forms. Other sites learn nothing with either of them.
    'referrer-policy': referrer,
    'x-robots-tag': 'noindex, nofollow, noarchive, noimageindex',
    'x-content-type-options': 'nosniff',
    'x-frame-options': 'DENY',
    'cross-origin-opener-policy': 'same-origin',
    'permissions-policy': 'camera=(), microphone=(), geolocation=(), payment=(), usb=()',
    'strict-transport-security': 'max-age=31536000',
  };
}

export function html(ctx, body, { status = 200, headers = {}, referrer } = {}) {
  return new Response(String(body), {
    status,
    headers: {
      'content-type': 'text/html; charset=utf-8',
      'cache-control': 'private, no-store',
      ...securityHeaders({ nonce: ctx.nonce, mediaOrigin: ctx.store.mediaOrigin, referrer }),
      ...headers,
    },
  });
}

export function plain(body, type, { status = 200, headers = {} } = {}) {
  return new Response(body, {
    status,
    headers: {
      'content-type': type,
      'cache-control': 'private, no-store',
      'x-robots-tag': 'noindex, nofollow, noarchive, noimageindex',
      'x-content-type-options': 'nosniff',
      'referrer-policy': 'no-referrer',
      'content-security-policy': "default-src 'none'; frame-ancestors 'none'",
      ...headers,
    },
  });
}

export const json = (value, status = 200, headers = {}) =>
  plain(JSON.stringify(value), 'application/json; charset=utf-8', { status, headers });

export function redirect(location, { status = 303, headers = {} } = {}) {
  return plain(null, 'text/plain', { status, headers: { location, ...headers } });
}

// Reads at most "most" bytes, whatever the header claims.
export async function readBody(request, most) {
  if (Number(request.headers.get('content-length') ?? 0) > most) throw new HttpError(413, 'Zu groß');
  if (!request.body) return '';
  const parts = [];
  let size = 0;
  for await (const part of request.body) {
    size += part.byteLength;
    if (size > most) throw new HttpError(413, 'Zu groß');
    parts.push(part);
  }
  return Buffer.concat(parts).toString('utf8');
}

export async function readJson(request, most) {
  const text = await readBody(request, most);
  try {
    const value = JSON.parse(text);
    if (value === null || typeof value !== 'object' || Array.isArray(value)) throw new Error('no object');
    return value;
  } catch {
    throw new HttpError(400, 'Das ist kein gültiges JSON.');
  }
}

// Forms and JSON from the own pages arrive as the same object: name -> text or list of texts.
export async function readForm(request, most = 256 * 1024) {
  const type = request.headers.get('content-type') ?? '';
  if (type.startsWith('application/json')) return readJson(request, most);
  if (!type.startsWith('application/x-www-form-urlencoded')) throw new HttpError(415, 'Diese Art von Anfrage kennt das Portal nicht.');
  const out = {};
  for (const [name, value] of new URLSearchParams(await readBody(request, most))) {
    if (name in out) out[name] = [out[name], value].flat();
    else out[name] = value;
  }
  return out;
}

export function checkOrigin(request, origins) {
  const from = request.headers.get('origin');
  const site = request.headers.get('sec-fetch-site');
  if (!origins.includes(from) || (site && site !== 'same-origin')) throw new HttpError(403, 'Diese Anfrage kommt nicht aus dem Portal.');
}
