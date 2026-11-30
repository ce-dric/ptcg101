import type { DeckKind, PublicDeck } from "./types";

const JAPANESE_IMAGE_HOSTS = ["pokemon-card.com", "pokecahack.com"];

export function koreanImage(url: string | null): string | null {
  if (!url) return null;
  let host = "";
  try {
    host = new URL(url).hostname.toLowerCase();
  } catch {
    return null;
  }
  const blocked = JAPANESE_IMAGE_HOSTS.some(
    (domain) => host === domain || host.endsWith(`.${domain}`),
  );
  return blocked ? null : url;
}

export function confirmedNames(deck: PublicDeck): string[] {
  return [
    ...deck.featured_pokemon,
    ...deck.cards.flatMap((card) => (card.name_ko ? [card.name_ko] : [])),
  ];
}

function koreanNames(deck: PublicDeck): string[] {
  return confirmedNames(deck);
}

export function cardPageUrl(url: string | null): string | null {
  if (!isPageLink(url)) return null;
  if (/\.(png|jpe?g|webp|gif|avif)(\?|$)/i.test(url)) return null;
  return url;
}

export function matchesKind(deck: PublicDeck, kind: DeckKind): boolean {
  if (kind === "all") return true;
  const names = koreanNames(deck);
  if (kind === "mega") return names.some((name) => name.includes("메가"));
  return names.some((name) => /ex/i.test(name) && !name.includes("메가"));
}

export function matchesQuery(deck: PublicDeck, query: string): boolean {
  const text = query.trim().toLowerCase();
  if (!text) return true;
  if (/^\d+$/.test(text)) {
    return deck.deck_no === text.padStart(3, "0");
  }
  return koreanNames(deck).some((name) => name.toLowerCase().includes(text));
}

export const TYPE_LABELS = [
  "불",
  "물",
  "풀",
  "번개",
  "초",
  "격투",
  "악",
  "강철",
  "무색",
  "드래곤",
] as const;

export function matchesType(deck: PublicDeck, type: string): boolean {
  if (!type) return true;
  return (deck.types_ko ?? []).includes(type);
}

export function matchesKeyCard(deck: PublicDeck, keyCard: string): boolean {
  if (!keyCard) return true;
  return (deck.key_cards_ko ?? []).includes(keyCard);
}

export function filterDecks(
  decks: PublicDeck[],
  query: string,
  kind: DeckKind,
  type = "",
  keyCard = "",
): PublicDeck[] {
  return decks.filter(
    (deck) =>
      matchesKind(deck, kind) &&
      matchesQuery(deck, query) &&
      matchesType(deck, type) &&
      matchesKeyCard(deck, keyCard),
  );
}

export function listImage(deck: PublicDeck): string | null {
  return koreanImage(deck.image_url);
}

export function isPageLink(url: string | null): url is string {
  if (!url) return false;
  if (koreanImage(url) === null && /\.(png|jpe?g|webp|gif|avif)(\?|$)/i.test(url)) return false;
  try {
    const parsed = new URL(url);
    return parsed.protocol === "https:" || parsed.protocol === "http:";
  } catch {
    return false;
  }
}
