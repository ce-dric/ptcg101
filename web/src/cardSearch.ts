import type { PublicDeck } from "./types";

export type CardDeckHit = {
  deck_no: string;
  quantity: number;
};

export type CardSearchHit = {
  card_id: string;
  name: string;
  decks: CardDeckHit[];
};

export function findCardsByKoreanName(decks: PublicDeck[], query: string): CardSearchHit[] {
  const text = query.trim().toLowerCase();
  if (!text || /^\d+$/.test(text)) return [];
  const byId = new Map<string, CardSearchHit>();
  for (const deck of decks) {
    for (const card of deck.cards) {
      const name = card.name_ko?.trim();
      if (!name || !name.toLowerCase().includes(text)) continue;
      const hit = byId.get(card.card_id) ?? { card_id: card.card_id, name, decks: [] };
      hit.decks.push({ deck_no: deck.deck_no, quantity: card.quantity });
      byId.set(card.card_id, hit);
    }
  }
  return [...byId.values()].sort((left, right) => left.name.localeCompare(right.name, "ko") || left.card_id.localeCompare(right.card_id));
}
