// The whole portal as one function: handle(request) -> response.
import { randomBytes } from 'node:crypto';
import { findDevice } from './auth.mjs';
import { readConfig } from './config.mjs';
import { createLibrary } from './content.mjs';
import { HttpError, checkOrigin, json, plain, redirect } from './http.mjs';
import { ROUTES } from './routes.mjs';
import { errorPage } from './pages/access.mjs';
import { createTraffic } from './traffic.mjs';

function find(method, path) {
  let otherMethod = false;
  for (const route of ROUTES) {
    const hit = route.pattern.exec(path);
    if (!hit) continue;
    if (route.method === method || (method === 'HEAD' && route.method === 'GET')) return { route, params: hit.groups ?? {} };
    otherMethod = true;
  }
  return { route: null, otherMethod };
}

const wantsJson = (request) => (request.headers.get('accept') ?? '').startsWith('application/json');

export function createApp({ store, config }) {
  const library = createLibrary(store);
  const traffic = createTraffic(store, config.monthly);

  return async function handle(request) {
    const url = new URL(request.url);
    // The address people type is the one that counts; behind Vercel the request may carry an inner one.
    const host = request.headers.get('x-forwarded-host');
    const seen = host && /^[a-z0-9.-]+(:\d+)?$/i.test(host) ? `${request.headers.get('x-forwarded-proto') === 'http' ? 'http' : 'https'}://${host}` : url.origin;
    const ctx = {
      request, url, store, config, library, traffic,
      query: url.searchParams,
      origin: config.origin ?? seen,
      now: Date.now(),
      nonce: randomBytes(16).toString('base64'),
      device: null,
    };
    try {
      if (store.serve && url.pathname.startsWith('/lokal/')) return await store.serve(request, url);
      const { route, params, otherMethod } = find(request.method, url.pathname);
      // Without a session nobody learns whether an address exists.
      if (!route?.open) {
        [ctx.device, ctx.settings] = await Promise.all([findDevice(ctx), library.settings()]);
        if (!ctx.device) {
          if (wantsJson(request)) return json({ message: 'Bitte melde dich an.' }, 401);
          if (!['GET', 'HEAD'].includes(request.method)) return plain('Bitte melde dich an.', 'text/plain; charset=utf-8', { status: 401 });
          const back = url.pathname === '/' ? '' : `?weiter=${encodeURIComponent(url.pathname + url.search)}`;
          return redirect(`/anmelden${back}`);
        }
      }
      if (!route) throw new HttpError(otherMethod ? 405 : 404, otherMethod ? 'So lässt sich diese Adresse nicht benutzen.' : 'Diese Seite gibt es nicht.');
      ctx.params = Object.fromEntries(Object.entries(params).map(([name, value]) => [name, value === undefined ? undefined : decode(value)]));
      if (request.method === 'POST' && !route.token) checkOrigin(request, [seen, ctx.origin]);
      const response = await route.handler(ctx);
      if (request.method !== 'HEAD') return response;
      await response.body?.cancel();
      return new Response(null, response);
    } catch (error) {
      const known = error instanceof HttpError;
      if (!known) console.error(`${request.method} ${url.pathname.startsWith('/s/') || url.pathname.startsWith('/koppeln/') ? url.pathname.split('/')[1] : url.pathname}`, error);
      const status = known ? error.status : 500;
      const message = known ? error.message : 'Im Portal ist etwas schiefgegangen. Versuche es gleich noch einmal.';
      const headers = known ? error.extra.headers ?? {} : {};
      if (wantsJson(request) || url.pathname.startsWith('/api/')) return json({ message }, status, headers);
      return errorPage(ctx, status, message, headers);
    }
  };
}

function decode(value) {
  try {
    return decodeURIComponent(value);
  } catch {
    throw new HttpError(400, 'Diese Adresse ist nicht gültig.');
  }
}

let ready = null;
export async function handle(request) {
  ready ??= readConfig().then(createApp);
  let app;
  try {
    app = await ready;
  } catch (error) {
    ready = null;
    console.error('Portal is not set up:', error.message);
    return plain('Das Portal ist noch nicht eingerichtet.', 'text/plain; charset=utf-8', { status: 503 });
  }
  return app(request);
}
