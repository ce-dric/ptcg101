import filters from "./generated/filters.json";
import { filterDecks, koreanImage } from "./search";
import type { DeckKind, PublicDeck } from "./types";

export const TYPE_ORDER = [
  "fire",
  "water",
  "grass",
  "lightning",
  "psychic",
  "fighting",
  "darkness",
  "metal",
  "colorless",
  "dragon",
] as const;

export const TYPE_LABELS: Record<(typeof TYPE_ORDER)[number], string> = {
  fire: "불",
  water: "물",
  grass: "풀",
  lightning: "번개",
  psychic: "초",
  fighting: "격투",
  darkness: "악",
  metal: "강철",
  colorless: "무색",
  dragon: "드래곤",
};

type FilterFile = {
  decks: Record<string, { types: string[]; mainCards: string[] }>;
  cardNames: Record<string, string>;
};

const data = filters as FilterFile;

export function presentTypes(): { id: string; label: string }[] {
  const present = new Set<string>();
  for (const deck of Object.values(data.decks)) {
    for (const type of deck.types) {
      if (type in TYPE_LABELS) present.add(type);
    }
  }
  return TYPE_ORDER.filter((id) => present.has(id)).map((id) => ({ id, label: TYPE_LABELS[id] }));
}

export function presentMainCards(): { id: string; label: string }[] {
  const ids = new Set<string>();
  for (const deck of Object.values(data.decks)) {
    for (const id of deck.mainCards) {
      if (data.cardNames[id]) ids.add(id);
    }
  }
  return [...ids]
    .map((id) => ({ id, label: data.cardNames[id] }))
    .sort((left, right) => left.label.localeCompare(right.label, "ko"));
}

export function listImageSrc(deck: Pick<PublicDeck, "image_url" | "image_status">): string | null {
  if (!deck.image_url || deck.image_status === "준비 중") return null;
  return koreanImage(deck.image_url);
}

export function filterDeckList(
  decks: PublicDeck[],
  query: string,
  kind: DeckKind,
  type: string | null,
  cardId: string | null,
): PublicDeck[] {
  return filterDecks(decks, query, kind).filter((deck) => {
    const meta = data.decks[deck.deck_no];
    if (type && type in TYPE_LABELS && !(meta?.types ?? []).includes(type)) return false;
    if (cardId && !(meta?.mainCards ?? []).includes(cardId)) return false;
    return true;
  });
}
