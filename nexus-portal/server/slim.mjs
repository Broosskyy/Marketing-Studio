// Makes room in the free storage. Revisions that a newer one has replaced give up their big files, but only when the
// room is needed. The originals stay on the PC, and what anybody still relies on is not touched: the current revision,
// the last approved one, and every revision in a review pack that is still valid.
import { packState } from './pages/packs.mjs';

// First the full pictures and films of all replaced revisions, then the view of those that are two or more behind.
const STEPS = [
  { roles: ['full', 'video'], needs: ['view', 'poster'], behind: 1 },
  { roles: ['view', 'poster'], needs: ['thumb'], behind: 2 },
];
const AT_ONCE = 40;

// `coming`: contents that are about to get a new revision. They count for "possible" only, nothing of them is deleted.
export async function slim(ctx, { need = 0, coming = [] } = {}) {
  const { stamp } = await ctx.library.settings();
  const [lib, packs] = await Promise.all([ctx.library.read(stamp ?? null), ctx.store.select('np_packs', { where: { revoked_at: null } })]);
  const held = new Set(packs.filter((p) => packState(p, ctx.now) === 'gueltig').flatMap((p) => p.items.map((i) => `${i.item}@${i.rev}`)));
  const soon = new Set(coming);

  const users = new Map();
  const steps = STEPS.map(() => []);
  for (const item of lib.all.values()) {
    for (const r of item.revs) {
      for (const f of r.files ?? []) users.set(f.path, (users.get(f.path) ?? 0) + 1);
      const behind = item.rev - r.rev + (item.removed_at ? 1 : 0);
      const approved = item.state.approved?.rev === r.rev || (item.state.status === 'freigegeben' && r.rev === item.rev);
      if (held.has(`${item.id}@${r.rev}`) || approved || r.rev > item.rev) continue;
      STEPS.forEach((step, n) => {
        const files = (r.files ?? []).filter((f) => step.roles.includes(f.role));
        const later = behind < step.behind;
        if (!files.length || !r.files.some((f) => step.needs.includes(f.role)) || (later && !(soon.has(item.id) && behind + 1 >= step.behind))) return;
        steps[n].push({ item: item.id, r, files, later });
      });
    }
  }

  // A file that something else still shows is no gain and stays.
  const gain = (c) => c.files.filter((f) => users.get(f.path) === 1).reduce((sum, f) => sum + f.bytes, 0);
  const all = steps.flatMap((list) => list.sort((a, b) => Date.parse(a.r.created_at) - Date.parse(b.r.created_at))).map((c) => ({ ...c, gain: gain(c) })).filter((c) => c.gain > 0);
  const chosen = [];
  let freed = 0;
  for (const c of all) {
    if (freed >= need || chosen.length >= AT_ONCE) break;
    if (c.later) continue;
    chosen.push(c);
    freed += c.gain;
  }
  if (chosen.length) {
    // Files first: if the second step fails, the next call finds the same revisions again and finishes them.
    await ctx.store.deleteFiles(chosen.flatMap((c) => c.files).filter((f) => users.get(f.path) === 1).map((f) => f.path));
    const left = new Map();
    for (const c of chosen) {
      const key = `${c.item}@${c.r.rev}`;
      const gone = new Set(c.files.map((f) => f.path));
      left.set(key, { ...c, files: (left.get(key)?.files ?? c.r.files).filter((f) => !gone.has(f.path)) });
    }
    const rows = [...left.values()];
    for (let i = 0; i < rows.length; i += 8) await Promise.all(rows.slice(i, i + 8).map((c) => ctx.store.update('np_revs', { item: c.item, rev: c.r.rev }, { files: c.files })));
    await ctx.library.touch();
  }
  return { freed, revisions: chosen.length, possible: all.reduce((sum, c) => sum + c.gain, 0) - freed };
}
