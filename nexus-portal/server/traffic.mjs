// How much the review links have delivered this month. Supabase gives 5 GB a month for nothing and then closes the
// whole project, so links that travel further than expected stop their pictures and films well before that.
import { randomBytes } from 'node:crypto';
import { HttpError } from './http.mjs';

export const MONTHLY = 2_000_000_000;
const REST = 60_000;

export const monthOf = (now) => new Date(now).toISOString().slice(0, 7);
export const nextMonth = (now) => { const d = new Date(now); return new Date(Date.UTC(d.getUTCFullYear(), d.getUTCMonth() + 1, 1)).toISOString(); };

export function createTraffic(store, limit = MONTHLY) {
  // Every running copy of the portal writes a row of its own, so that two of them never overwrite each other.
  const me = randomBytes(6).toString('hex');
  let month = null;
  let own = 0;
  let others = { at: -Infinity, bytes: 0 };
  let writing = null;
  let again = false;

  const turn = (now) => {
    if (month === monthOf(now)) return;
    [month, own, others] = [monthOf(now), 0, { at: -Infinity, bytes: 0 }];
  };

  const save = () => {
    again = true;
    writing ??= (async () => {
      while (again) {
        again = false;
        await store.upsert('np_traffic', [{ id: `${month}.${me}`, month, bytes: own, updated_at: new Date().toISOString() }]);
      }
    })().finally(() => { writing = null; });
    return writing;
  };

  const used = async (now) => {
    turn(now);
    if (now - others.at > REST || now < others.at) {
      const rows = await store.select('np_traffic', { where: { month } });
      others = { at: now, bytes: rows.filter((r) => r.id !== `${month}.${me}`).reduce((sum, r) => sum + Number(r.bytes), 0) };
    }
    return others.bytes + own;
  };

  return {
    limit,
    used,
    full: async (now) => (await used(now)) >= limit,
    // Counts before anything is sent. The answer waits for the note, a stopped copy would forget it.
    async take(now, bytes) {
      if (await used(now) + bytes > limit) throw new HttpError(429, 'Das Datenvolumen der Freigabelinks ist für diesen Monat aufgebraucht. Texte bleiben lesbar, Bilder und Filme gibt es ab dem nächsten Monat wieder.');
      own += bytes;
      await save();
    },
  };
}

// A film is fetched in pieces: what counts is the rest from the asked place on, not the whole film every time.
export function asked(range, size) {
  const hit = /^bytes=(\d*)-(\d*)$/.exec(range ?? '');
  if (!hit || (!hit[1] && !hit[2])) return size;
  const from = hit[1] ? Number(hit[1]) : Math.max(0, size - Number(hit[2]));
  const to = hit[1] && hit[2] ? Math.min(Number(hit[2]), size - 1) : size - 1;
  return Math.max(0, to - from + 1);
}
