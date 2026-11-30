export function ownedKey(deckNo: string): string {
  return `ptcg101.owned.${deckNo}`;
}

export function readOwned(storage: Pick<Storage, "getItem">, deckNo: string): string[] {
  try {
    const raw = storage.getItem(ownedKey(deckNo));
    if (!raw) return [];
    const parsed = JSON.parse(raw) as unknown;
    if (!Array.isArray(parsed)) return [];
    return [...new Set(parsed.filter((item) => typeof item === "string" && item.length > 0))].sort();
  } catch {
    return [];
  }
}

export function writeOwned(storage: Pick<Storage, "setItem">, deckNo: string, cardIds: string[]): void {
  storage.setItem(ownedKey(deckNo), JSON.stringify([...new Set(cardIds)].sort()));
}
