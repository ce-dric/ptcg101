import type { PublicDeck } from "./types";

const FOREIGN = /[\u3040-\u30ff\uff66-\uff9d\u4e00-\u9fff]/;

export type CardHit = {
  deck: PublicDeck;
  names: string[];
};

function koreanCardName(name: string | null): string | null {
  const text = name?.trim() ?? "";
  if (!text || FOREIGN.test(text)) return null;
  return text;
}

export function decksWithCard(decks: PublicDeck[], query: string): CardHit[] {
  const text = query.trim().toLowerCase();
  if (!text || FOREIGN.test(query)) return [];
  const hits: CardHit[] = [];
  for (const deck of decks) {
    const names: string[] = [];
    const seen = new Set<string>();
    for (const card of deck.cards) {
      const name = koreanCardName(card.name_ko);
      if (!name || seen.has(name)) continue;
      if (!name.toLowerCase().includes(text)) continue;
      seen.add(name);
      names.push(name);
    }
    if (names.length > 0) hits.push({ deck, names });
  }
  return hits;
}
