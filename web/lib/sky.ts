/**
 * Map an air-quality category rank to the sky's --mix value (0 = clear,
 * 1 = heavy haze). Ranks come from the API's own scale order, so this never
 * hard-codes category names. No usable reading means mix 0 (neutral clear).
 */
export function mixFromRank(rank: number | null | undefined, count: number): number {
  if (rank === null || rank === undefined || !Number.isFinite(rank) || count <= 1) return 0;
  return Math.min(1, Math.max(0, rank / (count - 1)));
}
