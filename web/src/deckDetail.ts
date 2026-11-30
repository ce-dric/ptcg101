import { displayCardName } from "./locale";
import type { UiLanguage } from "./locale";
import { cardPageUrl, isPageLink, koreanImage } from "./search";
import type { CategoryCounts, PublicCard, PublicDeck } from "./types";

const ALLOWED_IMAGE_PERMISSIONS = new Set(["official", "granted"]);
const COUNT_LABELS = ["포켓몬", "트레이너스", "에너지", "미분류"] as const;

export const DECK_MAKER_URL = "https://pokemoncard.co.kr/recipe/intro";
export const CARD_DB_URL = "https://pokemoncard.co.kr";

export function visibleDeckCode(
  deck: Pick<PublicDeck, "verification_status" | "kr_deck_code">,
): string | null {
  if (deck.verification_status !== "verified") return null;
  const code = deck.kr_deck_code?.trim() ?? "";
  return code || null;
}

export function displayCardImage(
  card: Pick<PublicCard, "image_url" | "image_permission" | "name_ko">,
): { url: string; alt: string } | null {
  if (!ALLOWED_IMAGE_PERMISSIONS.has(card.image_permission)) return null;
  const url = koreanImage(card.image_url);
  if (!url) return null;
  return { url, alt: displayCardName(card.name_ko, "ko") };
}

export function cardTitle(
  card: Pick<PublicCard, "name_ko" | "quantity">,
  language: UiLanguage = "ko",
): string {
  return `${displayCardName(card.name_ko, language)} ×${card.quantity}`;
}

export function featuredLabel(deck: Pick<PublicDeck, "featured_pokemon">, language: UiLanguage = "ko"): string {
  const names = deck.featured_pokemon
    .map((name) => displayCardName(name, language))
    .filter((name) => name !== "준비 중");
  return names.length > 0 ? names.join(", ") : "준비 중";
}

export function countEntries(counts: CategoryCounts): { label: string; count: number }[] {
  return COUNT_LABELS.map((label) => ({ label, count: counts[label] }));
}

export function recordedQuantity(deck: Pick<PublicDeck, "cards">): number {
  return deck.cards.reduce((sum, card) => sum + card.quantity, 0);
}

export type CardSource =
  | { kind: "link"; href: string; label: string }
  | { kind: "text"; text: string };

function pageHost(url: string): string | null {
  try {
    return new URL(url).hostname.toLowerCase();
  } catch {
    return null;
  }
}

function matchesHost(host: string, domain: string): boolean {
  return host === domain || host.endsWith(`.${domain}`);
}

export function cardSource(source: string | null): CardSource {
  const raw = source?.trim() ?? "";
  if (!raw || /[\u3040-\u30ff]/.test(raw)) return { kind: "text", text: "출처 준비 중" };
  const page = cardPageUrl(raw);
  if (page) {
    const host = pageHost(page);
    if (!host) return { kind: "text", text: "출처 준비 중" };
    if (matchesHost(host, "pokemoncard.co.kr") || matchesHost(host, "pokemonkorea.co.kr")) {
      return { kind: "link", href: page, label: "한국 공식 카드 정보" };
    }
    if (matchesHost(host, "pokemon-card.com")) {
      return { kind: "link", href: page, label: "일본 공식 페이지" };
    }
    if (koreanImage(page)) return { kind: "link", href: page, label: "출처" };
    return { kind: "text", text: "출처 준비 중" };
  }
  if (/^https?:\/\//i.test(raw)) {
    const host = pageHost(raw);
    if (host && (matchesHost(host, "pokemon-card.com") || matchesHost(host, "pokecahack.com"))) {
      return { kind: "text", text: "일본판 이미지는 쓰지 않습니다" };
    }
    return { kind: "text", text: "출처 준비 중" };
  }
  return { kind: "text", text: raw };
}

export function koreanCardPage(url: string | null): string | null {
  const page = cardPageUrl(url);
  if (!page) return null;
  try {
    const host = new URL(page).hostname.toLowerCase();
    if (
      host === "pokemoncard.co.kr" ||
      host.endsWith(".pokemoncard.co.kr") ||
      host === "pokemonkorea.co.kr" ||
      host.endsWith(".pokemonkorea.co.kr")
    ) {
      return page;
    }
  } catch {
    return null;
  }
  return null;
}

export function cardsByCategory(deck: PublicDeck): { category: string; cards: PublicCard[] }[] {
  const buckets = new Map<string, PublicCard[]>();
  for (const card of deck.cards) {
    const category = card.category.trim() || "미분류";
    const list = buckets.get(category) ?? [];
    list.push(card);
    buckets.set(category, list);
  }
  const ordered = [
    ...COUNT_LABELS.filter((label) => buckets.has(label)),
    ...[...buckets.keys()].filter((label) => !COUNT_LABELS.includes(label as (typeof COUNT_LABELS)[number])),
  ];
  return ordered.map((category) => ({ category, cards: buckets.get(category) ?? [] }));
}

export function deckLinks(deck: Pick<PublicDeck, "jp_source">): { href: string; label: string }[] {
  const links = [
    { href: DECK_MAKER_URL, label: "한국 공식 덱메이커" },
    { href: CARD_DB_URL, label: "한국 공식 카드 정보" },
  ];
  if (isPageLink(deck.jp_source)) {
    links.push({ href: deck.jp_source, label: "일본 공식 덱 정보" });
  }
  return links;
}
