// Everything that comes from outside. Values are only read here, never written to a log.
import { createGatewayStore } from './store/gateway.mjs';

export async function readConfig(env = process.env) {
  const config = {
    origin: env.NEXUS_PORTAL_ORIGIN ? new URL(env.NEXUS_PORTAL_ORIGIN).origin : null,
    syncKey: env.NEXUS_SYNC_KEY || null,
    // Only heimnetz.mjs sets it, never Vercel: at home there is no https, and a browser drops a "Secure" cookie there.
    home: Boolean(env.NEXUS_PORTAL_HEIM && !env.NEXUS_GATEWAY_URL),
  };
  let store;
  if (env.NEXUS_GATEWAY_URL) {
    store = createGatewayStore({ url: env.NEXUS_GATEWAY_URL, key: env.NEXUS_GATEWAY_KEY });
  } else if (env.NEXUS_PORTAL_DATA) {
    const { createLocalStore } = await import('./store/local.mjs');
    store = await createLocalStore(env.NEXUS_PORTAL_DATA);
  } else {
    throw new Error('NEXUS_GATEWAY_URL or NEXUS_PORTAL_DATA is needed');
  }
  return { config, store };
}
