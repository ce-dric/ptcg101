export type Draft = Record<string, number>;

export function draftKey(deckNo: string): string {
  return `ptcg101.draft.${deckNo}`;
}

export function readDraft(storage: Pick<Storage, "getItem">, deckNo: string): Draft {
  try {
    const raw = storage.getItem(draftKey(deckNo));
    if (!raw) return {};
    const parsed = JSON.parse(raw) as unknown;
    if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) return {};
    const draft: Draft = {};
    for (const [cardId, quantity] of Object.entries(parsed)) {
      if (typeof quantity === "number" && Number.isInteger(quantity) && quantity >= 0 && quantity <= 60) {
        draft[cardId] = quantity;
      }
    }
    return draft;
  } catch {
    return {};
  }
}

export function writeDraft(storage: Pick<Storage, "setItem">, deckNo: string, draft: Draft): void {
  storage.setItem(draftKey(deckNo), JSON.stringify(draft));
}

export function clearDraft(storage: Pick<Storage, "removeItem">, deckNo: string): void {
  storage.removeItem(draftKey(deckNo));
}
