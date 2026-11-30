import data from "./generated/decks.json";
import type { PublicDeck } from "./types";

export const decks = data.decks as PublicDeck[];

export function findDeck(deckNo: string): PublicDeck | undefined {
  const code = /^\d+$/.test(deckNo) ? deckNo.padStart(3, "0") : deckNo;
  return decks.find((deck) => deck.deck_no === code);
}
