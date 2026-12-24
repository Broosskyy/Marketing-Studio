// The status belongs to one revision, never to the content as a whole. Pure functions, see ARCHITEKTUR.md.

export const STATUS = {
  neu: 'Neu',
  offen: 'Offen',
  in_pruefung: 'In Prüfung',
  freigegeben: 'Freigegeben',
  abgelehnt: 'Abgelehnt',
  ueberarbeitung: 'Überarbeitung erforderlich',
  ueberarbeitet: 'Überarbeitung abgeschlossen',
};

export const WAITING = new Set(['neu', 'offen', 'in_pruefung', 'ueberarbeitet']);
export const BY_OWNER = new Set(['freigegeben', 'abgelehnt', 'ueberarbeitung', 'in_pruefung', 'offen']);
export const BY_TOOL = new Set(['in_pruefung', 'ueberarbeitet']);

const counts = (review) => review.status && (review.by === 'owner' || BY_TOOL.has(review.status));

// reviews: all reviews of one item, oldest first. Returns {status, rev, review, derived, approved}.
export function statusOf(rev, reviews) {
  const last = (n) => reviews.findLast((r) => r.rev === n && counts(r)) ?? null;
  // The newest approval of an earlier revision stays visible but counts for nothing.
  const approved = reviews.findLast((r) => r.rev < rev && r.status === 'freigegeben' && counts(r) && last(r.rev) === r) ?? null;
  const own = last(rev);
  if (own) return { status: own.status, rev, review: own, derived: false, approved };
  if (rev <= 1) return { status: 'neu', rev, review: null, derived: true, approved };
  let before = rev - 1;
  while (before > 1 && !last(before)) before -= 1;
  const status = ['ueberarbeitung', 'ueberarbeitet'].includes(last(before)?.status) ? 'ueberarbeitet' : 'offen';
  return { status, rev, review: null, derived: true, approved };
}
